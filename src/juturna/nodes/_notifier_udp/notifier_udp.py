"""
NotifierUDP

@ Author: Antonio Bevilacqua
@ Email: abevilacqua@meetecho.com

Transmit message to a UDP socket.
"""

import socket
import json
import base64
import typing

from juturna.components import Node
from juturna.components import Message

from juturna.payloads import ObjectPayload


class NotifierUDP(Node[ObjectPayload, None]):
    """Send data to a UDP endpoint, managing segmentation"""

    def __init__(
        self,
        endpoint: str,
        port: int,
        payload_size: int,
        max_sequence: int,
        max_chunks: int,
        encoding: str,
        **kwargs,
    ):
        """
        Parameters
        ----------
        endpoint : str
            Address of the destination endpoint.
        port : int
            Port of the destination endpoint.
        payload_size : int
            Size of each payload (including header).
        max_sequence : int
            Maximum sequence number before reset.
        max_chunks : int
            Maximum number of fragments per message; larger messages are
            rejected.
        encoding : str
            Data encoding.
        kwargs : dict
            Superclass arguments.

        """
        super().__init__(**kwargs)

        self._address = [endpoint, port]
        self._payload_size = payload_size
        self._max_sequence = max_sequence
        self._max_chunks = max_chunks
        self._encoding = encoding

        self._socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self._meta_overhead = len(
            json.dumps(
                {
                    'seq': self._max_sequence,
                    'frag': self._max_chunks - 1,
                    'tot': self._max_chunks,
                    'data': '',
                }
            )
        )

        self._data_size = self._payload_size - self._meta_overhead

        if self._data_size <= 0:
            raise ValueError(
                f'payload_size must be larger than {self._meta_overhead}'
            )

    def set_on_config(self, prop: str, value: typing.Any):
        """Change node configuration"""
        if prop == 'endpoint':
            self._address[0] = value
        elif prop == 'port':
            self._address[1] = value

    def update(self, message: Message[ObjectPayload], **kwargs):
        """Receive a message, transmit a message"""
        chunks = self._prepare_chunks(message, message.version)

        for chunk in chunks:
            self._socket.sendto(chunk, tuple(self._address))

    def _prepare_chunks(self, message: Message, version: int) -> list[bytes]:
        chunks = list()
        data = base64.b64encode(
            message.to_json().encode(self._encoding)
        ).decode('ascii')

        total_chunks = -(-len(data) // self._data_size)

        if total_chunks > self._max_chunks:
            raise ValueError(
                f'message needs {total_chunks} fragments, '
                f'max_chunks is {self._max_chunks}'
            )

        for i in range(total_chunks):
            start = i * self._data_size
            payload_chunk = data[start : start + self._data_size]

            chunk_obj = {
                'seq': version % self._max_sequence,
                'frag': i,
                'tot': total_chunks,
                'data': payload_chunk,
            }

            # the frame holds base64 and digits only: ASCII whatever encoding
            chunk_bytes = json.dumps(chunk_obj).encode('ascii')

            if len(chunk_bytes) > self._payload_size:
                raise ValueError(
                    f'chunk size {len(chunk_bytes)} '
                    f'exceeds buffer size {self._payload_size}'
                )

            chunks.append(chunk_bytes)

        return chunks
