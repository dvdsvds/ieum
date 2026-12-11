# Runtime and TCP
## template Task
`Task<T>` is a lazy, move-only coroutine type. `Async<T>` is an alias of it.

## class EventLoop
| Function | Meaning |
|---|---|
| `spawn(task)` | start a `Task<>` and own it |
| `run()`, `stop()` | run until stopped. `stop` is safe from any thread. |
| `sleep_for(duration)` | awaitable delay |
| `readable(fd, deadline)`, `writable(fd, deadline)` | `false` when the deadline passed |
| `forget(fd)` | call before closing a watched fd |
| `remote()` | a handle that queues work from other threads |
| `current()` | the loop of this thread |

## Free functions
```cpp
template <class T> T block_on(Task<T> task);
EventLoop::SleepAwaiter sleep_for(std::chrono::milliseconds duration);
EventLoop::ExternalAwaiter suspend_until(std::function<void(std::function<void()>)> start);
Task<TcpStream> connect(std::string host, std::uint16_t port, Deadline deadline = no_deadline);
```

## class TcpListener
`TcpListener(loop, host, port, backlog, reuse_port)` listens on a numeric address. `accept()` returns `Task<TcpStream>`. `port()` returns the bound port.

## class TcpStream
| Function | Meaning |
|---|---|
| `read_some(buffer, deadline)` | bytes read, 0 when the peer closed |
| `write_all(data, deadline)` | write everything |
| `send_now(data)` | one non-blocking attempt |
| `close()` | close the socket |

## template State
`State<T>` shares one `T` between all copies. Access it with `->` or `*`. It does not lock.

## template attempt
`attempt(work)` returns the result of `work()` as `std::optional`, or empty if it threw a `std::exception`. For `void` work it returns `bool`.
