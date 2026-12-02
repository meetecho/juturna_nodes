import json
import threading
import time

import numpy as np
import pytest

pytest.importorskip('websockets')

from websockets.sync.server import serve  # noqa: E402

from juturna.components import Message  # noqa: E402
from juturna.components import State  # noqa: E402
from juturna.payloads import AudioPayload  # noqa: E402
from juturna.utils.net_utils import get_available_port  # noqa: E402


def _wait_for(condition, timeout=5):
    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:
        if condition():
            return True

        time.sleep(0.02)

    return False


class FakeKroko:
    """Answer each chunk with a transcript, 0.2 s later"""

    def __init__(self, port):
        self.port = port
        self.connections = 0
        self._open = set()
        self._server = None

    def _handler(self, ws):
        self.connections += 1
        self._open.add(ws)

        for chunk in ws:
            time.sleep(0.2)
            ws.send(json.dumps({'text': f'{len(chunk)} bytes'}))

        self._open.discard(ws)

    def start(self):
        self._server = serve(self._handler, '127.0.0.1', self.port)
        threading.Thread(target=self._server.serve_forever, daemon=True).start()

    def restart(self):
        # websockets < 17 does not close the open connections on shutdown
        for ws in list(self._open):
            ws.close()

        self._server.shutdown()
        self.start()

    def close(self):
        self._server.shutdown()


@pytest.fixture
def server():
    server = FakeKroko(get_available_port())
    server.start()

    yield server

    server.close()


@pytest.fixture
def node(server):
    from juturna.nodes import TranscriberKroko

    node = TranscriberKroko(
        ws=f'ws://127.0.0.1:{server.port}',
        node_name='kroko',
        pipe_name='pipe',
    )
    node.link_state(State())
    node.sent = list()
    node.transmit = node.sent.append
    node.warmup()
    node.start()

    yield node

    node.stop()
    node.destroy()


def _chunk(version, samples=160):
    return Message[AudioPayload](
        creator='src',
        version=version,
        payload=AudioPayload(
            audio=np.zeros(samples, dtype=np.float32), sampling_rate=16000
        ),
    )


def test_transcript_of_the_last_chunk_is_transmitted(node):
    node.update(_chunk(1))

    assert _wait_for(lambda: len(node.sent) == 1)
    assert node.sent[0].payload['transcript'] == {'text': '640 bytes'}
    assert node.sent[0].version == 1
    assert node.sent[0].meta['origin'] == 'src'


def _reconnected(node, old):
    # the client socket, not the server counter: the server sees the
    # connection before the client has assigned it
    return _wait_for(lambda: node.ws not in (None, old))


def test_reconnects_after_a_server_restart(node, server):
    old = node.ws
    server.restart()

    assert _reconnected(node, old)

    node.update(_chunk(2))

    assert _wait_for(lambda: len(node.sent) == 1)
    assert node.sent[0].version == 2
    assert server.connections == 2


def test_transcribes_after_stop_and_start(node):
    old = node.ws
    node.stop()
    node.start()

    assert _reconnected(node, old)

    node.update(_chunk(3))

    assert _wait_for(lambda: len(node.sent) == 1)
    assert node.sent[0].version == 3


@pytest.mark.parametrize('end', ['stop', 'kill'])
def test_stop_and_kill_end_the_reader(node, end):
    reader = node._reader
    assert reader.is_alive()

    getattr(node, end)()

    assert not reader.is_alive()
