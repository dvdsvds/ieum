# dure

## 개요

dure는 C++20 표준을 기반으로 개발한 동시성 라이브러리이며, [IEUM](../../README.ko.md)에 속합니다. 고정 크기 스레드 풀을 지원합니다. 스레드 풀은 미리 만든 스레드들이 대기열의 작업을 가져와 실행하는 구조입니다. 이름은 마을의 공동 노동 조직인 "두레"에서 왔습니다.

현재 개발 초기 단계이며 API가 변경될 수 있습니다.

## 사용 예

```cpp
#include <ieum/dure.hpp>
#include <cstdio>

namespace dure = ieum::dure;

int main() {
    dure::Pool pool(4);
    auto result = pool.submit([] { return 6 * 7; });
    pool.post([] { std::puts("no result needed"); });
    std::printf("%d\n", result.get());
}
```

## CMake

```cmake
find_package(ieum REQUIRED COMPONENTS dure)
target_link_libraries(app PRIVATE ieum::dure)
```

헤더는 `<ieum/dure.hpp>`입니다.

## API

| 이름 | 설명 |
|---|---|
| `Pool(threads)` | 스레드 풀을 생성합니다. 0이거나 생략하면 하드웨어 스레드 수를 사용합니다. |
| `submit(작업)` | 작업을 등록하고 결과를 받을 `std::future`를 반환합니다. |
| `post(작업)` | 결과가 필요 없는 작업을 등록합니다. |
| `size()` | 작업 스레드 수를 반환합니다. |

itda 코루틴에서 작업 결과를 기다리는 기능은 itda의 [`itda::offload`](../itda/docs/usage/04-http-server.md#블로킹-작업-넘기기-itdaoffload)가 지원합니다.

## 동작

- `Pool`의 복사본은 같은 작업 스레드를 공유합니다. 값으로 전달합니다.
- 작업은 등록한 순서대로 시작합니다. 완료 순서는 보장하지 않습니다.
- 마지막 복사본이 소멸하면 대기 중인 작업을 모두 실행한 뒤 스레드를 종료합니다.
- 마지막 복사본이 작업 안에서 소멸하면 해당 스레드를 분리(detach)합니다.
- `submit`으로 등록한 작업의 예외는 `std::future::get()`에서 다시 던집니다.
- `post`로 등록한 작업의 예외는 표준 오류에 출력하고 버립니다.

## 제한 사항

- 대기열의 크기를 제한하지 않습니다.
- 작업 취소와 타임아웃을 지원하지 않습니다.
- 작업 안에서 같은 풀의 다른 작업을 기다리면 교착 상태가 발생할 수 있습니다.
- 분리한 스레드가 프로그램 종료 전에 끝나는 것을 보장하지 않습니다.

## 라이선스

[MIT](../../LICENSE)
