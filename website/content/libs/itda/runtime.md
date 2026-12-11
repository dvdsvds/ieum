# Runtime and TCP
## template Task
`Task<T>`는 지연 실행되는 이동 전용 코루틴 타입입니다. `Async<T>`는 같은 타입의 별칭입니다.

## class EventLoop
| 함수 | 설명 |
|---|---|
| `spawn(task)` | `Task<>`를 시작하고 수명을 맡음 |
| `run()`, `stop()` | `stop`이 불릴 때까지 실행. `stop`은 다른 스레드에서 불러도 안전 |
| `sleep_for(duration)` | `co_await`로 기다리는 지연 |
| `readable(fd, deadline)`, `writable(fd, deadline)` | 기한이 지나면 `false` |
| `forget(fd)` | 감시 중인 fd를 닫기 전에 호출 |
| `remote()` | 다른 스레드에서 이 루프에 작업을 넣는 핸들 |
| `current()` | 현재 스레드의 루프 |

## 자유 함수
```cpp
template <class T> T block_on(Task<T> task);
EventLoop::SleepAwaiter sleep_for(std::chrono::milliseconds duration);
EventLoop::ExternalAwaiter suspend_until(std::function<void(std::function<void()>)> start);
Task<TcpStream> connect(std::string host, std::uint16_t port, Deadline deadline = no_deadline);
```

## class TcpListener
`TcpListener(loop, host, port, backlog, reuse_port)`는 숫자 IP 주소에 바인딩해 연결을 기다립니다. `accept()`는 `Task<TcpStream>`을, `port()`는 실제로 바인딩된 포트를 돌려줍니다.

## class TcpStream
| 함수 | 설명 |
|---|---|
| `read_some(buffer, deadline)` | 읽은 바이트 수. 상대가 연결을 닫으면 0 |
| `write_all(data, deadline)` | 데이터를 모두 보낼 때까지 전송 |
| `send_now(data)` | 블로킹 없이 한 번만 전송 시도 |
| `close()` | 소켓 닫기 |

## template itda::offload
`<ieum/itda/offload.hpp>`에 정의되어 있습니다. 블로킹 작업 `work`를 dure 스레드 풀에서 실행한 뒤, 결과나 예외를 가지고 원래 루프에서 코루틴을 재개합니다. `ieum::itda`와 `ieum::dure`를 함께 링크해야 합니다.
```cpp
template <class F, class R = std::invoke_result_t<F &>> Task<R> offload(dure::Pool pool, F work);
```
```cpp
{{include offload}}
```

## template State
`State<T>`는 복사본끼리 `T` 하나를 공유합니다. `->`나 `*`로 접근하며, 잠금은 하지 않습니다.

## template attempt
`attempt(work)`는 `work()`의 결과를 `std::optional`로 돌려주고, `std::exception`이 발생하면 빈 값을 돌려줍니다. 반환형이 `void`인 작업이면 성공 여부를 `bool`로 돌려줍니다.
