# Architecture
## Libraries
The repository builds each library under `libs/` on its own and registers it as `ieum::<name>`.

| Library | Role | Depends on |
|---|---|---|
| `itda` | Networking | Threads. OpenSSL for the TLS module. |
| `dure` | Thread pool | Threads |

`<ieum/itda/offload.hpp>` is the bridge between the two. It is header only and needs both targets linked.

## Layers of itda
| Layer | Sources |
|---|---|
| Runtime | `event_loop.cpp`, `task.hpp` |
| Transport | `tcp.cpp`, `tls.cpp` |
| HTTP | `http_message.cpp`, `http_router.cpp`, `http_server.cpp`, `http_client.cpp`, `http_files.cpp` |
| HTTP/2 | `http2.cpp`, `hpack.cpp` |
| WebSocket and data | `websocket.cpp`, `encoding.cpp`, `json.cpp` |

## Threading
`EventLoop` is a single-threaded epoll loop. With `Options::threads` above 1, `http::run` starts that many loops on their own threads. Each has its own `SO_REUSEPORT` listener and its own copy of the handler.

## Fairness
After 32 operations a busy connection yields so that other connections run. Code that computes for a long time without `co_await` does not yield.
