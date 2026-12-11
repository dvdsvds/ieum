# 빠른 시작
라이브러리 하나를 링크해서 첫 프로그램을 빌드해 봅니다. 아래 예제는 탭에서 라이브러리를 골라 볼 수 있습니다.

## 1. CMakeLists.txt 작성
링크하는 타깃 이름만 다릅니다.
```cmake itda
cmake_minimum_required(VERSION 3.22)
project(app LANGUAGES CXX)

include(FetchContent)
FetchContent_Declare(ieum GIT_REPOSITORY https://github.com/dvdsvds/ieum.git GIT_TAG v0.1.2)
FetchContent_MakeAvailable(ieum)

add_executable(app main.cpp)
target_link_libraries(app PRIVATE ieum::itda)
```
```cmake dure
cmake_minimum_required(VERSION 3.22)
project(app LANGUAGES CXX)

include(FetchContent)
FetchContent_Declare(ieum GIT_REPOSITORY https://github.com/dvdsvds/ieum.git GIT_TAG v0.1.2)
FetchContent_MakeAvailable(ieum)

add_executable(app main.cpp)
target_link_libraries(app PRIVATE ieum::dure)
```

## 2. main.cpp 작성
```cpp itda
{{include hello}}
```
```cpp dure
{{include pool}}
```

## 3. 빌드하고 실행
```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
./build/app
```
itda 예제는 8080 포트에서 HTTP 서버를 띄웁니다. `curl localhost:8080/`을 보내면 `hello`가 돌아옵니다. dure 예제는 스레드 풀에서 계산한 `42`를 출력합니다.

## 다음 단계
쓰려는 라이브러리의 문서로 넘어가세요. 라이브러리마다 개요, 가이드, API 레퍼런스가 따로 있습니다. 전체 목록은 [라이브러리 목록](@libs/index)에 있습니다.
