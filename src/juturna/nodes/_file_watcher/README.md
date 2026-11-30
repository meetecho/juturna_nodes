# file_watcher

## Node type: source

## Node class name: FileWatcher

## Node name: file_watcher

## Extra: `file-watcher` (`pip install "juturna-nodes[file-watcher]"`)

## Pattern

Only paths matching `pattern`, a glob, produce a message. The supported
watchdog versions (6 and 7) match it differently:

- watchdog 7 matches the whole path relative to `location`, so `*` and `*.wav`
  only match files directly in `location`;
- watchdog 6 matches the end of the path, so `*.wav` also matches files in the
  subfolders.

With `recursive` enabled, `**` (the default) and `**/*.wav` include the
subfolders with both versions.

## License

- **Code:** this node is part of juturna-nodes, MIT (its `LICENSE` file).
- **watchdog:** Apache-2.0 (the license of watchdog on PyPI).
