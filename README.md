# IEUM

IEUM은 여러 C++ 라이브러리를 하나의 컬렉션으로 묶은 프로젝트입니다. 라이브러리는 각각 독립적으로 빌드하고 테스트합니다. 필요한 라이브러리만 선택해 사용할 수 있습니다.

현재 개발 초기 단계이며 API가 변경될 수 있습니다. 지원 플랫폼은 Linux입니다.

## 라이브러리

| 라이브러리 | 설명 | CMake 대상 | 헤더 |
|---|---|---|---|
| [itda](libs/itda/README.md) | C++20 코루틴 기반 네트워크 라이브러리. TCP, HTTP 서버와 클라이언트, TLS, JSON을 제공합니다. | `ieum::itda`, `ieum::itda_tls` | `<ieum/itda.hpp>` |
| [dure](libs/dure/README.md) | C++20 동시성 라이브러리. 스레드 풀과, itda 코루틴에서 작업을 기다리는 기능을 제공합니다. | `ieum::dure`, `ieum::dure_itda` | `<ieum/dure.hpp>` |

메모리 라이브러리는 향후 `libs/` 아래에 추가할 예정입니다.

## 요구 사항

- C++20을 지원하는 컴파일러 (GCC 13.3, clang 18.1.3에서 확인)
- CMake 3.22 이상 (3.28에서 확인)
- Ninja (선택)
- OpenSSL 3 (itda의 TLS 모듈을 사용할 때만 필요)

## 빌드

```sh
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build
ctest --test-dir build --output-on-failure
```

실행 파일은 `build/` 바로 아래에 생성됩니다.

| 옵션 | 설명 |
|---|---|
| `-DIEUM_BUILD_<이름>=OFF` | 해당 라이브러리를 빌드하지 않습니다. 예: `IEUM_BUILD_ITDA` |
| `-DIEUM_BUILD_TESTS=OFF` | 테스트를 빌드하지 않습니다. |
| `-DIEUM_BUILD_EXAMPLES=OFF` | 예제를 빌드하지 않습니다. |
| `-DIEUM_INSTALL=OFF` | 설치 규칙을 생성하지 않습니다. |
| `-DIEUM_SANITIZE=ON` | AddressSanitizer와 UBSan을 사용합니다. |
| `-DITDA_TLS=ON` | itda의 TLS 모듈을 빌드합니다. OpenSSL 3이 필요합니다. |

GitHub Actions 워크플로(`.github/workflows/ci.yml`)는 g++와 clang++을 각각 sanitizer 사용 여부에 따라 빌드합니다.

## 사용 방법

CMake에서는 `find_package`, `add_subdirectory`, `FetchContent` 중 하나로 가져옵니다.

```cmake
find_package(ieum REQUIRED COMPONENTS itda)
target_link_libraries(app PRIVATE ieum::itda)
```

설치된 모든 라이브러리는 `ieum::all` 대상으로 한 번에 링크합니다. 소스에서는 라이브러리별 헤더를 포함합니다. `<ieum/ieum.hpp>`는 설치된 모든 라이브러리의 통합 헤더를 포함합니다.

```cpp
#include <ieum/itda.hpp>

namespace itda = ieum::itda;

int main() {
    itda::http::run(8080, [](const itda::http::Request &) {
        return itda::http::Response::text("hello\n");
    });
}
```

`namespace itda = ieum::itda;` 별칭은 라이브러리가 제공하지 않습니다. 필요하면 사용하는 쪽에서 선언합니다. 세 가지 사용 방법은 [itda 설치 문서](libs/itda/docs/usage/01-install.md)에 있습니다.

## 디렉터리 구조

```
CMakeLists.txt             libs/ 아래 라이브러리를 빌드하고 ieum::all, 설치 규칙을 생성
cmake/ieumConfig.cmake.in  find_package(ieum COMPONENTS ...)용 설정 파일 틀
include/ieum/ieum.hpp      설치된 라이브러리의 통합 헤더
libs/<이름>/               라이브러리 하나: include/ieum/, src/, tests/, examples/, docs/, CMakeLists.txt
libs/_template/            새 라이브러리의 틀
tools/new-lib.py           틀을 복사해 새 라이브러리를 생성하는 스크립트
```

각 라이브러리는 자기 `CMakeLists.txt`에서 대상을 만들고 `ieum_register()`로 등록합니다. 다른 라이브러리에 의존하려면 `ieum::<이름>` 대상을 링크합니다. 새 라이브러리를 만드는 방법은 [libs/_template/README.md](libs/_template/README.md)에 있습니다.

## 문서

- [dure 설명](libs/dure/README.md)
- [itda 사용법](libs/itda/docs/usage/README.md)
- [itda 학습 문서](libs/itda/docs/learn/README.md)
- [itda 파일별 설명](libs/itda/docs/files/README.md)
- [itda 벤치마크](libs/itda/docs/benchmarks/README.md)
- [기여 방법](CONTRIBUTING.md)

## 라이선스

[MIT](LICENSE)
