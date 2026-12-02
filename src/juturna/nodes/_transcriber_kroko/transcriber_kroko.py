"""
TranscriberKroko

@ Author: Lorenzo Miniero
@ Email: lorenzo@meetecho.com

Transcribe audio with a kroko-onnx server over a websocket (experimental)
"""

import json

from websockets.sync.client import connect
from websockets.exceptions import ConnectionClosed

from juturna.components import Node
from juturna.components import Message
from juturna.meta import JUTURNA_THREAD_JOIN_TIMEOUT

from juturna.payloads import AudioPayload
from juturna.payloads import ObjectPayload


# seconds: short, so that stop() does not wait for a long connect attempt
_CONNECT_TIMEOUT = 1.0
_RECONNECT_DELAY = 1.0


class TranscriberKroko(Node[AudioPayload, ObjectPayload]):
    """Node implementation class"""

    def __init__(self, ws, **kwargs):
        """
        Parameters
        ----------
        ws : str
            Kroko endpoint, including port.
        kwargs : dict
            Superclass arguments.

        """
        super().__init__(**kwargs)

        self.ws_uri = ws
        self.ws = None

        self._last = None
        self._reader = None
        self._stop_reader = self._transport.new_event()

    def warmup(self):
        """Warmup the node"""
        self.ws = connect(self.ws_uri)

    def start(self):
        """Start the reader, then the node"""
        self._stop_reader.clear()
        self._reader = self._transport.spawn(
            target=self._read, name=f'_reader_{self.name}', daemon=True
        )
        self._reader.start()

        super().start()

    def stop(self):
        """Stop the node, then close the websocket and the reader"""
        super().stop()

        self._stop_reader.set()

        # the reader may set self.ws to None at any time
        ws = self.ws

        if ws:
            ws.close()

        if self._reader:
            self._reader.join(timeout=JUTURNA_THREAD_JOIN_TIMEOUT)

            if self._reader.is_alive():
                self.logger.warning('reader did not exit, leaving it behind')

            self._reader = None

        self.ws = None

    def destroy(self):
        """Destroy the node"""
        if self.ws:
            try:
                self.ws.close()
            except Exception as e:
                self.logger.warning(f'error closing websocket: {e}')

    def update(self, message: Message[AudioPayload], **kwargs):
        """Send the audio to Kroko, the reader transmits the transcripts"""
        self.logger.debug(f'received {message.version}')

        # before send: the transcript can arrive before send() returns
        self._last = message
        ws = self.ws

        if ws is None:
            self.logger.debug('Kroko not connected, dropping the chunk')

            return

        try:
            ws.send(message.payload.audio.tobytes())
        except Exception as e:
            self.logger.error(f'Kroko send error: {e}')

    def _read(self):
        while not self._stop_reader.is_set():
            if self.ws is None:
                try:
                    self.ws = connect(
                        self.ws_uri, open_timeout=_CONNECT_TIMEOUT
                    )
                except Exception as e:
                    self.logger.warning(f'Kroko connect error: {e}')
                    self._stop_reader.wait(_RECONNECT_DELAY)

                    continue

                self.logger.info(f'connected to {self.ws_uri}')

                # stop() may have read self.ws before it was set
                if self._stop_reader.is_set():
                    self.ws.close()

                    break

            try:
                for msg in self.ws:
                    try:
                        self._transmit(msg)
                    except Exception as e:
                        self.logger.error(f'Kroko transcript error: {e}')

                self.logger.info('Kroko connection closed')
            except ConnectionClosed as e:
                self.logger.warning(f'Kroko connection lost: {e}')

            self.ws = None

    def _transmit(self, msg):
        last = self._last

        if last is None:
            return

        result = json.loads(msg)
        to_send = Message[ObjectPayload](
            creator=self.name,
            version=last.version,
            payload=ObjectPayload.from_dict({'transcript': result}),
            timers_from=last,
        )
        to_send.meta['origin'] = last.creator

        self.transmit(to_send)
        self.logger.debug(f'transmit: {to_send.version}')
