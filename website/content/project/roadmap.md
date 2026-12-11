# Roadmap
There are no release dates.

## Planned
| Item | Area |
|---|---|
| HTTP/2 client | itda |
| kTLS | itda |
| io_uring | itda |
| Memory library | IEUM |

## Known limitations
- No task cancellation. A handler past its time limit still runs to its end.
- The client reuses no connections and follows no redirects.
- File serving has no `Range` requests or cache headers.
- Name lookup and file reads block the event loop.
- No WebSocket client or compression.

Run the server behind a reverse proxy rather than exposing it to the internet.
