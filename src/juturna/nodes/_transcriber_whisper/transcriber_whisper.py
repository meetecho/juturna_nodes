"""
TranscriberWhisper

@ Author: Antonio Bevilacqua
@ Email: abevilacqua@meetecho.com

Transcribe audio packets using whisper models.
For a full list of available models, see here:
https://github.com/SYSTRAN/faster-whisper
"""

import gc
import time
import logging

import numpy as np

from faster_whisper import WhisperModel

from juturna.components import Message
from juturna.components import Node

from juturna.payloads import AudioPayload
from juturna.payloads import ObjectPayload
from juturna.payloads import Draft


class TranscriberWhisper(Node[AudioPayload, ObjectPayload]):
    """Node implementation class"""

    def __init__(
        self,
        model_name: str,
        only_local: bool,
        language: str,
        task: str,
        buffer_size: int,
        device: str,
        word_timestamps: bool = True,
        without_timestamps: bool = False,
        **kwargs,
    ):
        """
        Parameters
        ----------
        model_name : str
            Name of the model to use for transcription.
        only_local : bool
            Only use local model and prevent the node from downloading.
        language : str
            Source audio language.
        task : str
            What task to perform.
        buffer_size : int
            Number of messages to accumulate before transcription.
        device : str
            Where to run the model (cpu or cuda device).
        word_timestamps : bool
            Whether to generate timestamps during transcription.
        without_timestamps : bool
            Skip timestamp generation.
        kwargs : dict
            Supernode arguments.

        """
        super().__init__(**kwargs)

        # with 0, the [-buffer_size:] slice in update() would keep everything
        if buffer_size < 1:
            raise ValueError(f'buffer_size must be at least 1: {buffer_size}')

        self._only_local = only_local
        self._model = WhisperModel(
            model_name, local_files_only=self._only_local, device=device
        )
        self._model_name = model_name
        self._buffer_size = buffer_size

        self._language = language
        self._task = task
        self._word_timestamps = word_timestamps
        self._without_timestamps = without_timestamps

        # self._data = collections.deque(maxlen=buffer_size)
        self.logger.info(f'init sources: {self.origins}')

        logging.getLogger('faster_whisper').setLevel(logging.ERROR)
        self.logger.info(f'trx created, model id {id(self._model)}')

    def update(self, message: Message[AudioPayload], **kwargs):
        """Receive data from upstream, transmit data downstream"""
        self.logger.debug(f'received {message.version}')

        origin = message.creator
        # in the state, not on the node: a remote node serves several clients,
        # and a stateless client sends it with each request (a list, as a
        # deque cannot be sent)
        state = kwargs['state']

        to_send = Message[ObjectPayload](
            creator=self.name,
            version=message.version,
            payload=Draft(ObjectPayload),
            timers_from=message,
        )

        to_send.meta['origin'] = origin

        if message.meta.get('silence', False):
            self.logger.debug('silence detected, sending silence...')
            to_send.payload['transcript'] = list()
            to_send.timer(self.name, -1)

            self.transmit(to_send)
            state.pop(origin, None)

            self.logger.debug(f'sent {to_send.version}')

            return

        self.logger.debug('transcribing audio content')
        buffer = [*state.get(origin, list()), message][-self._buffer_size :]
        state[origin] = buffer

        speech = [m.payload.audio for m in buffer]
        speech = np.concatenate(speech)

        transcript, trx_info = self._model.transcribe(
            speech,
            language=self._language,
            task=self._task,
            word_timestamps=self._word_timestamps,
            without_timestamps=self._without_timestamps,
            condition_on_previous_text=False,
            prompt_reset_on_temperature=True,
            vad_filter=False,
        )

        with to_send.timeit(self.name):
            transcript = list(transcript)

        word_list = [
            {
                'word': w.word,
                'start': float(w.start),
                'end': float(w.end),
                'probability': float(w.probability),
            }
            for segment in transcript
            for w in segment.words
        ]

        rescaled = TranscriberWhisper._rescale_trx_words(word_list, buffer)

        to_send.payload['transcript'] = rescaled

        self.transmit(to_send)
        self.logger.debug(f'transmit: {to_send.version}')

    @staticmethod
    def _rescale_trx_words(words, buffer):
        if not buffer or not words:
            return list()

        chunk_time_map = list()
        accumulated_time = 0

        for m in buffer:
            start_abs = m.payload.start
            speech_offset_map = []

            # without a VAD, the whole message audio is one speech segment;
            # whisper reads the array as 16 kHz mono, so its word times do too
            duration = m.payload.audio.size / 16000
            segments = m.meta.get(
                'speech_timestamps', [{'start_s': 0.0, 'end_s': duration}]
            )

            for segment in segments:
                # the length, not end_abs - start_abs: large absolute times
                # lose the precision the inclusive end check needs
                length = segment['end_s'] - segment['start_s']
                speech_offset_map.append(
                    (start_abs + segment['start_s'], length, accumulated_time)
                )
                accumulated_time += length

            chunk_time_map.append((start_abs, speech_offset_map))

        rescaled_words = list()

        for word in words:
            word_start_rescaled = None
            word_end_rescaled = None

            start = word['start']
            # whisper can end the last word a little past the audio
            end = min(word['end'], accumulated_time)

            for _, speech_map in chunk_time_map:
                for sp_start_abs, length, offset in speech_map:
                    if offset <= start < offset + length:
                        word_start_rescaled = sp_start_abs + (start - offset)

                    if offset <= end <= offset + length:
                        word_end_rescaled = sp_start_abs + (end - offset)

                    if (
                        word_start_rescaled is not None
                        and word_end_rescaled is not None
                    ):
                        break

                if (
                    word_start_rescaled is not None
                    and word_end_rescaled is not None
                ):
                    break

            if (
                word_start_rescaled is not None
                and word_end_rescaled is not None
            ):
                rescaled_words.append(
                    {
                        'word': word['word'],
                        'start': word_start_rescaled,
                        'end': word_end_rescaled,
                        'probability': word['probability'],
                    }
                )

        return rescaled_words

    def destroy(self):
        """Destroy the node"""
        self._release_model()

    def _release_model(self):
        self.logger.info(f'releasing model: {self._model_name}')

        if hasattr(self._model, 'model'):
            self.logger.info('purging model object...')
            # self._model.model.unload_model(to_cpu=True)
            del self._model.model
            time.sleep(1)
            gc.collect()

        if hasattr(self._model, 'feature_extractor'):
            self.logger.info('purging feature extractor...')
            del self._model.feature_extractor
            time.sleep(1)
            gc.collect()

        if hasattr(self._model, 'hf_tokenizer'):
            self.logger.info('purging tokenizer...')
            del self._model.hf_tokenizer
            time.sleep(1)
            gc.collect()

        del self._model
        gc.collect()
