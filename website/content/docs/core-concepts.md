# Core Concepts
## Handlers
A handler is a function that takes a request by value and returns a response. These shapes are accepted.

| Shape | Use it when |
|---|---|
| `Response f()` | the request does not matter |
| `Response f(Request)` | you read the request |
| `Async<Response> f(Request)` | you `co_await` |
| `f(Request, values...)` or `f(values...)` | you pass state at registration |
| `f(EventLoop &, Request)` | you need the event loop |
| `Async<Response> f(Request, http::Body)` | you read the body in pieces |

## Async
`itda::Async<T>` is a lazy coroutine that returns `T`. Calling a function does not run it. `co_await`, `EventLoop::spawn` or `block_on` runs it.
```cpp
{{include async}}
```

## Event loop
One `EventLoop` runs on one thread. While a coroutine waits, the loop runs other work. A blocking call such as a synchronous database query or `std::this_thread::sleep_for` stops every connection on that loop. Move such work to a thread pool with [`itda::offload`](@api/dure).

## Errors
| What happens | Result |
|---|---|
| `http::Error` thrown from a handler | its status with `{"error": message}` |
| Bad input in `json()`, `param_int()`, `query_int()` | 400 |
| An exception escapes a spawned task | printed to standard error, only that task ends |
