# http_server.cpp

가장 작은 HTTP 서버입니다. `http://127.0.0.1:8080/`은 `hello from itda`를, 다른 경로는 404를 돌려줍니다.

```sh
./build/http_server &
curl -i http://127.0.0.1:8080/        # 200
curl -i http://127.0.0.1:8080/x       # 404
```

## 코드 흐름

| 부분 | 설명 |
|---|---|
| `handle` | 요청을 받아 `Response`를 `co_return`하는 핸들러. 경로가 `/`가 아니면 404 |
| `serve` | `http::serve(loop, listener, handle)`를 `spawn`. 타임아웃과 제한은 기본값 |
| `run` | 루프를 돌림 |

`main`은 Ctrl-C를 처리하지 않으므로 시그널로 프로세스가 바로 종료됩니다. 깔끔한 종료와 제한 설정은 [http_router.md](http_router.md)에 있습니다. 이 예제는 [30초 시작](../usage/README.md)에도 쓰였고, 새 프로젝트에서 `add_subdirectory`와 `g++` 직접 컴파일 두 방법으로 빌드해 동작을 확인했습니다.
