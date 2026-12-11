# 설치
아직 vcpkg나 Conan 패키지는 없습니다. 아래 방법 중 하나를 사용합니다.

## FetchContent
CMake가 저장소를 내려받아 프로젝트와 함께 빌드합니다.
```cmake
cmake_minimum_required(VERSION 3.22)
project(app LANGUAGES CXX)

include(FetchContent)
FetchContent_Declare(ieum GIT_REPOSITORY https://github.com/dvdsvds/ieum.git GIT_TAG v0.1.2)
FetchContent_MakeAvailable(ieum)

add_executable(app main.cpp)
target_link_libraries(app PRIVATE ieum::itda)
```

## add_subdirectory
저장소를 프로젝트 안에 복사하거나 git 서브모듈로 추가합니다.
```cmake
add_subdirectory(vendor/ieum)
target_link_libraries(app PRIVATE ieum::itda)
```

## find_package
먼저 라이브러리를 설치합니다.
```sh
cmake -S ieum -B ieum/build -DCMAKE_BUILD_TYPE=Release
cmake --build ieum/build
cmake --install ieum/build --prefix ~/.local
```
그다음 `-DCMAKE_PREFIX_PATH=~/.local`로 구성한 프로젝트에서 찾습니다.
```cmake
find_package(ieum REQUIRED COMPONENTS itda)
target_link_libraries(app PRIVATE ieum::itda)
```

## TLS 모듈
`FetchContent_MakeAvailable`이나 `add_subdirectory` 전에 옵션을 켜고 `ieum::itda_tls`를 링크합니다.
```cmake
set(ITDA_TLS ON)
FetchContent_MakeAvailable(ieum)
target_link_libraries(app PRIVATE ieum::itda_tls)
```

## 타깃
| 타깃 | 내용 |
|---|---|
| `ieum::itda` | TCP, HTTP, WebSocket, JSON |
| `ieum::itda_tls` | TLS 모듈, `ITDA_TLS=ON`일 때 빌드 |
| `ieum::dure` | 스레드 풀 |
| `ieum::all` | 빌드된 모든 라이브러리 |

## 옵션
| 옵션 | 기본값 | 효과 |
|---|---|---|
| `ITDA_TLS` | `OFF` | TLS 모듈 빌드 |
| `IEUM_BUILD_ITDA`, `IEUM_BUILD_DURE` | `ON` | 해당 라이브러리 빌드 |
| `IEUM_BUILD_TESTS`, `IEUM_BUILD_EXAMPLES` | 최상위일 때 `ON` | 테스트와 예제 빌드 |
| `IEUM_INSTALL` | 최상위일 때 `ON` | 설치 규칙 생성 |
| `IEUM_SANITIZE` | `OFF` | AddressSanitizer와 UBSan |
