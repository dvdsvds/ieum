# 런타임과 TCP
## template Task
`Task<T>`는 지연 실행되는 이동 전용 코루틴 타입입니다. `Async<T>`는 그 별칭입니다.

## class EventLoop
| 함수 | 의미 |
|---|---|
| `spawn(task)` | `Task<>`를 시작하고 소유 |
| `run()`, `stop()` | 멈출 때까지 실행. `stop`은 어느 스레드에서든 안전합니다. |
| `sleep_for(duration)` | await 가능한 지연 |
| `readable(fd, deadline)`, `writable(fd, deadline)` | 기한이 지나면 `false` |
| `forget(fd)` | 감시 중인 fd를 닫기 전에 호출 |
| `remote()` | 다른 스레드에서 작업을 넣는 핸들 |
| `current()` | 이 스레드의 루프 |

## 자유 함수
```cpp
template <class T> T block_on(Task<T> task);
EventLoop::SleepAwaiter sleep_for(std::chrono::milliseconds duration);
EventLoop::ExternalAwaiter suspend_until(std::function<void(std::function<void()>)> start);
Task<TcpStream> connect(std::string host, std::uint16_t port, Deadline deadline = no_deadline);
```

## class TcpListener
`TcpListener(loop, host, port, backlog, reuse_port)`는 숫자 주소에서 대기합니다. `accept()`는 `Task<TcpStream>`을 반환하고, `port()`는 바인딩된 포트를 반환합니다.

## class TcpStream
| 함수 | 의미 |
|---|---|
| `read_some(buffer, deadline)` | 읽은 바이트 수, 상대가 닫으면 0 |
| `write_all(data, deadline)` | 전부 쓰기 |
| `send_now(data)` | 논블로킹으로 한 번 시도 |
| `close()` | 소켓 닫기 |

## template State
`State<T>`는 모든 복사본이 `T` 하나를 공유합니다. `->`나 `*`로 접근합니다. 잠금은 하지 않습니다.

## template attempt
`attempt(work)`는 `work()`의 결과를 `std::optional`로 반환하고, `std::exception`을 던지면 빈 값을 반환합니다. `void` 작업에는 `bool`을 반환합니다.
