# NotifierHTTP

Send every received message to an HTTP endpoint, with a `POST` request.

- **Role:** sink
- **Node type:** `NotifierHTTP`
- **Input:** `ObjectPayload`
- **Output:** none
- **Extra:** `notifier-http` (`pip install "juturna-nodes[notifier-http]"`)

## How it works

Messages are serialised and queued, and a dedicated worker sends them one at a
time, so a slow endpoint does not block the pipeline. The pipeline id is added
to the message as `meta['pipe_id']`.

The body is the message serialised once with `Message.to_json()`, whatever the
`content_type`: arrays become lists and bytes become base64 text. Only the
`Content-Type` header changes. Any other `content_type` makes the node fail at
build time.

Failed requests (connection errors and 4xx and 5xx responses) are logged as
warnings and the message is dropped: there are no retries.
When the node stops, the worker is given a few seconds to drain the queue.

The `endpoint` can be changed at runtime through `set_on_config`.

## Arguments

| Argument       | Type  | Default                 | Description                                         |
| -------------- | ----- | ----------------------- | --------------------------------------------------- |
| `endpoint`     | `str` | `http://localhost:8080` | Destination URL, including the port                 |
| `timeout`      | `int` | `20`                    | Request timeout, in seconds                         |
| `content_type` | `str` | `application/json`      | `Content-Type` header, `application/json` or `text/plain`; the body is the message JSON in both cases |

## License

- **Code:** this node is part of juturna-nodes, MIT (its `LICENSE` file).
- **requests:** Apache-2.0 (the license of requests on PyPI).

## Example

```json
{
  "name": "3_dst",
  "type": "NotifierHTTP",
  "configuration": { "endpoint": "http://localhost:8080/transcripts" }
}
```
