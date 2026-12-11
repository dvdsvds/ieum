# HTTP Server
## run
서버를 실행하고, SIGINT나 SIGTERM을 받으면 종료한 뒤 반환합니다.
```cpp
template <class F, class... Args> void run(const Options &options, F handler, Args... args);
template <class F, class... Args> void run(std::uint16_t port, F handler, Args... args);
```

## serve
직접 만든 리스너로 루프가 멈출 때까지 연결을 받습니다.
```cpp
Task<> serve(EventLoop &loop, TcpListener &listener, Handler handler, Timeouts timeouts = {}, Limits limits = {});
```

## struct Options
| 멤버 | 기본값 | 설명 |
|---|---|---|
| `host` | `"127.0.0.1"` | 바인딩 주소 |
| `port` | `8080` | 포트 |
| `threads` | `1` | 이벤트 루프 개수 |
| `timeouts`, `limits` | 아래 참고 | |
| `certificate`, `private_key` | 비어 있음 | PEM 파일 경로. 지정하면 TLS 모듈로 HTTPS를 제공합니다. |

## class Router
| 함수 | 설명 |
|---|---|
| `get`, `post`, `put`, `patch`, `del` `(pattern, handler, args...)` | 라우트 등록. `Router &`를 반환하므로 이어서 호출할 수 있습니다. |
| `websocket(pattern, handler, args...)` | WebSocket으로 업그레이드하는 GET 라우트 |
| `files(prefix, directory)` | 디렉터리의 파일을 GET, HEAD로 제공 |
| `allow_origin(origin)` | WebSocket 허용 출처 추가. `"*"`는 전체 허용 |

패턴은 고정 경로이거나 `:name` 형태의 매개변수 구간을 포함할 수 있습니다. 여러 라우트가 맞으면 먼저 등록한 라우트가 쓰입니다. 경로는 맞는데 메서드가 다르면 405, 맞는 경로가 없으면 404로 응답합니다.

## struct Request
| 멤버·함수 | 반환값 |
|---|---|
| `method`, `target`, `body`, `headers` | 받은 값 그대로 |
| `major_version`, `minor_version` | HTTP/2에서는 2와 0 |
| `client_name` | 검증된 클라이언트 인증서의 CN. 없으면 빈 문자열 |
| `header(name, fallback)` | 같은 이름의 첫 번째 헤더 값 (대소문자 구분 없음) |
| `param(name, fallback)` | 경로 매개변수 |
| `query(name, fallback)` | 퍼센트 디코딩한 쿼리 값 |
| `param_int(name)` | `std::int64_t`. 정수가 아니면 `BadRequest` |
| `query_int(name, fallback)` | `std::int64_t`. 정수가 아니면 `BadRequest` |
| `has_header`, `has_param`, `has_query` | `bool` |
| `path()` | 쿼리 문자열을 뺀 경로 |
| `json()` | `Json`. 파싱에 실패하면 `BadRequest` |
| `header_view(name)`, `path_view()` | 복사 없는 뷰. 요청이 살아 있는 동안만 유효 |

## struct Response
멤버는 `status`, `headers`, `body`입니다.

| 정적 함수 | 결과 |
|---|---|
| `text(body, status)` | `text/plain; charset=utf-8` |
| `html(body, status)` | `text/html; charset=utf-8` |
| `json(value, status)` | `application/json`. `Json`이나 문자열을 받음 |
| `redirect(location, status = 302)` | `Location` 헤더를 붙인 리다이렉트 |
| `file(path)` | 파일 응답. 열 수 없으면 404. 요청 값으로 경로를 만들지 마세요. |
| `stream(type, next, status)` | `next()`가 돌려주는 조각을 차례로 전송, `std::nullopt`면 끝 |

## class Body
`Task<std::optional<std::string>> next()`는 요청 본문의 다음 조각을 돌려주고, 다 읽으면 `std::nullopt`를 돌려줍니다.

## class Error, class BadRequest
핸들러에서 `Error(int status, const std::string &message)`를 던지면 해당 상태 코드로 응답합니다. `BadRequest`는 `std::invalid_argument`를 상속하며 400으로 응답합니다.

## struct Timeouts
| 멤버 | 기본값 | 적용 대상 |
|---|---|---|
| `idle` | 60초 | 다음 요청을 기다리는 시간 |
| `header` | 10초 | 헤더 수신 |
| `body` | 30초 | 본문 수신 (나눠 받을 때는 조각마다) |
| `write` | 30초 | 응답 전송 (스트리밍은 조각마다) |
| `handshake` | 10초 | TLS 핸드셰이크 |
| `handler` | 30초 | 핸들러 대기 시간. 0이면 제한 없음 |
| `ping` | 30초 | WebSocket이 조용할 때 ping을 보내는 간격. 0이면 끔 |

## struct Limits
| 멤버 | 기본값 |
|---|---|
| `max_connections` | 0 (파일 디스크립터 한도에서 여유분을 뺀 값) |
| `accept_backoff` | 50 ms |
| `max_streamed_body` | 100 MiB |
| `max_message_size` | 1 MiB |
| `max_send_queue` | 4 MiB |
| `http2` | `true` |
