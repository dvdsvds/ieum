# Installation
There are no vcpkg or Conan packages yet. Use one of the methods below.

## FetchContent
CMake downloads the repository and builds it with your project.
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
Copy the repository into your project or add it as a git submodule.
```cmake
add_subdirectory(vendor/ieum)
target_link_libraries(app PRIVATE ieum::itda)
```

## find_package
Install the libraries first.
```sh
cmake -S ieum -B ieum/build -DCMAKE_BUILD_TYPE=Release
cmake --build ieum/build
cmake --install ieum/build --prefix ~/.local
```
Then find them from your project, configured with `-DCMAKE_PREFIX_PATH=~/.local`.
```cmake
find_package(ieum REQUIRED COMPONENTS itda)
target_link_libraries(app PRIVATE ieum::itda)
```

## TLS module
Turn the option on before `FetchContent_MakeAvailable` or `add_subdirectory`, then link `ieum::itda_tls`.
```cmake
set(ITDA_TLS ON)
FetchContent_MakeAvailable(ieum)
target_link_libraries(app PRIVATE ieum::itda_tls)
```

## Targets
| Target | Contents |
|---|---|
| `ieum::itda` | TCP, HTTP, WebSocket, JSON |
| `ieum::itda_tls` | TLS module, built when `ITDA_TLS=ON` |
| `ieum::dure` | Thread pool |
| `ieum::all` | Every library that was built |

## Options
| Option | Default | Effect |
|---|---|---|
| `ITDA_TLS` | `OFF` | Build the TLS module |
| `IEUM_BUILD_ITDA`, `IEUM_BUILD_DURE` | `ON` | Build that library |
| `IEUM_BUILD_TESTS`, `IEUM_BUILD_EXAMPLES` | `ON` at top level | Build tests and examples |
| `IEUM_INSTALL` | `ON` at top level | Generate install rules |
| `IEUM_SANITIZE` | `OFF` | AddressSanitizer and UBSan |
