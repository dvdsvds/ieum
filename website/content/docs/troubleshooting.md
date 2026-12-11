# Troubleshooting
## Nothing happens when I call a function
A coroutine runs only when awaited. The compiler warns about a discarded task.
```cpp
stream.write_all(data);          // sends nothing
co_await stream.write_all(data); // sends
```

## Crashes after a co_await
A spawned coroutine can outlive the caller's local variables. Take parameters by value.

## Every connection stalls
A blocking call is running on the event loop. Use [`itda::offload`](@api/dure).

## Other machines cannot connect
`Options::host` is `127.0.0.1` by default. Set `0.0.0.0` for IPv4 or `::` for IPv4 and IPv6.

## Link errors with TLS headers
Set `ITDA_TLS` to `ON` and link `ieum::itda_tls`.

## The server answers 503
A handler suspended for longer than `Timeouts::handler` (30 s). The handler still runs to its end.

## The server answers 413
A body received whole is limited to 1 MiB. Take `http::Body` to receive larger ones, up to `Limits::max_streamed_body` (100 MiB).

## A browser gets 403 on a WebSocket
The page is on another origin. Add it with `Router::allow_origin`.

## Finding lifetime bugs
Build with `-DIEUM_SANITIZE=ON`.
