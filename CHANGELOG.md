# 변경점

## 릴리스 전

- 성능: `Group::post`, `post_binary`가 다른 스레드의 연결마다 호출하고 복사하던 것을 스레드마다 한 번으로 줄였습니다.
- HTTP/1.1 응답에 `Connection: keep-alive` 헤더를 붙이지 않습니다(HTTP/1.1은 기본이 연결 유지). HTTP/1.0 클라이언트와 `Connection: close`는 그대로입니다.
- 성능: JSON 응답의 힙 할당을 줄였습니다. `Json::Array`, `Json::Object`를 `Json`에 옮겨 담을 때 원소를 다시 만들지 않습니다.

## v0.4.0 (2026-12-17)

### 올릴 때 확인할 것

- `find_package(ieum 0.3)`처럼 버전을 적었다면 `0.4`로 바꾸세요. 가운데 숫자가 같은 버전끼리만 호환됩니다.
- `Response::json`에 `Json` 값이나 구조체를 넘기면 본문 끝에 줄바꿈이 붙습니다. 본문을 바이트 단위로 비교하는 테스트는 고치세요.

### 바뀐 점

- `itda::State<T>`가 `T`의 생성자 인자를 받습니다: `itda::State<Db> db("board.db");`
- 압축 모듈: 64 KiB 이상의 응답 본문은 보조 스레드에서 압축합니다. 큰 응답을 압축하는 동안에도 다른 요청을 처리합니다.
- `dure::Pool()`의 기본 스레드 수는 프로세스가 쓸 수 있는 CPU 수입니다(affinity, cgroup 제한 반영).
- 성능: 유휴 HTTP 연결의 메모리, UDP 수신, 요청당 힙 할당을 줄였습니다.

### 고침

- io_uring: completion queue가 넘치지 않게, 중간에 제출할 때 완료를 함께 거둡니다.

## v0.3.0 (2026-12-14)

### 올릴 때 확인할 것

- `find_package(ieum 0.2)`처럼 버전을 적었다면 `0.3`으로 바꾸세요. 가운데 숫자가 같은 버전끼리만 호환됩니다.
- SIGINT, SIGTERM을 받으면 처리 중인 요청을 최대 10초 기다린 뒤 끝냅니다(`Options::shutdown_timeout`).
- 압축 모듈을 링크하면 1 KiB 이상의 텍스트, JSON 응답을 gzip으로 보냅니다(`Limits::min_compress_size`, 0이면 끔).

### 추가

- 미들웨어 `Router::use`(경로를 정할 수 있음), CORS, 쿠키, 세션, 요청 수 제한
- 비밀번호 해시 `hash_password`, `verify_password`(TLS 모듈)
- 파일 업로드(multipart), urlencoded 폼 `Request::form`
- `"*name"` 경로, `Router::route`로 `OPTIONS` 등 다른 메서드 등록
- `Limits::max_body`, `Request::remote_address`
- 접속 로그와 Prometheus 지표(`Options::monitor`)
- 인증서 다시 읽기(`TlsContext::reload`, SIGHUP), 클라이언트의 TLS 세션 재사용
- `http::Client::with`로 요청 헤더 지정
- `write_all`에 문자열 전달
- TCP io_uring(`ITDA_IOURING`, 기본 꺼짐)

### 고침

- WebSocket: 프로토콜 위반 뒤 연결을 끝까지 닫습니다.
- multipart: 크기 한도 근처에서 본문이 잘려 도착해도 거절하지 않습니다.
- 500으로 답한 이유를 로그에 남깁니다.
- 등록할 수 없는 형태의 핸들러는 컴파일 오류가 이유를 알려 줍니다.
