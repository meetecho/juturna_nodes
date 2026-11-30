# file_watcher

## Node type: source

## Node class name: FileWatcher

## Node name: file_watcher

## Pattern

Only paths matching `pattern`, a glob, produce a message. With watchdog 7 the
pattern is matched against the whole path relative to `location`, so `*` and
`*.wav` only match files directly in `location`: with `recursive` enabled, use
`**` (the default) or `**/*.wav` to include the subfolders.

## License

- **Code:** this node is part of juturna-nodes, MIT (its `LICENSE` file).
- **watchdog:** Apache-2.0 (the license of watchdog on PyPI).
