# Thread Pool
## class dure::Pool
A fixed set of worker threads with one FIFO queue. Copies share the workers.

| Member | Meaning |
|---|---|
| `Pool(threads = 0)` | 0 means one per hardware thread |
| `post(job)` | run a job. An exception is printed and dropped. |
| `submit(work)` | returns `std::future` of the result |
| `size()` | number of workers |

The queue has no size limit. There is no cancellation or timeout. Waiting inside a job for another job of the same pool can deadlock.

## template itda::offload
From `<ieum/itda/offload.hpp>`. Runs `work` on the pool and resumes the coroutine on its own loop with the result or exception.
```cpp
template <class F, class R = std::invoke_result_t<F &>> Task<R> offload(dure::Pool pool, F work);
```
```cpp
{{include offload}}
```
