# http.hpp / http.cpp

HTTP/1.0, 1.1 서버입니다. 사용법은 [usage/04](../usage/04-http-server.md), 배경은 [learn/05](../learn/05-http.md), [learn/06](../learn/06-security.md)입니다.

## 공개 타입

| 이름 | 설명 |
|---|---|
| `max_head_size`, `max_body_size` | 8 KiB, 1 MiB |
| `Header`, `Request`, `Response` | 요청과 응답. `Request::header(name)`은 대소문자 무시, 첫 값 |
| `Head` | `parse_head` 결과. `error`(0이면 성공, 아니면 응답할 상태 코드), `request`, `content_length`, `chunked`, `keep_alive` |
| `Handler` | `std::function<Task<Response>(const Request &)>` |
| `Timeouts` | `idle` 60초, `header` 10초, `body` 30초, `write` 30초, `handshake` 10초 (TLS 전용) |
| `Limits` | `max_connections`(0 = 자동), `accept_backoff`(50ms) |
| `ChunkedDecoder` | chunked 본문 증분 해석기 |

## `parse_head(text)`

요청 줄과 헤더를 해석합니다. `text`는 마지막 빈 줄까지 포함해야 합니다(아니면 400).

1. **요청 줄**: 첫 공백과 마지막 공백으로 메서드, 대상, 버전을 나눕니다. 공백이 둘 미만이면 400. 메서드는 토큰 문자만, 대상은 `0x21~0x7e`만 허용(`/a b`는 400). 버전은 `HTTP/1.1`과 `HTTP/1.0`만 허용하고, `HTTP/`로 시작하는 그 밖의 버전은 505, 그 외는 400.
2. **헤더 줄**: 콜론이 없으면 400. 이름은 토큰이어야 하고(`Host : x`처럼 이름 뒤 공백은 토큰이 아니라서 400), 값은 탭과 `0x20` 이상(DEL 제외)만 허용합니다. 줄 접기(`\r\n `)는 앞 줄을 잇지 않고 콜론 없는 줄로 보여 400, LF 단독도 400입니다. 값 앞뒤의 공백과 탭은 잘라냅니다.
3. **`Transfer-Encoding`**: 두 번째 등장은 400. 값이 `chunked`(대소문자 무시)가 아니면 501 (`gzip, chunked`도 501). `chunked`이면 `Head::chunked = true`.
4. **`Content-Length`**: 두 번째 등장, 빈 값, 숫자 외 문자가 있으면 400. 숫자가 넘치거나 1 MiB를 넘으면 413.
5. **`Host`**: 개수를 셉니다. 둘 이상, 또는 HTTP/1.1인데 0개면 400.
6. **`Connection`**: 쉼표로 나눈 토큰에서 `close`, `keep-alive`를 찾습니다.
7. **모호한 경계**: chunked인데 `Content-Length`도 있거나(순서 무관), HTTP/1.0이면 400 (request smuggling 방지).
8. `keep_alive = !close && (HTTP/1.1이거나 keep-alive 토큰이 있음)`.

## `ChunkedDecoder::feed(buffer, body)`

호출자가 지금까지 읽은 바이트를 `buffer`에 넣고 부르면, 해석한 만큼 `buffer`에서 지우고 본문을 `body`에 붙입니다. 상태 기계입니다.

| 상태 | 하는 일 | 오류 |
|---|---|---|
| `size` | `크기[;확장]\r\n` 한 줄을 읽음. 크기 0이면 `trailer`로, 아니면 `data`로 | 줄이 없는데 1024바이트 초과, 줄 안의 단독 CR/LF, 16진수가 아님(`+5` 포함), 확장에 제어 문자 → 400. 크기 숫자 넘침, 누적 본문이 1 MiB 초과 → 413 |
| `data` | 남은 크기만큼 본문으로 옮김. 덜 왔으면 `need_more` | |
| `data_end` | 데이터 뒤에 정확히 `\r\n`이 있어야 함 | 아니면 400 |
| `trailer` | 트레일러 줄을 검사하고 **버림**. 빈 줄이면 `done` | 헤더 형식이 아니면 400, 누적 8 KiB 초과 → 431 |

- 반환값 `need_more`는 오류가 아니라 "더 읽어 와서 다시 부르라"는 뜻입니다. 1바이트씩 와도 같은 결과가 나옵니다.
- `done` 뒤 `buffer`에 남은 바이트는 같은 연결의 다음 요청입니다.
- 오류가 나면 `error()`가 응답할 상태 코드를 줍니다.

## 서버: `exchange` (연결 하나의 요청 반복)

`buffer`는 반복문 밖에 있어서 파이프라인으로 함께 온 다음 요청이 남아 있을 수 있습니다.

```
반복:
  buffer가 비었으면: 첫 바이트를 idle 마감까지 읽음 (상대가 닫으면 종료)
  header 마감 = 지금 + header
  "\r\n\r\n"이 올 때까지 buffer가 8 KiB를 넘지 않게 읽음
  헤더가 너무 크면 431, 아니면 parse_head. 오류면 응답 후 연결 닫음
  헤더를 buffer에서 지움
  HTTP/1.1이고 Expect: 100-continue이고 본문이 아직 안 왔으면 "100 Continue"를 보냄
  body 마감 = 지금 + body
  chunked면 ChunkedDecoder로, 아니면 Content-Length만큼 읽어 본문을 만듦 (오류면 응답 후 닫음)
  handler 호출: 예외면 500 + 연결 닫음
  응답이 규칙을 어기면(valid()가 거짓) 500 + 연결 닫음
  응답 전송 (write 마감). keep-alive가 아니면 종료
```

읽기는 4096바이트 조각(`fill`)으로 합니다. 모든 읽기와 쓰기에 마감이 있어 `std::system_error(timed_out)`가 나면 `session`이 조용히 연결을 닫습니다.

### 응답 직렬화와 검사

- `valid(response)`: 상태 200~599, 모든 헤더 이름이 토큰, 값이 제어 문자 없음, `Content-Length`/`Transfer-Encoding`/`Connection` 헤더가 없음. 헤더 값의 CR/LF로 응답을 쪼개는 공격을 막습니다.
- `serialize`: 상태 줄은 항상 `HTTP/1.1`. 사용자 헤더, `Content-Length`(204와 304 제외), `Connection`, 빈 줄, 본문(204, 304, `HEAD`는 제외) 순서입니다. 날짜와 서버 헤더는 만들지 않습니다.
- `reason(status)`: 200, 201, 204, 301, 302, 304, 400, 401, 403, 404, 405, 413, 431, 500, 501, 503, 505만 사유구가 있고 나머지는 `Unknown`.

## 서버: `serve` (연결 받기)

`Shared { handler, timeouts, active, max_connections }`를 `shared_ptr`로 만들어 모든 연결이 공유합니다.

```
반복:
  accept
    fd 고갈/메모리 부족(EMFILE, ENFILE, ENOBUFS, ENOMEM)이면 → sleep_for(accept_backoff) 후 계속
    그 밖의 오류는 그대로 던짐 (serve 작업이 끝나 더 이상 연결을 받지 않음. 이미 연결된 세션은 계속 동작)
  active >= max_connections 이면 → 503을 send_now로 보내고 스트림을 버림(닫힘), 계속
  ++active; session을 spawn
```

- `max_connections`가 0이면 `default_max_connections()`: `RLIMIT_NOFILE` 소프트 한도에서 32를 뺌 (한도가 64 이하면 32, 무제한이면 100,000). 여유분은 리스너, 파일, 루프 자원용입니다.
- `session`은 `Active` 가드가 소멸할 때 `active`를 줄입니다. 호출한 쪽이 이미 센 연결이므로 `session` 안에서는 올리지 않습니다.
- 쉬는 동안 `sleep_for`를 쓰는 이유: fd 고갈 중에는 새 fd(타이머 등)를 만들 수 없기 때문입니다.
- 503 응답은 `send_now`(한 번만 시도)라서 상대가 느리면 전달되지 않을 수 있습니다. 거절 때문에 서버가 막히지 않는 쪽을 택했습니다.

## `run`: 한 줄 진입점

`run(options, handler)`는 `detail::run_impl`을 부르는 템플릿입니다.

- `detail::adapt`가 사용자 핸들러를 `LoopHandler`로 바꿉니다. `f(loop, request)`가 호출되면 그것을, 아니면 `f(request)`를 부르고, 결과가 `Response`이면 `detail::ready`(바로 `co_return`하는 코루틴)로 `Task<Response>`에 감쌉니다.
- `run_impl`은 `EventLoop`와 `TcpListener`를 만들고, `sigaction`으로 SIGINT/SIGTERM에 `loop.stop()`을 거는 핸들러를 설치하고(`stop`은 시그널에서 불러도 안전), `serve`를 `spawn`한 뒤 `run()`합니다. 리턴하기 전에 원래 시그널 처리를 복원합니다.
- 현재 루프를 가리키는 전역(`g_running`) 하나를 쓰므로 `run`은 동시에 하나만 돌 수 있습니다.
- 기본 `host`를 `127.0.0.1`로 둔 것은 실수로 외부에 노출하지 않게 하기 위해서입니다.
- 위 동작은 `http_server`(동기 핸들러)와 `http_run_async`(코루틴 핸들러)를 실행하고 SIGINT, SIGTERM으로 종료 코드 0이 나오는 것까지 직접 확인했습니다. 전용 자동 테스트는 아직 없습니다.

## Response 헬퍼와 Router

- `Response::text/html/json/redirect`는 정적 함수입니다. `make`(private)가 `Content-Type` 하나가 든 `Response`를 만듭니다. private 정적 함수만 있어서 `Response`는 여전히 집합체이고 `Response{.status = ...}` 지정 초기화가 됩니다.
- `Router`는 경로(`/`로 나눈 구간 목록)와 `LoopHandler`를 등록 순서대로 보관하고, 요청마다 순서대로 훑어 처음 맞는 경로를 씁니다. 구간은 빈 구간도 구간으로 세므로 `/users/`는 `/users/:id`에 맞지 않습니다.
- 경로 매개변수가 없으면 요청을 그대로 넘기고, 있으면 `Request`를 복사해 `params`를 채운 뒤 넘깁니다 (복사본은 `operator()` 코루틴 프레임에 있어 핸들러가 끝날 때까지 삽니다. 본문이 크면 복사 비용이 듭니다).
- 메서드가 틀리면 맞은 경로들의 메서드를 모아 `405`의 `Allow`로 보냅니다. 어느 경로에도 안 맞으면 404. `HEAD`는 `GET` 경로에 맞춥니다.
- 패턴이 `/`로 시작하지 않으면 등록할 때 `std::invalid_argument`를 던집니다.

## 설계 메모

- 핸들러 실행 시간에는 마감이 없습니다. 핸들러에서 `co_await`로 기다리는 것은 허용되고 다른 연결을 막지 않습니다.
- 오류 응답 직후 연결을 닫기 때문에, 큰 본문을 보내던 클라이언트는 응답을 받지 못하고 리셋을 만날 수 있습니다.
- 응답은 한 번에 메모리에 만들어 보냅니다. 스트리밍 응답은 없습니다.

## 테스트

`tests/test_http.cpp` 전체. 항목별 설명은 [test_http.md](test_http.md).
