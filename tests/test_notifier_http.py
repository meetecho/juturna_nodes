import http.server
import json
import logging
import threading
import time

import numpy as np
import pytest

from juturna.components import Message
from juturna.payloads import ObjectPayload
from juturna.utils.net_utils import get_available_port


pytest.importorskip('requests')

from juturna.nodes import NotifierHTTP  # noqa: E402


def _wait_for(condition, timeout=5):
    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:
        if condition():
            return True

        time.sleep(0.02)

    return False


@pytest.fixture(autouse=True)
def _fast_sender(monkeypatch):
    # the sender sees the stop event only when its queue read times out
    monkeypatch.setattr(
        'juturna.nodes._notifier_http.notifier_http.JUTURNA_THREAD_JOIN_TIMEOUT',
        0.05,
    )


@pytest.fixture
def server():
    """Local HTTP server that records each request and answers ``status``"""

    class _Handler(http.server.BaseHTTPRequestHandler):
        def do_POST(self):  # noqa: N802
            length = int(self.headers['Content-Length'])
            srv.received.append(
                (self.headers['Content-Type'], self.rfile.read(length))
            )
            self.send_response(srv.status)
            self.end_headers()

        def log_message(self, *args):
            pass

    srv = http.server.HTTPServer(('127.0.0.1', 0), _Handler)
    srv.received = list()
    srv.status = 200
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    yield srv

    srv.shutdown()
    srv.server_close()


def _delivery_warned(caplog):
    return any(
        r.levelno == logging.WARNING and 'not sent' in r.getMessage()
        for r in caplog.records
    )


@pytest.fixture
def jt_caplog(caplog, monkeypatch):
    monkeypatch.setattr(logging.getLogger('jt'), 'propagate', True)
    caplog.set_level(logging.INFO)

    return caplog


def _send(endpoint, content_type, payload):
    node = NotifierHTTP(
        endpoint=endpoint,
        timeout=1,
        content_type=content_type,
        node_name='http',
        pipe_name='pipe',
    )
    message = Message[ObjectPayload](
        creator='src', version=3, payload=ObjectPayload.from_dict(payload)
    )
    node.start()

    try:
        node.put(message)
    finally:
        node.stop()

    return message


@pytest.mark.parametrize('content_type', ['application/json', 'text/plain'])
def test_body_is_the_message_serialised_once(server, content_type):
    url = f'http://127.0.0.1:{server.server_port}'
    message = _send(url, content_type, {'text': 'hi', 'n': 1})

    assert _wait_for(lambda: server.received)
    header, body = server.received[0]
    sent = json.loads(body)
    expected = json.loads(message.to_json())

    assert header == content_type
    assert isinstance(sent, dict)
    assert sent['payload'] == expected['payload']
    assert sent['creator'] == expected['creator']
    assert sent['version'] == expected['version']
    assert sent['meta']['pipe_id'] is None


def test_numpy_payload_is_delivered_as_json(server):
    url = f'http://127.0.0.1:{server.server_port}'
    _send(url, 'application/json', {'audio': np.arange(3)})

    assert _wait_for(lambda: server.received)
    assert json.loads(server.received[0][1])['payload'] == {'audio': [0, 1, 2]}


def test_error_response_is_logged_as_warning(server, jt_caplog):
    server.status = 500
    _send(f'http://127.0.0.1:{server.server_port}', 'text/plain', {'n': 1})

    assert _wait_for(lambda: _delivery_warned(jt_caplog))


def test_unreachable_endpoint_is_logged_as_warning(jt_caplog):
    url = f'http://127.0.0.1:{get_available_port()}'
    _send(url, 'application/json', {'n': 1})

    assert _wait_for(lambda: _delivery_warned(jt_caplog))


def test_unsupported_content_type_is_rejected_at_build():
    with pytest.raises(ValueError, match='text/html'):
        NotifierHTTP(
            endpoint='http://127.0.0.1:1',
            timeout=1,
            content_type='text/html',
            node_name='http',
            pipe_name='pipe',
        )
