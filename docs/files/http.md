# http.hpp / http.cpp

HTTP/1.0, 1.1 서버입니다.

- `serve(loop, listener, handler)`: 연결을 받아 요청마다 `handler`를 호출합니다.
- `parse_head`: 요청 줄과 헤더를 해석하며, 실패하면 응답할 상태 코드를 `error`에 담습니다.
- keep-alive, pipelining, `HEAD`, `Expect: 100-continue`를 지원합니다.

## 타임아웃

`serve`의 `Timeouts` 인자로 바꿀 수 있습니다. 시간이 지나면 응답 없이 연결을 닫습니다.

| 항목 | 기본값 |
|---|---|
| `idle` (요청 첫 바이트 대기) | 60초 |
| `header` (헤더 전체) | 10초 |
| `body` (본문 전체) | 30초 |
| `write` (응답 전체) | 30초 |

## 제한과 방어

| 입력 | 응답 |
|---|---|
| 헤더 8KiB 초과 | 431 |
| 본문 1MiB 초과 | 413 |
| `Transfer-Encoding` | 501 (미지원) |
| 중복이거나 숫자가 아닌 `Content-Length` | 400 |
| 헤더 이름 뒤 공백, 줄 접기, LF 단독 | 400 |
| HTTP/1.1에서 `Host`가 없거나 중복 | 400 |
| 핸들러 예외, CR/LF가 든 응답 헤더 | 500 |
