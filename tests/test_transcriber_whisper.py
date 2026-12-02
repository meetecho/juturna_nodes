import numpy as np
import pytest

pytest.importorskip('faster_whisper')

from juturna.components import Message  # noqa: E402
from juturna.components._state import State  # noqa: E402
from juturna.payloads import AudioPayload  # noqa: E402
from juturna.remotizer.utils import to_typed_value  # noqa: E402

from juturna.nodes._transcriber_whisper import transcriber_whisper  # noqa: E402


class _StubModel:
    def __init__(self, *args, **kwargs):
        self.lengths = list()

    def transcribe(self, speech, **kwargs):
        self.lengths.append(len(speech))

        return [], None


class _Sink:
    def __init__(self, sent):
        self.put = sent.append


def test_buffers_messages_of_any_creator_without_origins(monkeypatch):
    monkeypatch.setattr(transcriber_whisper, 'WhisperModel', _StubModel)

    node = transcriber_whisper.TranscriberWhisper(
        model_name='tiny',
        only_local=True,
        language='en',
        task='transcribe',
        buffer_size=2,
        device='cpu',
        node_name='trx',
        pipe_name='pipe',
    )
    sent = list()
    node.add_destination('sink', _Sink(sent))

    # built alone, as the remote service does: no origins
    node.warmup()
    state = State()

    for version in range(3):
        node.update(
            Message[AudioPayload](
                creator='not_an_origin',
                version=version,
                payload=AudioPayload(
                    audio=np.zeros(100, dtype=np.float32),
                    sampling_rate=16000,
                    start=float(version),
                ),
            ),
            state=state,
        )

    assert [m.payload['transcript'] for m in sent] == [[], [], []]
    assert [m.meta['origin'] for m in sent] == ['not_an_origin'] * 3
    # the buffer keeps the last buffer_size messages
    assert node._model.lengths == [100, 200, 200]
    # a remote service sends the state: it must hold no unsendable type
    assert to_typed_value(dict(state)) is not None

    silence = Message[AudioPayload](
        creator='not_an_origin',
        payload=AudioPayload(audio=np.zeros(0, dtype=np.float32)),
    )
    silence.meta['silence'] = True
    node.update(silence, state=state)

    assert 'not_an_origin' not in state
    assert sent[-1].payload['transcript'] == []


def _audio_message(start, seconds, speech_timestamps=None, rate=16000):
    message = Message[AudioPayload](
        creator='vad',
        payload=AudioPayload(
            audio=np.zeros(int(seconds * rate), dtype=np.float32),
            sampling_rate=rate,
            channels=1,
            start=start,
        ),
    )

    if speech_timestamps is not None:
        message.meta['speech_timestamps'] = speech_timestamps

    return message


def _word(word, start, end):
    return {'word': word, 'start': start, 'end': end, 'probability': 0.9}


_rescale = transcriber_whisper.TranscriberWhisper._rescale_trx_words


def test_maps_words_through_vad_speech_timestamps():
    # VadSilero: each message holds only its speech segments, clipped
    buffer = [
        _audio_message(
            10.0,
            1.5,
            [
                {'start_s': 0.5, 'end_s': 1.0},
                {'start_s': 2.0, 'end_s': 3.0},
            ],
        ),
        _audio_message(20.0, 0.5, [{'start_s': 1.0, 'end_s': 1.5}]),
    ]
    words = [
        _word(' a', 0.1, 0.4),
        _word(' b', 0.6, 1.2),
        _word(' c', 1.6, 1.8),
    ]

    assert _rescale(words, buffer) == [
        _word(' a', 10.6, 10.9),
        _word(' b', 12.1, 12.7),
        _word(' c', 21.1, 21.3),
    ]


def test_maps_words_of_each_phrase_to_its_own_start():
    # private VADs: whole phrases, not contiguous, no speech_timestamps
    buffer = [_audio_message(10.0, 2.0), _audio_message(30.0, 1.0)]
    words = [_word(' one', 0.5, 1.0), _word(' two', 2.25, 2.5)]

    assert _rescale(words, buffer) == [
        _word(' one', 10.5, 11.0),
        _word(' two', 30.25, 30.5),
    ]


def test_keeps_a_word_ending_at_or_past_the_end_of_the_audio():
    # an hour into the stream, where absolute times lose float precision;
    # whisper rounds times to 10 ms, so the last word can end past the audio
    buffer = [_audio_message(3600.123, 2.0, [{'start_s': 0.0, 'end_s': 1.37}])]

    words = _rescale(
        [_word(' last', 1.0, 1.37), _word(' past', 1.0, 1.38)], buffer
    )

    assert [w['end'] for w in words] == pytest.approx([3601.493, 3601.493])


def test_keeps_the_words_of_audio_without_rate_and_channels():
    # AudioPayload defaults sampling_rate and channels to -1
    message = Message[AudioPayload](
        creator='vad',
        payload=AudioPayload(
            audio=np.zeros(16000, dtype=np.float32), start=3.0
        ),
    )

    assert _rescale([_word(' hi', 0.5, 0.75)], [message]) == [
        _word(' hi', 3.5, 3.75)
    ]
