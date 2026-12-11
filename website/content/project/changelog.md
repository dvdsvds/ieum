# Changelog
## v0.1.2 (2026-12-11)
- Choose the server certificate by SNI with `TlsContext::add_certificate`.
- Require client certificates and give handlers the client's name.
- Send files over plain HTTP/1.1 with `sendfile`.
- Turn off Nagle's algorithm and send TLS records and files in full packets.

## v0.1.1 (2026-12-11)
- HTTP/2, on by default.
- WebSocket server with `Group` and Origin checks.
- Request bodies in pieces with `http::Body`.
- IPv6.
- A time limit for handlers.
- Fixed the lifetime of requests in bound handlers that take `const Request &`.

## v0.1.0 (2026-12-10)
- First release: `itda` (TCP, HTTP, JSON, streaming responses and file serving) and the `dure` thread pool.
