"""
JsonHTTP

@ Author: Antonio Bevilacqua
@ Email: abevilacqua@meetecho.com
@ Created at: 2025-10-03

HTTP JSON source node.  Accepts POST /<endpoint> with JSON body. This is a
sourceless node, in the sense that the source function itself only spawns the
server handler and listens forever for incoming requests, while the handler
writes on the node queue whenever a message is received.
"""

from __future__ import annotations

import json
import socket
import contextlib

from http import HTTPStatus
from http.server import BaseHTTPRequestHandler
from http.server import HTTPServer

from juturna.utils.net_utils import get_available_port
from juturna.components import Node
from juturna.components import Message

from juturna.payloads import ObjectPayload
from juturna.transport import WorkerHandle


# seconds a client may stay silent on its socket before it is dropped; the
# server is single-threaded, so a stalled client blocks every other request
# shortcut: per-recv timeout only, a client trickling bytes still holds the
# server; move to a worker per connection if JsonHTTP is exposed beyond
# localhost
REQUEST_TIMEOUT = 5

# largest accepted body, in bytes: the body is read into memory at once
MAX_BODY_SIZE = 1024 * 1024


class JsonHTTP(Node[ObjectPayload, ObjectPayload]):
    """HTTP JSON source node."""

    def __init__(
        self,
        host: str,
        port: int | str,
        endpoint: str,
        **kwargs,
    ) -> None:
        """
        Parameters
        ----------
        host : str
            Host address the node will listen on.
        port : int | str
            Listening port. If set to auto, the port will be assigned
            automatically by the resource broker.
        endpoint : str
            Listening endpoint.
        kwargs : dict
            Superclass arguments.

        """
        super().__init__(**kwargs)

        self._host: str = host
        self._port: int | str = port
        self._endpoint: str = endpoint.lstrip('/')
        self._httpd: HTTPServer | None = None
        self._thread: WorkerHandle | None = None

    def configure(self) -> None:
        """Configure the node before warming up"""
        if self._port == 'auto':
            self._port = get_available_port()

        self.logger.info(f'port {self._port} requested')

    def warmup(self) -> None:
        """Warm up the node"""
        handler = self._make_handler()

        self._httpd = HTTPServer(
            (self._host, self._port), handler, bind_and_activate=False
        )

        self._httpd.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self._httpd.server_bind()
        self._httpd.server_activate()

        self.logger.info(
            'HTTP JSON source ready on http://%s:%s/%s',
            self._host,
            self._port,
            self._endpoint,
        )

    def start(self) -> None:
        """Start the node"""
        if self._httpd is None:
            raise RuntimeError('warmup() not called')

        self._thread = self._transport.spawn(
            target=self._httpd.serve_forever,
            name=f'{self.name}_http',
            daemon=True,
        )

        self._thread.start()

        super().start()

    def stop(self) -> None:
        """Stop the node"""
        super().stop()

        if self._thread:
            # shutdown() blocks forever if serve_forever() never ran
            self._httpd.shutdown()
            self._thread.join(timeout=2)
            # a second shutdown() leaves the next serve_forever() to exit
            self._thread = None

    def destroy(self) -> None:
        """Destroy the node"""
        self.stop()

        if self._httpd:
            self._httpd.server_close()
            self._httpd = None

    def update(self, message: Message[ObjectPayload], **kwargs) -> None:
        """Receive an update message"""
        self.logger.debug('HTTP server received a message: %s', message)

        state = kwargs.get('state')
        _sent = state.get('sent', 0)
        message.version = _sent

        self.transmit(message)

        state['sent'] = _sent + 1

    def _make_handler(self) -> type[BaseHTTPRequestHandler]:
        node = self

        class _Handler(BaseHTTPRequestHandler):
            timeout = REQUEST_TIMEOUT

            def do_POST(self) -> None:
                node.logger.debug('POST received')

                if self.path.strip('/') != node._endpoint:
                    self.send_error(HTTPStatus.NOT_FOUND)

                    return

                if self.headers.get_content_type() != 'application/json':
                    self.send_error(
                        HTTPStatus.BAD_REQUEST,
                        'Content-Type must be application/json',
                    )

                    return

                try:
                    content_length = int(self.headers.get('Content-Length', 0))
                except ValueError:
                    content_length = -1

                if content_length <= 0:
                    self.send_error(
                        HTTPStatus.BAD_REQUEST,
                        'Content-Length must be a positive integer',
                    )

                    return

                if content_length > MAX_BODY_SIZE:
                    self.send_error(HTTPStatus.REQUEST_ENTITY_TOO_LARGE)

                    return

                body = self.rfile.read(content_length)

                try:
                    json_content = json.loads(body.decode('utf-8'))
                # before python 3.14, a deeply nested body overflows the
                # parser's recursion
                except (ValueError, RecursionError):
                    self.send_error(HTTPStatus.BAD_REQUEST, 'Malformed JSON')

                    return

                if not isinstance(json_content, dict):
                    self.send_error(
                        HTTPStatus.BAD_REQUEST, 'JSON body must be an object'
                    )

                    return

                msg = Message[ObjectPayload](
                    creator=node.name,
                    payload=ObjectPayload.from_dict(json_content),
                )

                node.put(msg)

                self.send_response(HTTPStatus.ACCEPTED)
                self.end_headers()

            def do_GET(self) -> None:
                if self.path == '/health':
                    self.send_response(HTTPStatus.OK)
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()

                    with contextlib.suppress(
                        BrokenPipeError, ConnectionResetError
                    ):
                        self.wfile.write(b'{"status": "ok"}')
                else:
                    self.send_error(HTTPStatus.NOT_FOUND)

        return _Handler
