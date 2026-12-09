# http.hpp / http.cpp

HTTP/1.0, 1.1 서버입니다.

- `serve(loop, listener, handler)`: 연결을 받아 요청마다 `handler`를 호출합니다.
- `parse_head`: 요청 줄과 헤더를 해석하며, 실패하면 응답할 상태 코드를 `error`에 담습니다.
- keep-alive, pipelining, `HEAD`, `Expect: 100-continue`, chunked 요청 본문을 지원합니다.
- `ChunkedDecoder`는 입출력과 분리된 해석기입니다. 지금까지 읽은 바이트를 `feed`로 넘기면 해석한 만큼 소비하고, 본문 뒤의 바이트는 다음 요청을 위해 남깁니다. chunk 확장은 검사 후 무시하고 트레일러는 검사 후 버립니다.

## 타임아웃

`serve`의 `Timeouts` 인자로 바꿀 수 있습니다. 시간이 지나면 응답 없이 연결을 닫습니다.

| 항목 | 기본값 |
|---|---|
| `idle` (요청 첫 바이트 대기) | 60초 |
| `header` (헤더 전체) | 10초 |
| `body` (본문 전체) | 30초 |
| `write` (응답 전체) | 30초 |

## 연결 수 제한과 복구

`serve`의 `Limits` 인자로 바꿀 수 있습니다.

| 항목 | 기본값 | 동작 |
|---|---|---|
| `max_connections` | 0 (`RLIMIT_NOFILE` - 32) | 넘으면 `503`과 `Retry-After: 1`을 보내고 연결을 닫음 |
| `accept_backoff` | 50ms | fd나 메모리가 모자라 `accept`가 실패하면 이만큼 쉬고 다시 시도 |

fd가 고갈돼도 서버는 죽지 않고, 연결이 닫혀 자리가 나면 대기 중이던 연결부터 이어서 받습니다. 기다릴 때는 fd가 필요 없는 `sleep_for`를 씁니다.

## 제한과 방어

| 입력 | 응답 |
|---|---|
| 헤더 8KiB 초과 | 431 |
| 본문 1MiB 초과 | 413 |
| `Transfer-Encoding`이 `chunked`가 아님 (`gzip` 등) | 501 |
| `Transfer-Encoding`과 `Content-Length`를 함께 보냄, 중복, HTTP/1.0 | 400 |
| chunk 크기가 16진수가 아님, 줄 단독 CR/LF, chunk 뒤에 CRLF가 없음 | 400 |
| chunk 합계가 본문 상한(1MiB) 초과, 크기 숫자 넘침 | 413 |
| 트레일러가 8KiB 초과 | 431 |
| 중복이거나 숫자가 아닌 `Content-Length` | 400 |
| 헤더 이름 뒤 공백, 줄 접기, LF 단독 | 400 |
| HTTP/1.1에서 `Host`가 없거나 중복 | 400 |
| 핸들러 예외, CR/LF가 든 응답 헤더 | 500 |
