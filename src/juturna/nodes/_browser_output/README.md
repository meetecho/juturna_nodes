# browser_output

Sink node delivering every message it receives to the web page hosting a
browser-only pipeline (Pyodide + `BrowserTransport`).

## Node type: sink

## Node class name: BrowserOutput

## Node name: browser_output

## Extra: `browser-output` (`pip install "juturna-nodes[browser-output]"`)

## How it works

`update()` encodes the message in the wire format of
`juturna/transport/browser/_io.py` and posts it to the page with the
Worker's `postMessage`. Arrays reach the page as typed arrays.

## Arguments

None.

## Input message

Any message whose payload is an `AudioPayload`, `ImagePayload`,
`BytesPayload` or `ObjectPayload`. Other payload types raise `TypeError`,
which the node logs and counts in `update_failures` without stopping.

- Audio: `audio` (flattened), `sampling_rate`, `channels`, `start`, `end`,
  `audio_format`.
- Image: `image` (flattened), `width`, `height`, `depth`, `pixel_format`,
  `timestamp`. A page needs `width`, `height` and `depth` to rebuild the
  image.
- `meta`: sent as JSON; values that are not JSON-compatible are converted
  with `str()`. No key is required.

## Output message

Nothing goes down the pipeline. The page receives, through `postMessage`:

```
{type: 'output', node: <node name>,
 message: {kind, payload, meta, creator, id, created_at}}
```

`kind` is `audio`, `image`, `bytes` or `object`, and `payload` carries the
fields listed above.

## License

- **Code:** this node is part of juturna-nodes, MIT (its `LICENSE` file).
- **Pyodide:** the node runs in the browser on
  [Pyodide](https://github.com/pyodide/pyodide), MPL-2.0.
