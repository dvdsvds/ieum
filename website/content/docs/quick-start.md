# Quick Start
## Write the server
Save this as `main.cpp`.
```cpp
{{include hello}}
```

## Build and run
Use the `CMakeLists.txt` from [Installation](@docs/installation).
```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
./build/app
```

## Send requests
```sh
curl localhost:8080/
curl localhost:8080/users/7
curl -i localhost:8080/users/abc
```
The first prints `hello`, the second `{"id":7}`. The third gets `400 Bad Request`, because `param_int` throws `http::BadRequest` for input that is not a whole number.

## Accept other machines
The server listens on `127.0.0.1` by default. To accept connections from other machines, set the host.
```cpp
itda::http::run({.host = "0.0.0.0", .port = 8080}, router);
```
