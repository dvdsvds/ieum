# Thread Pool
## class dure::Pool
정해진 수의 워커 스레드와 FIFO 큐 하나로 동작합니다. 복사해도 같은 워커를 공유합니다.

| 멤버 | 설명 |
|---|---|
| `Pool(threads = 0)` | 0이면 하드웨어 스레드 수만큼 생성 |
| `post(job)` | 작업 실행. 예외는 출력만 하고 무시 |
| `submit(work)` | 결과를 담은 `std::future` 반환 |
| `size()` | 워커 수 |

큐 크기에는 제한이 없고, 취소나 시간 제한 기능도 없습니다. 작업 안에서 같은 풀의 다른 작업을 기다리면 교착 상태에 빠질 수 있습니다.

## template itda::offload
`<ieum/itda/offload.hpp>`에 정의되어 있습니다. `work`를 풀에서 실행한 뒤, 결과나 예외를 가지고 원래 루프에서 코루틴을 재개합니다.
```cpp
template <class F, class R = std::invoke_result_t<F &>> Task<R> offload(dure::Pool pool, F work);
```
```cpp
{{include offload}}
```
