import json
import time

import pytest

from juturna.components import State


pytest.importorskip('watchdog')


def _wait_for(condition, timeout=5):
    deadline = time.monotonic() + timeout

    while time.monotonic() < deadline:
        if condition():
            return True

        time.sleep(0.05)

    return False


@pytest.fixture
def watcher(tmp_path):
    from juturna.nodes import FileWatcher

    node = FileWatcher(
        location=str(tmp_path),
        pattern='*.wav',
        recursive=False,
        ignore_directories=True,
        ignore_updates=True,
        ignore_deletions=True,
        node_name='watcher',
        pipe_name='pipe',
    )
    node.link_state(State())
    node.sent = list()
    node.transmit = node.sent.append

    yield node

    node.stop()


def test_only_files_matching_pattern_produce_a_json_message(watcher, tmp_path):
    watcher.warmup()
    watcher.start()

    # the observer delivers events in order: once b.wav is seen, a.txt would
    # already have been sent if the pattern were ignored
    (tmp_path / 'a.txt').touch()
    (tmp_path / 'b.wav').touch()
    assert _wait_for(lambda: len(watcher.sent) >= 1)

    assert len(watcher.sent) == 1
    payload = json.loads(watcher.sent[0].to_json())['payload']
    assert payload['src_path'] == str((tmp_path / 'b.wav').resolve())


def test_watchdog_event_is_not_mutated(watcher, tmp_path):
    from watchdog.events import FileCreatedEvent

    event = FileCreatedEvent(str(tmp_path / 'c.wav'))
    watcher._handler.on_created(event)

    assert event.src_path == str(tmp_path / 'c.wav')


def test_default_pattern_includes_subfolders_when_recursive(
    tmp_path, monkeypatch
):
    import importlib.resources
    import tomllib

    from juturna.nodes import FileWatcher

    config = importlib.resources.files(FileWatcher.__module__) / 'config.toml'
    arguments = tomllib.loads(config.read_text())['arguments']

    # the default location is relative: './'
    monkeypatch.chdir(tmp_path)
    (tmp_path / 'sub').mkdir()
    node = FileWatcher(
        **(arguments | {'recursive': True}),
        node_name='watcher',
        pipe_name='pipe',
    )
    node.link_state(State())
    node.sent = list()
    node.transmit = node.sent.append
    node.warmup()
    node.start()

    try:
        (tmp_path / 'sub' / 'b.wav').touch()
        assert _wait_for(lambda: len(node.sent) >= 1)
    finally:
        node.stop()
