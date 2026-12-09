# IEUM

Boost처럼 여러 C++ 라이브러리를 하나의 컬렉션으로 모은 프로젝트입니다. 라이브러리마다 독립적으로 빌드하고 테스트하며, 필요한 것만 골라 쓸 수 있습니다. 초기 개발 단계이며 API는 바뀔 수 있습니다 (Linux).

| 라이브러리 | 하는 일 | CMake 대상 | 헤더 |
|---|---|---|---|
| [itda](libs/itda/README.md) | C++20 코루틴 네트워크: TCP, HTTP 서버와 클라이언트, TLS, JSON | `ieum::itda` (TLS는 `ieum::itda_tls`) | `<ieum/itda.hpp>` |

메모리, 동시성 같은 라이브러리가 앞으로 `libs/` 아래에 추가됩니다.

## 써 보기

```cpp
#include <ieum/itda.hpp>

namespace itda = ieum::itda;   // 별칭은 필요할 때 직접 만듭니다

int main() {
    itda::http::run(8080, [](const itda::http::Request &) { return itda::http::Response::text("hello\n"); });
}
```

```cmake
find_package(ieum REQUIRED COMPONENTS itda)       # 또는 add_subdirectory(ieum) / FetchContent
target_link_libraries(app PRIVATE ieum::itda)     # 설치된 전부는 ieum::all
```

가져다 쓰는 세 가지 방법은 [itda 설치 문서](libs/itda/docs/usage/01-install.md)에 있고, 모두 새 프로젝트로 확인했습니다. `<ieum/ieum.hpp>` 하나로 설치된 라이브러리의 통합 헤더를 모두 가져올 수도 있습니다.

## 빌드

GCC 13.3, clang 18.1.3, CMake 3.28, Ubuntu 24.04에서 확인했습니다.

```sh
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build
ctest --test-dir build --output-on-failure
```

| 옵션 | 뜻 |
|---|---|
| `-DIEUM_BUILD_<이름>=OFF` | 그 라이브러리를 빌드하지 않음 (예: `IEUM_BUILD_ITDA`) |
| `-DIEUM_BUILD_TESTS=OFF`, `-DIEUM_BUILD_EXAMPLES=OFF` | 테스트, 예제를 빌드하지 않음 |
| `-DIEUM_INSTALL=OFF` | 설치 규칙을 만들지 않음 |
| `-DIEUM_SANITIZE=ON` | AddressSanitizer와 UBSan |
| `-DITDA_TLS=ON` | itda의 TLS 모듈 (OpenSSL 3 필요) |

실행 파일은 `build/` 바로 아래에 놓입니다. CI 워크플로(GitHub Actions)는 같은 4가지 조합(g++, clang++ × sanitizer 끔, 켬)을 돌리도록 되어 있지만 아직 GitHub에서 실행해 보지 않았습니다.

## 구조

```
CMakeLists.txt            libs/ 아래 라이브러리를 찾아 빌드하고, ieum::all과 설치 규칙을 만듦
cmake/ieumConfig.cmake.in find_package(ieum COMPONENTS ...)용 설정 파일 틀
include/ieum/ieum.hpp     설치된 라이브러리의 통합 헤더를 모두 포함
libs/<이름>/              라이브러리 하나: include/ieum/, src/, tests/, examples/, docs/, CMakeLists.txt
libs/_template/           새 라이브러리를 시작하는 틀
tools/new-lib.py          틀을 복사해 새 라이브러리를 만드는 스크립트
```

각 라이브러리는 자기 `CMakeLists.txt`에서 대상을 만들고 `ieum_register()`로 등록합니다. 다른 라이브러리를 쓰려면 `ieum::<이름>`을 링크해 의존을 드러냅니다. 새 라이브러리 만들기: [libs/_template/README.md](libs/_template/README.md)

## 문서

라이브러리별 문서는 각 `libs/<이름>/docs`에 있습니다. [itda 사용법](libs/itda/docs/usage/README.md) · [itda 학습 문서](libs/itda/docs/learn/README.md) · [itda 파일별 설명](libs/itda/docs/files/README.md) · [itda 벤치마크](libs/itda/docs/benchmarks/README.md) · [기여 방법](CONTRIBUTING.md) · [라이선스: MIT](LICENSE)
