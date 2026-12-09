# 6. API 레퍼런스

모두 `namespace itda`(HTTP는 `itda::http`)에 있습니다. 동작 설명은 각 장을 참고하세요.

## `itda/task.hpp`

| 항목 | 설명 |
|---|---|
| `Task<T = void>` | 지연 실행 코루틴 타입. 이동만 가능하고 `[[nodiscard]]` |
| `co_await task` | 시작하고 끝날 때까지 기다린 뒤 `T`를 돌려줌. 예외는 다시 던져짐 |

## `itda/event_loop.hpp`

| 항목 | 설명 |
|---|---|
| `Clock` | `std::chrono::steady_clock` |
| `Deadline` | `Clock::time_point` |
| `no_deadline` | 마감 없음 (`Deadline::max()`) |
| `EventLoop()` | 생성. 실패하면 `std::system_error`. 복사 불가 |
| `spawn(Task<> task)` | 작업을 즉시 첫 대기 지점까지 실행하고 루프가 소유 |
| `run()` | 이벤트 처리. `stop()` 호출 또는 대기 중인 일이 없으면 반환. 다시 호출 가능 |
| `stop()` | 종료 요청. **다른 스레드와 시그널 핸들러에서 호출 가능한 유일한 함수** |
| `sleep_for(std::chrono::milliseconds)` | `co_await`용. fd 없이 대기 |
| `readable(int fd, Deadline = no_deadline)` | `co_await`하면 읽기 준비 시 `true`, 마감이 지나면 `false` |
| `writable(int fd, Deadline = no_deadline)` | 쓰기 준비 시 `true`, 마감이 지나면 `false` |
| `forget(int fd)` | 직접 관리하는 fd를 닫기 전에 감시 해제 |

## `itda/tcp.hpp`

| 항목 | 설명 |
|---|---|
| `TcpListener(EventLoop&, const std::string &host, std::uint16_t port, int backlog = 1024)` | IPv4 서버 소켓. 포트 0은 빈 포트 선택. 복사 불가 |
| `Task<TcpStream> accept()` | 연결 하나를 받음 |
| `std::uint16_t port() const` | 실제로 열린 포트 |
| `TcpStream` | 연결된 논블로킹 소켓. 이동만 가능, 소멸 시 닫음 |
| `Task<std::size_t> read_some(std::span<std::byte>, Deadline = no_deadline)` | 읽은 바이트 수. 0은 상대가 닫음. 마감이 지나면 `std::system_error(timed_out)` |
| `Task<> write_all(std::span<const std::byte>, Deadline = no_deadline)` | 전부 보냄. 마감이 지나면 `std::system_error(timed_out)` |
| `void send_now(std::span<const std::byte>) noexcept` | 기다리지 않고 한 번 보냄. 오류 무시 |
| `void close() noexcept` | 닫기. 여러 번 호출해도 안전 |

## `itda/http.hpp`

| 항목 | 설명 |
|---|---|
| `max_head_size` | 8 KiB. 요청 줄과 헤더의 최대 크기 |
| `max_body_size` | 1 MiB. 요청 본문의 최대 크기 |
| `Header { std::string name, value; }` | 헤더 한 줄 |
| `Request` | `method`, `target`, `body`, `minor_version`, `headers`, `params`, `header(name)`, `param(name)`, `path()` |
| `Response` | `status`(기본 200), `headers`, `body`. 정적 헬퍼 `text(body, status=200)`, `html(body, status=200)`, `json(body, status=200)`, `redirect(location, status=302)` |
| `Router` | `get`, `post`, `put`, `patch`, `del`(`pattern`, 핸들러)로 경로를 등록(체인 가능). 객체 자체를 `run`에 넘기거나 `router(loop, request)`로 호출. 패턴이 `/`로 시작하지 않으면 `std::invalid_argument` |
| `Handler` | `std::function<Task<Response>(const Request &)>` |
| `Timeouts` | `idle` 60초, `header` 10초, `body` 30초, `write` 30초 (모두 `std::chrono::milliseconds`) |
| `Limits` | `max_connections`(0 = 자동), `accept_backoff`(50ms) |
| `Options` | `host`("127.0.0.1"), `port`(8080), `timeouts`, `limits` |
| `LoopHandler` | `std::function<Task<Response>(EventLoop &, const Request &)>`. 보통 직접 쓰지 않고 `run`이 변환해 줌 |
| `void run(const Options&, F handler)`, `void run(std::uint16_t port, F handler)` | 루프와 리스너를 만들어 서버를 띄우고 SIGINT/SIGTERM에서 멈춰 리턴. `F`는 `Response`나 `Task<Response>`를 돌려주는 `f(request)` 또는 `f(loop, request)` |
| `Task<> serve(EventLoop&, TcpListener&, Handler, Timeouts = {}, Limits = {})` | 연결을 받아 요청마다 핸들러를 호출. `spawn`해서 쓰며 루프가 멈출 때까지 돎 |
| `Head parse_head(std::string_view)` | 요청 줄과 헤더 해석. `Head`는 `error`, `request`, `content_length`, `chunked`, `keep_alive` |
| `ChunkedDecoder` | chunked 본문 증분 해석기. `feed(buffer, body)`는 `Status::need_more`, `done`, `error`를 돌려주고 `error()`는 응답할 상태 코드 |

## 던지는 예외 요약

| 예외 | 언제 |
|---|---|
| `std::system_error` | 운영체제 호출 실패, 타임아웃(`std::errc::timed_out`) |
| `std::invalid_argument` | `TcpListener`에 IPv4 주소가 아닌 값 |
| `std::logic_error` | 같은 fd의 같은 방향을 동시에 둘 기다림 |
| `Task`를 통해 전달되는 예외 | `co_await`한 쪽으로 그대로 전달 |
