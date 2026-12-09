# 4. epoll과 이벤트 루프

## epoll

많은 fd 중 **지금 읽거나 쓸 수 있는 것**을 알려주는 리눅스 기능입니다.

| 호출 | 하는 일 |
|---|---|
| `epoll_create1` | 감시 객체 생성 |
| `epoll_ctl` | fd 추가(`ADD`), 변경(`MOD`), 제거(`DEL`) |
| `epoll_wait` | 준비된 이벤트를 기다림 |

| 플래그 | 의미 |
|---|---|
| `EPOLLIN`, `EPOLLOUT` | 읽기, 쓰기 가능 |
| `EPOLLRDHUP`, `EPOLLHUP`, `EPOLLERR` | 상대 종료, 끊김, 오류 |
| `EPOLLET` | edge-triggered: 변화가 있을 때만 알림 |
| `EPOLLONESHOT` | 한 번 알린 뒤 다시 등록할 때까지 끔 (itda는 쓰지 않음) |

## level-triggered와 edge-triggered

- level-triggered(기본): 조건이 유지되는 동안 계속 알립니다. 쓰기 쉽지만 알림 순서와 `epoll_ctl` 호출 때문에 비용이 듭니다.
- edge-triggered(`EPOLLET`): 상태가 **변했을 때 한 번** 알립니다. 호출이 적고 순서가 공정하지만, **놓치면 다시 알려주지 않습니다.**

itda는 edge-triggered를 쓰고 규칙 세 가지를 지킵니다.

1. 기다리기 전에 먼저 시도하고 `EAGAIN`일 때만 기다립니다.
2. 기다리는 사람이 없을 때 온 이벤트는 "준비됨" 표시로 기억합니다.
3. 상대 종료나 오류는 읽어도 사라지지 않으므로 표시를 계속 유지합니다.

3번을 빠뜨렸을 때 실제로 연결이 영원히 멈췄습니다. 마지막 데이터와 종료 신호가 한 이벤트로 합쳐져 오는데, 데이터만 읽고 "비었다"고 판단해 새 이벤트를 기다렸기 때문입니다. 이 과정은 [p99 지연 분석](../benchmarks/p99-analysis.md)에 있습니다.

## 이벤트 루프 한 바퀴

1. `next_timeout()`으로 가장 이른 마감까지 남은 시간을 구합니다.
2. `epoll_wait`로 기다립니다.
3. 준비된 fd의 대기자를 `release`하고 코루틴을 `resume()`합니다.
4. `expire()`가 마감이 지난 대기자를 `timed_out`으로 표시하고 깨웁니다.
5. 기다리는 작업이 없거나 `stop()`이 호출되면 끝납니다.

## `co_await loop.readable(fd)`의 흐름

`IoAwaiter` → `await_suspend` → `watch` → `arm`(`epoll_ctl`) → 멈춤 → 이벤트 도착 → `resume` → `recv` 재시도

## 코드의 세부 장치

- `roots_`: `spawn`한 코루틴 목록. 루프가 사라질 때 남은 프레임을 해제합니다.
- `eventfd`: 다른 스레드의 `stop()`이 `epoll_wait`를 깨우는 통로입니다.
- `std::multimap`: 마감 시각순으로 정렬되어 첫 항목이 가장 이릅니다.
- `resume()` 뒤에는 `Watch` 참조가 무효일 수 있어 핸들을 먼저 복사합니다.

## 단일 스레드의 의미

잠금이 필요 없는 대신, 핸들러에서 오래 계산하거나 블로킹 호출(`sleep`, 동기 DB 호출)을 하면 **모든 연결이 멈춥니다.**

## 확인 질문

1. edge-triggered에서 기다리는 작업이 없을 때 이벤트가 오면 어떻게 해야 할까요?
2. 직전 `recv`가 버퍼보다 적게 읽었을 때 다음 `recv`를 건너뛰어도 데이터는 놓치지 않지만 종료 신호는 놓칠 수 있는 이유는 무엇일까요?
3. 타이머가 없을 때 `epoll_wait`의 제한 시간 `-1`은 무슨 뜻일까요?

참고: `man 7 epoll`, `man 2 eventfd`
