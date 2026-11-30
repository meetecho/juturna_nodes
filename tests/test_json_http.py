import http.client
import socket
import time

import pytest

from juturna.components import State
from juturna.utils.net_utils import get_available_port


def _wait_for(condition, timeout=2):
    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:
        if condition():
            return True

        time.sleep(0.02)

    return False


@pytest.fixture
def node(monkeypatch):
    from juturna.nodes import JsonHTTP
    from juturna.nodes._json_http import json_http

    # keep the stalled-client test fast; the handler reads it at warmup
    monkeypatch.setattr(json_http, 'REQUEST_TIMEOUT', 0.3)

    node = JsonHTTP(
        host='127.0.0.1',
        port=get_available_port(),
        endpoint='in',
        node_name='http_in',
        pipe_name='pipe',
    )
    node.link_state(State())
    node.sent = list()
    node.transmit = node.sent.append
    node.warmup()
    node.start()

    yield node

    node.destroy()


def _post(node, body, headers, timeout=2):
    conn = http.client.HTTPConnection('127.0.0.1', node._port, timeout=timeout)

    try:
        conn.putrequest('POST', '/in')

        for key, value in headers.items():
            conn.putheader(key, value)

        conn.endheaders(body)

        return conn.getresponse().status
    finally:
        conn.close()


def _json_headers(body, content_type='application/json'):
    return {'Content-Type': content_type, 'Content-Length': str(len(body))}


def test_accepts_json_content_type_with_parameters(node):
    body = b'{"a": 1}'
    headers = _json_headers(body, 'application/json; charset=utf-8')

    assert _post(node, body, headers) == 202
    assert _wait_for(lambda: len(node.sent) == 1)
    assert node.sent[0].payload['a'] == 1


@pytest.mark.parametrize(
    'body, headers',
    [
        (b'{"a": 1}', _json_headers(b'{"a": 1}', 'text/plain')),
        (b'[1, 2]', _json_headers(b'[1, 2]')),
        (b'"x"', _json_headers(b'"x"')),
        (b'{"a": 1}', {'Content-Type': 'application/json'}),
        (
            b'{"a": 1}',
            {'Content-Type': 'application/json', 'Content-Length': 'abc'},
        ),
        (
            b'{"a": 1}',
            {'Content-Type': 'application/json', 'Content-Length': '-1'},
        ),
    ],
    ids=[
        'other media type',
        'array body',
        'string body',
        'missing length',
        'non-numeric length',
        'negative length',
    ],
)
def test_rejects_bad_request_without_queuing(node, body, headers):
    assert _post(node, body, headers) == 400
    # a valid request after the bad one proves the bad one queued nothing
    assert _post(node, b'{"ok": 1}', _json_headers(b'{"ok": 1}')) == 202
    assert _wait_for(lambda: len(node.sent) == 1)
    assert node.sent[0].payload == {'ok': 1}


def test_deeply_nested_body_does_not_break_the_server(node):
    # python < 3.14 overflows its recursion limit here, 3.14 parses it
    deep = b'{"a":' + b'[' * 100000 + b']' * 100000 + b'}'

    assert _post(node, deep, _json_headers(deep)) in (202, 400)
    assert _post(node, b'{"ok": 1}', _json_headers(b'{"ok": 1}')) == 202
    assert _wait_for(lambda: node.sent and node.sent[-1].payload == {'ok': 1})


def test_rejects_too_large_body_without_reading_it(node):
    from juturna.nodes._json_http import json_http

    headers = {
        'Content-Type': 'application/json',
        'Content-Length': str(json_http.MAX_BODY_SIZE + 1),
    }

    # no body sent: the server does not read it, and unread data would reset
    assert _post(node, b'', headers) == 413
    assert _post(node, b'{"ok": 1}', _json_headers(b'{"ok": 1}')) == 202
    assert _wait_for(lambda: len(node.sent) == 1)


def test_stalled_client_does_not_block_other_requests(node):
    stalled = socket.create_connection(('127.0.0.1', node._port))

    try:
        stalled.sendall(
            b'POST /in HTTP/1.1\r\n'
            b'Host: 127.0.0.1\r\n'
            b'Content-Type: application/json\r\n'
            b'Content-Length: 100\r\n\r\n'
            b'{"partial":'
        )

        body = b'{"a": 1}'
        assert _post(node, body, _json_headers(body), timeout=3) == 202
        assert _wait_for(lambda: len(node.sent) == 1)
    finally:
        stalled.close()
