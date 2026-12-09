# 4. HTTP 서버

헤더는 `#include "itda/http.hpp"`이고 `itda::http` 이름공간을 씁니다.

## 기본 구조

핸들러는 요청을 받아 응답을 돌려주는 코루틴 함수입니다.

```cpp
itda::Task<itda::http::Response> handle(const itda::http::Request &request) {
    co_return itda::http::Response{.headers = {{"Content-Type", "text/plain"}}, .body = "hello\n"};
}

itda::EventLoop loop;
itda::TcpListener listener(loop, "127.0.0.1", 8080);
loop.spawn(itda::http::serve(loop, listener, handle));
loop.run();
```

`Handler`는 `std::function<Task<Response>(const Request &)>`이므로 일반 함수, 람다, 함수 객체를 모두 쓸 수 있습니다. 서버는 연결마다 요청을 읽어 해석하고, 핸들러를 부르고, 돌려받은 응답을 보냅니다. 한 연결에서 요청 여러 개가 올 수 있고(keep-alive), 응답은 요청 순서대로 나갑니다.

## Request: 받은 요청

| 필드 | 타입 | 설명 |
|---|---|---|
| `method` | `std::string` | `"GET"`, `"POST"` 등. 대소문자 그대로 |
| `target` | `std::string` | 요청 대상 전체. **쿼리 문자열이 붙어 있고 퍼센트 디코딩은 하지 않습니다** (`/a?x=1`) |
| `minor_version` | `int` | HTTP/1.1이면 1, HTTP/1.0이면 0 |
| `headers` | `std::vector<Header>` | 받은 순서와 대소문자 그대로. `Header`는 `name`, `value` |
| `body` | `std::string` | 본문. `Content-Length`든 chunked든 이미 다 읽은 상태입니다 |
| `header(name)` | `std::optional<std::string_view>` | 이름의 대소문자를 구분하지 않고 **첫 번째** 값을 찾습니다 |

- `header()`가 돌려주는 값은 `string_view`입니다. 응답 헤더에 넣을 때는 `std::string(값)`으로 복사하세요 (`value_or`의 결과를 `Header`에 바로 넣으면 컴파일되지 않습니다).
- `request`는 핸들러가 끝날 때까지만 유효합니다. `co_await` 뒤에도 쓸 수 있지만, 핸들러 밖으로 참조를 가져가면 안 됩니다.
- 경로와 쿼리를 나누려면 직접 잘라야 합니다: `target.substr(0, target.find('?'))`.

## Response: 보낼 응답

| 필드 | 기본값 | 설명 |
|---|---|---|
| `status` | 200 | **200~599만 허용합니다.** 그 밖(100번대 등)이면 500으로 바뀝니다 |
| `headers` | 비어 있음 | 추가할 헤더 |
| `body` | 빈 문자열 | 본문. 응답 전체를 메모리에 만들어 한 번에 보냅니다 |

```cpp
co_return Response{.status = 201, .headers = {{"Location", "/items/7"}}, .body = "created\n"};
```

서버가 알아서 하는 것:

| 항목 | 동작 |
|---|---|
| 상태 줄 | `HTTP/1.1 <코드> <사유구>`. 요청이 1.0이어도 응답은 1.1로 시작합니다 |
| `Content-Length` | 항상 서버가 붙입니다. 204와 304에서는 붙이지 않고 본문도 보내지 않습니다 |
| `Connection` | 서버가 `keep-alive` 또는 `close`로 붙입니다 |
| `HEAD` 요청 | 핸들러는 `GET`처럼 처리하고, 서버가 본문만 빼고 보냅니다. `Content-Length`는 본문 크기 그대로입니다 |
| `Expect: 100-continue` | 본문이 아직 안 왔으면 서버가 `100 Continue`를 먼저 보냅니다 |
| `Date`, `Server` | **붙이지 않습니다.** 필요하면 직접 헤더에 넣으세요 |

직접 넣을 수 **없는** 헤더: `Content-Length`, `Transfer-Encoding`, `Connection`. 헤더 이름이 토큰 문자가 아니거나, 값에 CR/LF 같은 제어 문자가 있어도 안 됩니다(응답 분할 공격 방지). 위반하면 응답을 500으로 바꾸고 연결을 닫습니다.

알려진 사유구: 200, 201, 204, 301, 302, 304, 400, 401, 403, 404, 405, 413, 431, 500, 501, 503, 505. 그 밖의 코드는 사유구가 `Unknown`으로 나갑니다(상태 코드는 정상).

## 라우팅

라우터는 없습니다. 핸들러 안에서 `if`로 나누면 됩니다. 아래는 경로, 메서드, 쿼리 무시, 본문 되돌리기, 대기, Ctrl-C 종료를 보여 주는 예제입니다 ([examples/http_router.cpp](../../examples/http_router.cpp)).

```cpp
#include "itda/http.hpp"
#include <csignal>
#include <cstdio>

using namespace itda;
using http::Request, http::Response;

EventLoop *g_loop = nullptr; // stop() is safe to call from a signal handler

Task<Response> route(EventLoop &loop, const Request &request) {
    const std::string_view path = std::string_view(request.target).substr(0, request.target.find('?'));
    if (path == "/") co_return Response{.headers = {{"Content-Type", "text/plain"}}, .body = "itda router example\n"};
    if (path == "/echo") {
        if (request.method != "POST") co_return Response{.status = 405, .headers = {{"Allow", "POST"}}};
        const auto type = request.header("content-type").value_or("application/octet-stream"); // a string_view: copy it into a std::string
        co_return Response{.headers = {{"Content-Type", std::string(type)}}, .body = request.body};
    }
    if (path == "/slow") { co_await loop.sleep_for(std::chrono::milliseconds(200)); co_return Response{.body = "done after 200 ms\n"}; }
    if (path == "/headers") {
        std::string out;
        for (const auto &h : request.headers) out += h.name + ": " + h.value + "\n";
        co_return Response{.headers = {{"Content-Type", "text/plain"}}, .body = out};
    }
    co_return Response{.status = 404, .body = "not found\n"};
}

int main() {
    EventLoop loop;
    g_loop = &loop;
    std::signal(SIGINT, [](int) { g_loop->stop(); });
    std::signal(SIGTERM, [](int) { g_loop->stop(); });
    TcpListener listener(loop, "127.0.0.1", 8081);
    const http::Timeouts timeouts{.idle = std::chrono::seconds(30), .header = std::chrono::seconds(5)};
    const http::Limits limits{.max_connections = 10'000};
    std::printf("router example on http://127.0.0.1:%u (Ctrl-C to stop)\n", unsigned{listener.port()});
    std::fflush(stdout);
    loop.spawn(http::serve(loop, listener, [&loop](const Request &request) { return route(loop, request); }, timeouts, limits));
    loop.run();
    std::printf("stopped\n");
}
```

직접 확인한 결과입니다.

| 요청 | 결과 |
|---|---|
| `GET /` | 200, `itda router example` |
| `GET /echo` | 405, `Allow: POST` |
| `POST /echo` (JSON) | 보낸 본문과 `Content-Type`을 그대로 돌려줌 |
| `POST /echo` (`Transfer-Encoding: chunked`) | 이어 붙인 본문을 돌려줌 |
| `POST /echo?x=1` | 쿼리가 있어도 `/echo`로 처리 |
| `GET /slow` | 0.2초 뒤 응답. 그동안 다른 요청은 계속 처리됨 |
| `GET /nope?x=1` | 404 |

### 람다로 상태나 루프를 넘길 때

```cpp
loop.spawn(http::serve(loop, listener, [&loop](const Request &request) { return route(loop, request); }));
```

`serve`가 핸들러를 보관하므로 람다는 서버가 도는 동안 살아 있습니다. 그래도 **코루틴 자체를 람다로 쓰는 것**(`[&](auto &r) -> Task<Response> { co_await ...; }`)은 피하세요. 캡처는 코루틴 프레임이 아니라 람다 객체에 있어서 위험합니다. 위처럼 일반 코루틴 함수를 부르는 얇은 람다가 안전합니다.

## 본문 읽기

- `Content-Length`가 있으면 그 크기만큼, `Transfer-Encoding: chunked`면 chunk를 이어 붙여 `request.body`에 담아서 핸들러를 부릅니다. 핸들러는 둘을 구분할 필요가 없습니다.
- 본문은 최대 **1 MiB**(`http::max_body_size`)이고 넘으면 413으로 거절합니다. 헤더는 최대 **8 KiB**(`http::max_head_size`)입니다. 이 값은 상수라서 바꾸려면 헤더를 고쳐야 합니다.
- chunk 확장은 검사 후 무시하고, 트레일러는 검사 후 버립니다(핸들러에 전달되지 않습니다).
- 스트리밍 수신은 없습니다. 본문을 다 받은 뒤에 핸들러가 불립니다.

## 서버가 먼저 거절하는 요청

핸들러까지 오지 않고 서버가 바로 응답한 뒤 연결을 닫습니다.

| 상황 | 응답 |
|---|---|
| 요청 줄이 잘못됨, 헤더 이름 뒤 공백, 줄 접기, LF 단독, 제어 문자 | 400 |
| HTTP/1.1인데 `Host`가 없거나 둘 이상 | 400 |
| `Content-Length`가 숫자가 아니거나 중복 | 400 |
| `Transfer-Encoding`과 `Content-Length`를 함께 보냄, `Transfer-Encoding` 중복, HTTP/1.0에서 chunked | 400 |
| chunk 크기가 16진수가 아님, chunk 뒤에 CRLF가 없음 | 400 |
| 본문이 1 MiB 초과, chunk 크기 숫자 넘침 | 413 |
| 헤더가 8 KiB 초과, 트레일러가 8 KiB 초과 | 431 |
| `Transfer-Encoding`이 `chunked`가 아님 (`gzip` 등) | 501 |
| `HTTP/2.0` 등 지원하지 않는 버전 | 505 |

## 핸들러에서 오류가 나면

| 상황 | 서버의 동작 |
|---|---|
| 핸들러가 예외를 던짐 | 500을 보내고 연결을 닫습니다. 예외 내용은 출력하지 않습니다 |
| 응답이 규칙을 어김 (금지된 헤더, 상태 코드 범위 밖 등) | 500을 보내고 연결을 닫습니다 |
| 핸들러가 오래 걸림 | **제한이 없습니다.** 느린 핸들러는 그 연결만 붙잡고, 블로킹 호출은 모든 연결을 멈춥니다 |

예외를 직접 처리하고 싶다면 핸들러 안에서 `try`/`catch`로 원하는 응답을 만드세요.

## Timeouts: 느린 클라이언트 막기

마감이 지나면 응답 없이 연결을 닫습니다. 기본값은 모두 **절대 마감**이라 조금씩 보내도 늘어나지 않습니다.

| 항목 | 기본값 | 마감 기준 |
|---|---|---|
| `idle` | 60초 | 다음 요청의 첫 바이트를 기다리는 시간 |
| `header` | 10초 | 헤더 전체. 첫 바이트가 온 때부터 |
| `body` | 30초 | 본문 전체 |
| `write` | 30초 | 응답 전체 (`100 Continue`와 오류 응답도 각각) |

```cpp
const http::Timeouts timeouts{.idle = std::chrono::seconds(30), .header = std::chrono::seconds(5)};
loop.spawn(http::serve(loop, listener, handle, timeouts));
```

지정하지 않은 항목은 기본값입니다. **핸들러 실행 시간에는 적용되지 않습니다.**

## Limits: 연결 수와 fd 고갈

| 항목 | 기본값 | 동작 |
|---|---|---|
| `max_connections` | 0 | 0이면 `RLIMIT_NOFILE`(`ulimit -n`) 소프트 한도에서 32를 뺀 값(한도가 64 이하면 32, 무제한이면 100,000) |
| `accept_backoff` | 50ms | fd나 메모리가 모자라 `accept`가 실패하면 이만큼 쉬고 다시 받음 |

```cpp
const http::Limits limits{.max_connections = 10'000};
loop.spawn(http::serve(loop, listener, handle, http::Timeouts{}, limits));
```

- 동시 연결이 `max_connections`에 도달하면 새 연결에는 `503 Service Unavailable`과 `Retry-After: 1`을 보내고 닫습니다. 기존 연결이 닫혀 자리가 나면 다시 받습니다.
- `accept`가 fd 고갈(`EMFILE`, `ENFILE`)이나 메모리 부족으로 실패해도 서버는 죽지 않습니다. 쉬었다가 다시 시도하고, 쉬는 동안에는 fd가 필요 없는 `sleep_for`를 씁니다.
- `max_connections`는 `ulimit -n`보다 작아야 합니다. 핸들러가 파일을 열거나 다른 소켓을 쓰면 fd가 더 필요하기 때문입니다. 한도를 올리려면 `ulimit -n 65536`처럼 서버를 시작하기 전에 올리세요.

## 서버 안전 수칙

- 인터넷에 직접 노출하지 마세요. TLS가 없고 핸들러 시간 제한도 없습니다. 리버스 프록시(nginx 등) 뒤에서 쓰세요.
- 핸들러에서 블로킹 호출(동기 DB, `sleep`, 큰 파일 읽기)을 하지 마세요. 모든 연결이 멈춥니다.
- 큰 응답은 전부 메모리에 만들어 보냅니다. 파일 서빙이나 스트리밍에는 아직 맞지 않습니다.

## 파서만 따로 쓰기

HTTP 해석 부분은 소켓과 분리되어 있어 다른 곳에서도 쓸 수 있습니다.

| 함수 | 설명 |
|---|---|
| `http::parse_head(text)` | 요청 줄과 헤더(끝의 빈 줄 포함)를 해석합니다. 실패하면 `Head::error`에 응답할 상태 코드가 들어 있고, 성공하면 0입니다 |
| `http::ChunkedDecoder` | 지금까지 읽은 바이트를 `feed(buffer, body)`로 넘기면 해석한 만큼 소비합니다. `need_more`, `done`, `error`를 돌려주고, 본문 뒤의 바이트는 `buffer`에 남습니다 |
