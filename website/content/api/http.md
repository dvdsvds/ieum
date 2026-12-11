# HTTP Server
## run
Starts a server, stops on SIGINT or SIGTERM, then returns.
```cpp
template <class F, class... Args> void run(const Options &options, F handler, Args... args);
template <class F, class... Args> void run(std::uint16_t port, F handler, Args... args);
```

## serve
Accepts connections on a listener you own until the loop stops.
```cpp
Task<> serve(EventLoop &loop, TcpListener &listener, Handler handler, Timeouts timeouts = {}, Limits limits = {});
```

## struct Options
| Member | Default | Meaning |
|---|---|---|
| `host` | `"127.0.0.1"` | Listen address |
| `port` | `8080` | Listen port |
| `threads` | `1` | Number of event loops |
| `timeouts`, `limits` | see below | |
| `certificate`, `private_key` | empty | PEM files. Serves HTTPS with the TLS module. |

## class Router
| Function | Meaning |
|---|---|
| `get`, `post`, `put`, `patch`, `del` `(pattern, handler, args...)` | Register a route. Returns `Router &`. |
| `websocket(pattern, handler, args...)` | A GET route that upgrades to WebSocket |
| `files(prefix, directory)` | Serve files on GET and HEAD |
| `allow_origin(origin)` | Allow one more WebSocket origin, or `"*"` |

Patterns are exact paths or contain `:name` segments. The first registered route wins. A path that matches under another method gets 405, no match gets 404.

## struct Request
| Member or function | Returns |
|---|---|
| `method`, `target`, `body`, `headers` | as received |
| `major_version`, `minor_version` | 2 and 0 over HTTP/2 |
| `client_name` | CN of a verified client certificate, else empty |
| `header(name, fallback)` | first header value, case-insensitive |
| `param(name, fallback)` | path parameter |
| `query(name, fallback)` | percent-decoded query value |
| `param_int(name)` | `std::int64_t`, throws `BadRequest` |
| `query_int(name, fallback)` | `std::int64_t`, throws `BadRequest` |
| `has_header`, `has_param`, `has_query` | `bool` |
| `path()` | target without the query string |
| `json()` | `Json`, throws `BadRequest` |
| `header_view(name)`, `path_view()` | views that live as long as the request |

## struct Response
Members are `status`, `headers` and `body`.

| Static function | Result |
|---|---|
| `text(body, status)` | `text/plain; charset=utf-8` |
| `html(body, status)` | `text/html; charset=utf-8` |
| `json(value, status)` | `application/json`, from `Json` or a string |
| `redirect(location, status = 302)` | `Location` header |
| `file(path)` | a file, 404 if it cannot be opened. Never build the path from request data. |
| `stream(type, next, status)` | pieces from `next()`, ended by `std::nullopt` |

## class Body
`Task<std::optional<std::string>> next()` returns the next piece of the request body, or `std::nullopt` after the last.

## class Error, class BadRequest
`Error(int status, const std::string &message)` answers with that status. `BadRequest` derives from `std::invalid_argument` and answers 400.

## struct Timeouts
| Member | Default | Applies to |
|---|---|---|
| `idle` | 60 s | waiting for a request |
| `header` | 10 s | the whole header |
| `body` | 30 s | the whole body, or each piece |
| `write` | 30 s | the response, or each piece |
| `handshake` | 10 s | TLS handshake |
| `handler` | 30 s | a suspended handler. 0 means no limit. |
| `ping` | 30 s | silent WebSocket. 0 means none. |

## struct Limits
| Member | Default |
|---|---|
| `max_connections` | 0 (file descriptor limit minus a reserve) |
| `accept_backoff` | 50 ms |
| `max_streamed_body` | 100 MiB |
| `max_message_size` | 1 MiB |
| `max_send_queue` | 4 MiB |
| `http2` | `true` |
