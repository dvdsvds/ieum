# 스레드 풀
## class dure::Pool
고정된 워커 스레드와 FIFO 큐 하나로 이루어집니다. 복사본은 워커를 공유합니다.

| 멤버 | 의미 |
|---|---|
| `Pool(threads = 0)` | 0이면 하드웨어 스레드마다 하나 |
| `post(job)` | 작업 실행. 예외는 출력되고 버려집니다. |
| `submit(work)` | 결과의 `std::future`를 반환 |
| `size()` | 워커 수 |

큐에는 크기 제한이 없습니다. 취소나 시간 제한은 없습니다. 작업 안에서 같은 풀의 다른 작업을 기다리면 교착 상태가 될 수 있습니다.

## template itda::offload
`<ieum/itda/offload.hpp>`에 있습니다. `work`를 풀에서 실행하고, 결과나 예외를 가지고 코루틴을 원래 루프에서 다시 시작합니다.
```cpp
template <class F, class R = std::invoke_result_t<F &>> Task<R> offload(dure::Pool pool, F work);
```
```cpp
{{include offload}}
```
