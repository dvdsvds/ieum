# 설치
IEUM은 CMake 패키지로 제공됩니다. vcpkg나 Conan 패키지는 아직 없으므로 아래 세 방법 중 하나로 추가하세요. 어느 방법이든 링크하는 타깃만 바꾸면 원하는 라이브러리를 쓸 수 있습니다.

## FetchContent
CMake가 구성 단계에서 저장소를 내려받아 프로젝트와 함께 빌드합니다. 가장 간단한 방법입니다.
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
저장소를 프로젝트 안에 복사하거나 git 서브모듈로 넣은 다음 하위 디렉터리로 추가합니다.
```cmake
add_subdirectory(vendor/ieum)
target_link_libraries(app PRIVATE ieum::itda)
```

## find_package
IEUM을 먼저 빌드해서 설치합니다.
```sh
cmake -S ieum -B ieum/build -DCMAKE_BUILD_TYPE=Release
cmake --build ieum/build
cmake --install ieum/build --prefix ~/.local
```
프로젝트를 `-DCMAKE_PREFIX_PATH=~/.local`로 구성하고, 쓸 라이브러리를 `COMPONENTS`에 적습니다.
```cmake
find_package(ieum REQUIRED COMPONENTS itda dure)
target_link_libraries(app PRIVATE ieum::itda ieum::dure)
```

## 일부 라이브러리만 빌드하기
쓰지 않는 라이브러리는 `IEUM_BUILD_<이름>` 옵션으로 빌드에서 뺄 수 있습니다. 옵션 이름은 라이브러리 이름을 대문자로 쓴 것입니다.
```cmake
set(IEUM_BUILD_DURE OFF)
FetchContent_MakeAvailable(ieum)
```
옵션 전체는 [패키지 구성](@docs/structure#cmake-옵션)에 있습니다.
