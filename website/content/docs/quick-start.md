# 빠른 시작
## 서버 코드
아래 코드를 `main.cpp`로 저장합니다.
```cpp
{{include hello}}
```

## 빌드하고 실행하기
[설치](@docs/installation) 문서의 `CMakeLists.txt`를 그대로 쓰면 됩니다.
```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
./build/app
```

## 요청 보내 보기
```sh
curl localhost:8080/
curl localhost:8080/users/7
curl -i localhost:8080/users/abc
```
첫 번째 요청은 `hello`, 두 번째는 `{"id":7}`을 돌려줍니다. 세 번째는 `400 Bad Request`가 됩니다. `param_int`는 값이 정수가 아니면 `http::BadRequest`를 던지기 때문입니다.

## 외부에서 접속하기
서버는 기본적으로 `127.0.0.1`에만 바인딩됩니다. 다른 컴퓨터에서 접속하려면 host를 지정하세요.
```cpp
itda::http::run({.host = "0.0.0.0", .port = 8080}, router);
```
