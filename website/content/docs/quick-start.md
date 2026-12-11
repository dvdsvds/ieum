# 빠른 시작
## 서버 작성
다음 코드를 `main.cpp`로 저장합니다.
```cpp
{{include hello}}
```

## 빌드와 실행
[설치](@docs/installation)의 `CMakeLists.txt`를 사용합니다.
```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
./build/app
```

## 요청 보내기
```sh
curl localhost:8080/
curl localhost:8080/users/7
curl -i localhost:8080/users/abc
```
첫 번째는 `hello`, 두 번째는 `{"id":7}`을 출력합니다. 세 번째는 `400 Bad Request`를 받습니다. `param_int`가 정수가 아닌 입력에 `http::BadRequest`를 던지기 때문입니다.

## 다른 컴퓨터에서 접속 받기
서버는 기본으로 `127.0.0.1`에서 대기합니다. 다른 컴퓨터의 연결을 받으려면 host를 지정합니다.
```cpp
itda::http::run({.host = "0.0.0.0", .port = 8080}, router);
```
