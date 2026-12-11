# IEUM

**외부 의존성이 없는 C++20 코루틴 HTTP 서버·네트워크 라이브러리** (TLS만 OpenSSL 사용)

[![ci](https://github.com/dvdsvds/ieum/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/dvdsvds/ieum/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

[English](README.md) | 한국어

IEUM은 C++20 표준을 기반으로 개발한 라이브러리 모음입니다. 네트워크 라이브러리 itda와 스레드 풀 라이브러리 dure로 구성됩니다. 공개 API를 간결하게 유지하는 것을 목적으로 합니다.

다음 코드는 HTTP 서버의 전체 소스입니다.

```cpp
#include <ieum/itda/http.hpp>

namespace itda = ieum::itda;
using itda::Json;
using itda::http::Request, itda::http::Response;

Response hello() { return Response::text("hello\n"); }

Response user(Request request) { return Response::json(Json{{"id", request.param_int("id")}}); }

int main() {
    itda::http::Router router;
    router.get("/", hello).get("/users/:id", user);
    itda::http::run(8080, router);
}
```

```console
$ curl localhost:8080/
hello
$ curl localhost:8080/users/7
{"id":7}
$ curl -i localhost:8080/users/abc
HTTP/1.1 400 Bad Request
...
```

- 핸들러(요청을 처리하는 함수)는 값을 받고 값을 반환합니다.
- 서버는 해석할 수 없는 입력에 400으로 응답합니다. 핸들러에 `try`/`catch`를 작성하지 않아도 됩니다.
- 외부 라이브러리에 의존하지 않습니다. TLS를 사용하는 경우에만 OpenSSL 3이 필요합니다.

현재 개발 초기 단계이며 API가 변경될 수 있습니다. 지원 플랫폼은 Linux입니다.

## 벤치마크

HTTP/1.1, 서버 스레드 1개, 연결 64개 조건이며 2026-12-10에 측정했습니다.

| 서버 | 처리량 (req/s) | p99 (ms) |
|---|---|---|
| itda | 106,780 | 0.75 |
| Rust hyper | 104,639 | 0.74 |
| Drogon | 88,588 | 1.39 |
| Boost.Beast | 69,916 | 1.21 |
| Go net/http | 45,712 | 2.91 |

vCPU 6개 가상 머신의 loopback에서 서버끼리 비교한 값이며 실제 네트워크 성능을 의미하지 않습니다. itda는 라우터를 거치지 않는 핸들러로 측정했습니다. [방법과 전체 결과](libs/itda/docs/benchmarks/README.md)를 확인하세요.

## 시작하기

위 코드를 `main.cpp`로 저장하고, 같은 폴더에 `CMakeLists.txt`를 만듭니다.

```cmake
cmake_minimum_required(VERSION 3.22)
project(app LANGUAGES CXX)

include(FetchContent)
FetchContent_Declare(ieum GIT_REPOSITORY https://github.com/dvdsvds/ieum.git GIT_TAG v0.1.2)
FetchContent_MakeAvailable(ieum)

add_executable(app main.cpp)
target_link_libraries(app PRIVATE ieum::itda)
```

```sh
cmake -S . -B build && cmake --build build && ./build/app
```

## 라이브러리

라이브러리는 각각 독립적으로 빌드하고 테스트합니다. 필요한 라이브러리만 선택해 사용할 수 있습니다.

| 라이브러리 | 설명 | CMake 대상 | 헤더 |
|---|---|---|---|
| [itda](libs/itda/README.md) | C++20 코루틴 기반 네트워크 라이브러리. TCP, HTTP/1.1·HTTP/2 서버, HTTP 클라이언트, WebSocket 서버, TLS, JSON을 제공합니다. | `ieum::itda`, `ieum::itda_tls` | `<ieum/itda.hpp>` |
| [dure](libs/dure/README.md) | C++20 동시성 라이브러리. 스레드 풀을 제공합니다. | `ieum::dure` | `<ieum/dure.hpp>` |

메모리 라이브러리는 향후 `libs/` 아래에 추가할 예정입니다.

## 요구 사항

- C++20을 지원하는 컴파일러 (GCC 13.3, clang 18.1.3에서 확인)
- CMake 3.22 이상 (3.28에서 확인)
- Ninja (선택)
- OpenSSL 3 (itda의 TLS 모듈을 사용할 때만 필요)

## 저장소 빌드와 테스트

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

- [dure](libs/dure/README.md)
- [itda 사용법](libs/itda/docs/usage/README.md)
- [itda API 레퍼런스](libs/itda/docs/usage/06-api-reference.md)
- [itda 벤치마크](libs/itda/docs/benchmarks/README.md)
- [기여 방법](CONTRIBUTING.md)

## 라이선스

[MIT](LICENSE)
