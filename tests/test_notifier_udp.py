import base64
import json

import pytest

from juturna.components import Message
from juturna.nodes import NotifierUDP
from juturna.payloads import ObjectPayload


class _Socket:
    """Stand-in for the UDP socket: a real one drops bursts of datagrams"""

    def __init__(self):
        self.sent = []

    def sendto(self, data, address):
        self.sent.append(data)


def _notifier(payload_size=1024, max_chunks=1000):
    node = NotifierUDP(
        endpoint='127.0.0.1',
        port=12345,
        payload_size=payload_size,
        max_sequence=9999,
        max_chunks=max_chunks,
        encoding='utf8',
        node_name='udp',
        pipe_name='pipe',
    )
    node._socket = _Socket()

    return node


def _message(text, version=7):
    payload = ObjectPayload.from_dict({'text': text})

    return Message(creator='src', version=version, payload=payload)


@pytest.mark.parametrize(
    'payload_size, text',
    [
        (1024, 'short'),
        (1024, 'x' * 585),  # one fragment, near data_size
        (1024, 'é' * 2000),
        (80, 'y' * 300),
        (60, 'z' * 2000),
    ],
    ids=['one', 'one-full', 'non-ascii', 'two-digit-tot', 'three-digit-tot'],
)
def test_datagrams_reassemble_into_the_message(payload_size, text):
    node = _notifier(payload_size)
    message = _message(text)
    node.update(message)

    datagrams = node._socket.sent
    chunks = [json.loads(d) for d in datagrams]
    data = ''.join(c['data'] for c in chunks)

    assert all(len(d) <= payload_size for d in datagrams)
    assert [c['frag'] for c in chunks] == list(range(len(chunks)))
    assert all(c['tot'] == len(chunks) for c in chunks)
    assert all(c['seq'] == 7 for c in chunks)
    assert all(c['data'] for c in chunks)
    assert base64.b64decode(data).decode('utf8') == message.to_json()


def test_message_over_max_chunks_is_rejected_unsent():
    node = _notifier(80, max_chunks=10)

    with pytest.raises(ValueError, match='max_chunks'):
        node.update(_message('y' * 300))

    assert node._socket.sent == []


def test_longest_seq_and_tot_still_fit_in_payload_size():
    # tot can reach max_chunks, one digit more than max_chunks - 1
    node = _notifier(80, max_chunks=10)
    text = 'y'

    while len(node._prepare_chunks(_message(text), 9998)) < 10:
        text += 'y'

    node.update(_message(text, version=9998))

    assert len(node._socket.sent) == 10
    assert all(len(d) <= 80 for d in node._socket.sent)


def test_too_small_payload_size_is_refused():
    with pytest.raises(ValueError, match='payload_size'):
        _notifier(payload_size=40)


def test_frame_is_ascii_whatever_the_message_encoding():
    node = NotifierUDP(
        endpoint='127.0.0.1',
        port=12345,
        payload_size=1024,
        max_sequence=9999,
        max_chunks=1000,
        encoding='utf16',
        node_name='udp',
        pipe_name='pipe',
    )
    node._socket = _Socket()
    message = _message('x' * 2000)
    node.update(message)

    chunks = [json.loads(d.decode('ascii')) for d in node._socket.sent]
    data = ''.join(c['data'] for c in chunks)

    assert all(len(d) <= 1024 for d in node._socket.sent)
    assert base64.b64decode(data).decode('utf16') == message.to_json()
