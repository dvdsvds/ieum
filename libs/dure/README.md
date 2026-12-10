# dure

dure는 C++20 동시성 라이브러리입니다. [IEUM](../../README.md) 컬렉션의 두 번째 라이브러리입니다. 이름은 마을의 공동 노동 조직인 "두레"에서 왔습니다.

현재 개발 초기 단계이며 API가 변경될 수 있습니다.

## 기능

- 고정 크기 스레드 풀 `dure::Pool`
- 작업 결과를 `std::future`로 받는 `submit`
- itda 코루틴에서 작업을 기다리는 `co_await dure::run(pool, 작업)`

## 헤더와 CMake 대상

| 사용하는 기능 | 헤더 | 링크할 대상 |
|---|---|---|
| 스레드 풀 | `<ieum/dure.hpp>` | `ieum::dure` |
| itda 코루틴에서 작업 대기 | `<ieum/dure/itda.hpp>` | `ieum::dure`, `ieum::itda` |

```cmake
find_package(ieum REQUIRED COMPONENTS itda dure)
target_link_libraries(app PRIVATE ieum::itda ieum::dure)
```

## 사용 예

```cpp
#include <ieum/dure.hpp>

namespace dure = ieum::dure;

dure::Pool pool(4);                                  // 0 또는 생략: 하드웨어 스레드 수
auto result = pool.submit([] { return 6 * 7; });     // std::future<int>
pool.post([] { /* 결과가 필요 없는 작업 */ });
int value = result.get();
```

itda 핸들러에서 블로킹 작업을 실행합니다. 이벤트 루프는 그동안 다른 연결을 처리합니다. 전체 코드는 [offload.cpp](examples/offload.cpp)에 있습니다.

```cpp
itda::Task<Response> slow(Request, dure::Pool pool) {
    const auto text = co_await dure::run(pool, [] { return read_slowly(); });
    co_return Response::text(text);
}

router.get("/slow", slow, pool);
```

## 동작

- `Pool`의 복사본은 같은 작업 스레드를 공유합니다. 값으로 전달합니다.
- 마지막 복사본이 사라지면 대기 중인 작업을 모두 끝낸 뒤 스레드를 합칩니다. 마지막 복사본이 작업 안에서 사라지면 그 스레드는 분리(detach)합니다.
- 작업은 등록한 순서대로 시작합니다. 완료 순서는 보장하지 않습니다.
- `submit`과 `run`은 작업의 예외를 호출한 쪽에 다시 던집니다. `post`한 작업의 예외는 표준 오류에 출력하고 버립니다.
- `run`은 코루틴을 원래 이벤트 루프의 스레드에서 이어 실행합니다.

## 제한 사항

- 대기열의 크기를 제한하지 않습니다.
- 작업 취소와 타임아웃을 지원하지 않습니다.
- 작업 안에서 같은 풀의 다른 작업을 기다리면 교착 상태가 될 수 있습니다.
- `run`에 넘기는 작업은 필요한 데이터를 값으로 가져야 합니다. 이벤트 루프가 먼저 없어지면 코루틴의 지역 변수는 사라지고 작업은 계속 실행될 수 있습니다.
- 분리된 스레드는 프로그램 종료 전에 끝난다는 보장이 없습니다.
