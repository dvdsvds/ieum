# http_router.cpp

라우팅, 본문 처리, 대기, 타임아웃과 연결 수 설정, Ctrl-C 종료를 한 번에 보여 주는 HTTP 서버입니다. `http://127.0.0.1:8081/`에서 대기합니다.

```sh
./build/http_router &
curl http://127.0.0.1:8081/
curl -d hi http://127.0.0.1:8081/echo
curl http://127.0.0.1:8081/slow
```

## 경로

| 경로 | 동작 |
|---|---|
| `/` | `itda router example` |
| `/echo` | `POST`만 허용 (다르면 `405`와 `Allow: POST`). 받은 본문과 `Content-Type`을 그대로 돌려줌. chunked 요청도 같게 동작 |
| `/slow` | `co_await loop.sleep_for(200ms)` 뒤에 응답. 기다리는 동안 다른 요청은 계속 처리됨 |
| `/headers` | 받은 헤더를 줄마다 `이름: 값`으로 돌려줌 |
| 그 밖 | 404 |

쿼리 문자열(`?x=1`)은 `target.find('?')`로 잘라서 경로만 비교합니다. 디코딩은 하지 않습니다.

## 코드 흐름

| 부분 | 설명 |
|---|---|
| `route(loop, request)` | 일반 코루틴 함수. `EventLoop`를 받아 `sleep_for`를 쓸 수 있음 |
| 람다 `[&loop](const Request &r) { return route(loop, r); }` | `Handler`에 맞추는 얇은 어댑터. 코루틴이 아니라서 캡처 수명 문제가 없음 |
| `g_loop` + `std::signal` | SIGINT, SIGTERM에서 `stop()` 호출. `stop()`은 시그널 핸들러에서 안전 |
| `Timeouts`, `Limits` | `idle` 30초, `header` 5초, `max_connections` 10,000으로 지정 |
| 마지막 줄 | `run()`이 반환하면 `stopped`를 출력 |

## 알아둘 점

- `request.header("content-type")`은 `std::optional<std::string_view>`입니다. `Header`에 넣으려면 `std::string(...)`으로 복사해야 합니다.
- 전역 포인터(`g_loop`)는 시그널 핸들러가 지역 변수에 접근할 수 없어서 씁니다.

## 확인한 동작

모든 경로를 `curl`로 확인했고, 실행 중 SIGINT를 보내면 `stopped`를 출력하고 종료 코드 0으로 끝났습니다.
