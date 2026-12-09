# 2. 코루틴

## 왜 필요한가

네트워크 코드는 대부분의 시간을 기다립니다. 스레드를 세워 두면 연결마다 스레드가 필요하고, 콜백을 쓰면 흐름이 조각납니다. 코루틴은 **중간에 멈췄다가 나중에 이어서 실행하는 함수**라서, 순서대로 읽히는 코드로 여러 연결을 한 스레드에서 처리합니다.

```cpp
while (auto n = co_await stream.read_some(buffer)) co_await stream.write_all(std::span(buffer).first(n));
```

함수 안에 `co_await`, `co_return`, `co_yield` 중 하나가 있으면 코루틴입니다.

## 구성 요소

| 이름 | 역할 | itda에서 |
|---|---|---|
| 코루틴 프레임 | 지역 변수와 멈춘 위치를 담는 메모리 (보통 힙) | 컴파일러가 생성 |
| `promise_type` | 코루틴의 시작, 끝, 반환값, 예외를 정의 | `detail::Promise<T>` |
| `coroutine_handle` | 프레임을 `resume()`, `destroy()`하는 손잡이 | `Task::handle_` |
| awaiter | `co_await`가 어떻게 멈추고 깨어나는지 정의 | `Task`, `IoAwaiter` |

## awaiter의 세 함수

| 함수 | 호출 시점 | 의미 |
|---|---|---|
| `await_ready()` | 멈추기 전 | `true`면 멈추지 않음 |
| `await_suspend(h)` | 멈춘 직후 | 누가 `h`를 깨울지 등록, `false`를 반환하면 바로 재개 |
| `await_resume()` | 재개될 때 | `co_await` 식의 결과값 |

## `Task<T>` 읽기

1. `initial_suspend`가 `suspend_always`라서 만들기만 하면 실행되지 않습니다(lazy).
2. `co_await task`를 하면 `await_suspend`가 자식을 `resume()`합니다.
3. 자식이 바로 끝나면 `false`를 반환해 부모는 멈추지 않습니다.
4. 자식이 I/O를 기다리면 부모를 `continuation`에 저장하고 멈춥니다.
5. 자식이 나중에 끝나면 `final_suspend`가 `continuation`을 재개합니다.
6. `await_resume`가 결과를 꺼내거나 저장해 둔 예외를 다시 던집니다.

3번 방식을 쓰는 이유: 자식으로 제어를 넘기는 symmetric transfer는 GCC 13의 `-O0`, `-O1` 빌드에서 반복 시 스택이 넘쳤습니다.

## 자주 하는 실수

- 참조 매개변수: 코루틴이 멈춘 사이 원본이 사라지면 잘못된 메모리를 읽습니다. `session`이 `TcpStream`을 값으로 받는 이유입니다.
- 캡처가 있는 람다 코루틴: 캡처는 프레임이 아니라 람다 객체에 있어, 람다가 먼저 사라지면 위험합니다.
- `catch` 블록 안에서는 `co_await`를 쓸 수 없습니다.

## 확인 질문

1. `co_await`하지 않고 버린 `Task`는 실행될까요?
2. 예외는 어떤 경로로 자식에서 부모에게 전달될까요?

참고: [cppreference coroutines](https://en.cppreference.com/w/cpp/language/coroutines)
