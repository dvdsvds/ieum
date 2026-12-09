# http_router.cpp

`http::Router`로 경로를 나누고, 경로 매개변수, 본문 처리, 대기, 타임아웃과 연결 수 설정을 한 번에 보여 주는 HTTP 서버입니다. `http://127.0.0.1:8081/`에서 대기하고 Ctrl-C로 종료합니다.

```sh
./build/http_router &
curl http://127.0.0.1:8081/
curl http://127.0.0.1:8081/hello/amy
curl -d hi http://127.0.0.1:8081/echo
curl http://127.0.0.1:8081/slow
```

## 경로

| 경로 | 동작 |
|---|---|
| `GET /` | `itda router example` |
| `POST /echo` | 받은 본문과 `Content-Type`을 그대로 돌려줌. chunked 요청도 같게 동작. 다른 메서드는 `405`와 `Allow: POST` |
| `GET /hello/:name` | `hello, <name>`. `request.param("name")` |
| `GET /slow` | `co_await loop.sleep_for(200ms)` 뒤에 응답. 기다리는 동안 다른 요청은 계속 처리됨 |
| `GET /headers` | 받은 헤더를 줄마다 `이름: 값`으로 돌려줌 |
| 그 밖 | 404 |

## 코드 흐름

| 부분 | 설명 |
|---|---|
| `Router` 체인 | `get`, `post`로 경로와 핸들러를 등록. 405와 404는 Router가 만듦 |
| `/slow` 핸들러 | `EventLoop &`를 받는 코루틴 람다(캡처 없음). 루프가 필요한 핸들러는 이 모양 |
| `http::run({...}, router)` | `Options`로 포트, 타임아웃(`idle` 30초, `header` 5초), `max_connections` 10,000을 지정. Ctrl-C에서 리턴 |

## 알아둘 점

- `request.header("content-type")`은 `std::optional<std::string_view>`입니다. `Header`에 넣으려면 `std::string(...)`으로 복사해야 합니다.
- 이 예제는 이전에는 `EventLoop`, `TcpListener`, `std::signal`, `if` 분기를 직접 썼습니다. 같은 동작을 낮은 수준 API로 쓰는 방법은 [사용법 4장](../usage/04-http-server.md)의 `serve`를 보세요.

## 확인한 동작

모든 경로를 `curl`로 확인했습니다(405의 `Allow`, 경로 매개변수, JSON과 chunked 본문 되돌리기, `HEAD`, 404 포함). 실행 중 SIGINT를 보내면 종료 코드 0으로 끝났습니다.
