# json_http

Spawn a minimal HTTP server listening for incoming `POST` requests on a
configurable endpoint.

- The body must be a JSON object, sent with `Content-Type: application/json`
  (parameters such as `; charset=utf-8` are allowed) and a positive
  `Content-Length`. A valid request gets `202`. Invalid headers or body get
  `400`, a body larger than 1 MiB gets `413`, another path gets `404`; none of
  them puts anything on the node queue.
- The server handles one request at a time. A client that sends nothing for
  5 seconds is disconnected, but a client that keeps sending a few bytes at a
  time still holds the server: do not expose the node beyond trusted clients.

## Node type: source

## Node class name: JsonHTTP

## Node name: json_http

## Extra: `json-http` (`pip install "juturna-nodes[json-http]"`)

## License

- **Code:** this node is part of juturna-nodes, MIT (its `LICENSE` file).
- **Third-party runtime:** none beyond the juturna core (MIT); the node
  uses the Python standard library.
