# 빌드와 개발 환경 파일

## CMakeLists.txt

| 항목 | 내용 |
|---|---|
| `project(itda VERSION 0.1.0 LANGUAGES CXX)` | 최소 CMake 3.22 |
| 옵션 `ITDA_TLS` | 켜면 OpenSSL 3을 찾아 `itda::tls`(`src/tls.cpp`)와 `itda_tls_tests`, `https_server`를 만듦. 기본값 OFF |
| 옵션 `ITDA_SANITIZE` | 켜면 `-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer`를 모든 대상에 적용. 오류가 나면 계속 진행하지 않고 즉시 종료 |
| 라이브러리 `itda` (별칭 `itda::itda`) | `src/event_loop.cpp`, `src/tcp.cpp`, `src/http.cpp`, `src/http_client.cpp`, `src/json.cpp`로 만든 정적 라이브러리 |
| `target_include_directories(itda PUBLIC $<BUILD_INTERFACE:...include> $<INSTALL_INTERFACE:include>)` | 링크하는 쪽에서 `#include "itda/..."`가 보임 (소스 트리에서도, 설치한 뒤에도) |
| `target_compile_features(itda PUBLIC cxx_std_20)` | 링크하는 쪽도 C++20으로 컴파일 |
| `-Wall -Wextra -Wpedantic` | 라이브러리 자체(`PRIVATE`)만. 경고가 없는 상태를 유지 |
| `PROJECT_IS_TOP_LEVEL` 안 | 예제 7개(`echo_server`, `http_server`, `http_json`, `http_client`, `http_run_async`, `http_router`, `tcp_line_server`)와 테스트 2개. 다른 프로젝트가 `add_subdirectory`로 가져올 때는 만들지 않음 |
| 테스트 | `itda_tests`, `itda_http_tests`, `itda_json_tests`. 제한 시간 60초. 스레드를 쓰므로 `Threads::Threads` 링크 (라이브러리 자체는 필요 없음) |

## 설치와 `find_package`

옵션 `ITDA_INSTALL`(최상위 프로젝트일 때 기본 ON)이 켜져 있으면 아래를 만듭니다.

| 항목 | 내용 |
|---|---|
| `install(TARGETS itda [itda_tls] EXPORT itdaTargets ...)` | 정적 라이브러리와 `include` 경로. TLS를 켠 경우 `itda_tls`도 같은 내보내기 집합에 넣음 (`EXPORT_NAME tls`라 `itda::tls`) |
| `install(DIRECTORY include/itda ...)` | 헤더 전체 (`itda.hpp` 포함) |
| `install(EXPORT itdaTargets NAMESPACE itda:: ...)` | `lib/cmake/itda/itdaTargets.cmake` |
| `cmake/itdaConfig.cmake.in` → `itdaConfig.cmake` | TLS로 빌드한 경우 `find_dependency(OpenSSL 3.0)`을 포함 |
| `itdaConfigVersion.cmake` | `SameMinorVersion` 호환 |

설치와 `find_package(itda)`로 새 프로젝트를 빌드해 보았습니다 ([usage/01](../usage/01-install.md)).

## .clang-format

LLVM 기반에 들여쓰기 4, 열 제한 120, 그리고 **한 줄에 쓸 수 있는 함수, `if`, 반복문, 블록은 한 줄로 유지**하는 설정(`AllowShort...OnASingleLine`)입니다. 코드 스타일 규칙(주석은 한 줄, 한 줄로 쓸 수 있는 코드를 늘려 쓰지 않기)을 서식 도구가 지키도록 한 것입니다.

## .github/workflows/ci.yml

`push`와 `pull_request`마다 `ubuntu-24.04`에서 컴파일러(`g++`, `clang++`) × sanitizer(`OFF`, `ON`)의 4가지 조합을 빌드하고 `ctest`를 실행합니다 (`fail-fast: false`라 한 조합이 실패해도 나머지를 계속 돌림).

**아직 확인하지 못한 것:** 이 워크플로는 GitHub에서 한 번도 실행하지 않았고, 로컬에는 clang이 없어 clang 빌드도 시험하지 않았습니다. GCC 13.3 (Ubuntu 24.04)에서만 확인했습니다.

## .gitignore

`build*/`만 무시합니다 (벤치마크 빌드 폴더 `build-bench` 포함).

## LICENSE, CONTRIBUTING.md

MIT 라이선스(저작권자는 프로젝트 이름 `ieum-net`). `CONTRIBUTING.md`는 기여 절차와 첫 기여로 좋은 작업(IPv6, 비동기 `connect`)을 안내합니다.
