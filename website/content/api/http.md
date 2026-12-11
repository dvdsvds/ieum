# HTTP 서버
## run
서버를 시작하고 SIGINT나 SIGTERM을 받으면 멈춘 뒤 반환합니다.
```cpp
template <class F, class... Args> void run(const Options &options, F handler, Args... args);
template <class F, class... Args> void run(std::uint16_t port, F handler, Args... args);
```

## serve
루프가 멈출 때까지 직접 만든 리스너에서 연결을 받습니다.
```cpp
Task<> serve(EventLoop &loop, TcpListener &listener, Handler handler, Timeouts timeouts = {}, Limits limits = {});
```

## struct Options
| 멤버 | 기본값 | 의미 |
|---|---|---|
| `host` | `"127.0.0.1"` | 대기 주소 |
| `port` | `8080` | 대기 포트 |
| `threads` | `1` | 이벤트 루프 수 |
| `timeouts`, `limits` | 아래 참고 | |
| `certificate`, `private_key` | 비어 있음 | PEM 파일. TLS 모듈과 함께 HTTPS로 서비스합니다. |

## class Router
| 함수 | 의미 |
|---|---|
| `get`, `post`, `put`, `patch`, `del` `(pattern, handler, args...)` | 라우트 등록. `Router &`를 반환합니다. |
| `websocket(pattern, handler, args...)` | WebSocket으로 업그레이드하는 GET 라우트 |
| `files(prefix, directory)` | GET과 HEAD로 파일 제공 |
| `allow_origin(origin)` | 허용할 WebSocket 출처를 하나 추가, 또는 `"*"` |

패턴은 정확한 경로이거나 `:name` 구간을 포함합니다. 먼저 등록한 라우트가 우선합니다. 경로는 맞지만 메서드가 다르면 405, 맞는 경로가 없으면 404를 반환합니다.

## struct Request
| 멤버 또는 함수 | 반환 |
|---|---|
| `method`, `target`, `body`, `headers` | 받은 그대로 |
| `major_version`, `minor_version` | HTTP/2에서는 2와 0 |
| `client_name` | 검증된 클라이언트 인증서의 CN, 없으면 빈 값 |
| `header(name, fallback)` | 첫 번째 헤더 값, 대소문자 구분 없음 |
| `param(name, fallback)` | 경로 매개변수 |
| `query(name, fallback)` | 퍼센트 디코딩된 쿼리 값 |
| `param_int(name)` | `std::int64_t`, `BadRequest`를 던짐 |
| `query_int(name, fallback)` | `std::int64_t`, `BadRequest`를 던짐 |
| `has_header`, `has_param`, `has_query` | `bool` |
| `path()` | 쿼리 문자열을 뺀 target |
| `json()` | `Json`, `BadRequest`를 던짐 |
| `header_view(name)`, `path_view()` | 요청이 살아 있는 동안 유효한 뷰 |

## struct Response
멤버는 `status`, `headers`, `body`입니다.

| 정적 함수 | 결과 |
|---|---|
| `text(body, status)` | `text/plain; charset=utf-8` |
| `html(body, status)` | `text/html; charset=utf-8` |
| `json(value, status)` | `application/json`, `Json`이나 문자열로 만듦 |
| `redirect(location, status = 302)` | `Location` 헤더 |
| `file(path)` | 파일, 열 수 없으면 404. 경로를 요청 데이터로 만들면 안 됩니다. |
| `stream(type, next, status)` | `next()`가 주는 조각, `std::nullopt`로 끝남 |

## class Body
`Task<std::optional<std::string>> next()`는 요청 본문의 다음 조각을 반환하고, 마지막 조각 뒤에는 `std::nullopt`를 반환합니다.

## class Error, class BadRequest
`Error(int status, const std::string &message)`는 그 상태 코드로 응답합니다. `BadRequest`는 `std::invalid_argument`를 상속하며 400으로 응답합니다.

## struct Timeouts
| 멤버 | 기본값 | 적용 대상 |
|---|---|---|
| `idle` | 60초 | 요청 대기 |
| `header` | 10초 | 헤더 전체 |
| `body` | 30초 | 본문 전체, 또는 조각 하나 |
| `write` | 30초 | 응답, 또는 조각 하나 |
| `handshake` | 10초 | TLS 핸드셰이크 |
| `handler` | 30초 | 멈춰 있는 핸들러. 0이면 제한 없음. |
| `ping` | 30초 | 조용한 WebSocket. 0이면 보내지 않음. |

## struct Limits
| 멤버 | 기본값 |
|---|---|
| `max_connections` | 0 (파일 디스크립터 한도에서 예비분을 뺀 값) |
| `accept_backoff` | 50 ms |
| `max_streamed_body` | 100 MiB |
| `max_message_size` | 1 MiB |
| `max_send_queue` | 4 MiB |
| `http2` | `true` |
