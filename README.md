# IEUM

**C++20 coroutine HTTP server and networking library with no third-party dependencies** (OpenSSL only for TLS).

[![ci](https://github.com/dvdsvds/ieum/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/dvdsvds/ieum/actions/workflows/ci.yml)
[![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

English | [한국어](README.ko.md)

This is a complete HTTP server:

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

- A handler is a function that takes values and returns a value.
- Input that cannot be parsed is answered with 400. Handlers need no `try`/`catch`.
- HTTP/1.1 and HTTP/2 server, HTTP/1.1 client, router, WebSocket server, streaming, file serving, TLS, JSON, thread pool.

The project is at an early stage and the API may change. Only Linux is supported.

## Benchmark

HTTP/1.1, one server thread, 64 connections, measured on 2026-12-10.

| Server | Requests/s | p99 (ms) |
|---|---|---|
| itda | 106,780 | 0.75 |
| Rust hyper | 104,639 | 0.74 |
| Drogon | 88,588 | 1.39 |
| Boost.Beast | 69,916 | 1.21 |
| Go net/http | 45,712 | 2.91 |

These numbers compare servers on a 6-vCPU virtual machine over loopback. They are not real network performance. itda is measured with a direct handler, without the router. See the [method and full results](libs/itda/docs/benchmarks/README.md) (Korean).

## Getting started

Save the code above as `main.cpp` and add this `CMakeLists.txt` next to it.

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

## Libraries

Each library is built and tested on its own, so you can use only the ones you need.

| Library | Description | CMake target | Header |
|---|---|---|---|
| [itda](libs/itda/README.md) | Coroutine networking: TCP, HTTP server and client, WebSocket server, TLS, JSON | `ieum::itda`, `ieum::itda_tls` | `<ieum/itda.hpp>` |
| [dure](libs/dure/README.md) | Thread pool | `ieum::dure` | `<ieum/dure.hpp>` |

## Requirements

- A C++20 compiler (checked with GCC 13.3 and clang 18.1.3)
- CMake 3.22 or later
- OpenSSL 3, only for the TLS module

## Building the repository

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
ctest --test-dir build --output-on-failure
```

Add `-DITDA_TLS=ON` to build the TLS module. All options are listed in the [installation guide](libs/itda/docs/usage/01-install.md) (Korean).

## Documentation

The detailed documentation is currently written in Korean.

- [itda guide](libs/itda/docs/usage/README.md)
- [itda API reference](libs/itda/docs/usage/06-api-reference.md)
- [dure](libs/dure/README.md)
- [Benchmarks](libs/itda/docs/benchmarks/README.md)
- [Contributing](CONTRIBUTING.md)

## License

[MIT](LICENSE)
