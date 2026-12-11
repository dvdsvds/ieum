# itda 개요
itda는 IEUM 패키지의 네트워크 라이브러리입니다. 이름은 "잇다"에서 왔습니다. Linux epoll 기반 이벤트 루프 위에서 C++20 코루틴으로 많은 연결을 처리합니다. 공개 API는 사용자가 참조와 포인터를 직접 관리하지 않아도 되도록 만들었습니다.

개발 초기 단계라 API가 바뀔 수 있습니다.

## 기능
| 기능 | 내용 | 문서 |
|---|---|---|
| HTTP Server | HTTP/1.1과 HTTP/2, 라우터, 스트리밍 본문, 파일 제공, 시간 제한, 멀티스레드 | [HTTP Server](@libs/itda/http) |
| HTTP Client | `http://`, `https://` 요청 | [HTTP Client](@libs/itda/client) |
| WebSocket | `ws://`, `wss://` 서버, `Group`으로 여러 연결에 보내기, Origin 확인 | [WebSocket](@libs/itda/websocket) |
| Runtime and TCP | `Async<T>`, 이벤트 루프, `TcpListener`, `TcpStream`, 블로킹 작업 넘기기 | [Runtime and TCP](@libs/itda/runtime) |
| JSON | 외부 의존성이 없는 `Json` 타입 | [JSON](@libs/itda/json) |
| TLS | TLS 1.2와 1.3 서버·클라이언트. 선택 모듈 | [TLS](@libs/itda/tls) |

## 타깃과 헤더
| 항목 | 값 |
|---|---|
| 네임스페이스 | `ieum::itda` |
| 통합 헤더 | `<ieum/itda.hpp>` (TLS 제외) |
| CMake 타깃 | `ieum::itda`, TLS 모듈은 `ieum::itda_tls` |
| find_package 컴포넌트 | `itda`, `itda_tls` |
| 의존성 | `Threads`. TLS 모듈은 OpenSSL 3.0 이상 |

## TLS 모듈 켜기
`ITDA_TLS` 옵션을 켜야 `ieum::itda_tls` 타깃이 생깁니다. `FetchContent_MakeAvailable`이나 `add_subdirectory`보다 먼저 설정하세요.
```cmake
set(ITDA_TLS ON)
FetchContent_MakeAvailable(ieum)
target_link_libraries(app PRIVATE ieum::itda_tls)
```

## 예제
```cpp
{{include hello}}
```
요청을 보내면 다음과 같이 응답합니다.
```console
$ curl localhost:8080/
hello
$ curl localhost:8080/users/7
{"id":7}
$ curl -i localhost:8080/users/abc
HTTP/1.1 400 Bad Request
```
세 번째 요청이 400이 되는 이유는 `param_int`가 정수가 아닌 값에 `http::BadRequest`를 던지기 때문입니다. 서버는 기본적으로 `127.0.0.1`에만 바인딩됩니다. 다른 컴퓨터에서 접속하려면 `itda::http::run({.host = "0.0.0.0", .port = 8080}, router)`처럼 host를 지정하세요.

## 제한 사항
- 작업 취소를 지원하지 않습니다. 시간 제한을 넘긴 핸들러도 끝까지 실행됩니다. 인터넷에 바로 노출하지 말고 리버스 프록시 뒤에서 쓰세요.
- 블로킹 호출은 이벤트 루프를 멈춥니다. 블로킹 작업은 [`itda::offload`](@libs/itda/runtime#template-itda-offload)로 넘기세요.
- WebSocket 클라이언트, 압축, 하위 프로토콜은 지원하지 않습니다.
- HTTP Client는 연결 재사용과 리다이렉트를 지원하지 않습니다.
- 이름 조회(`getaddrinfo`)와 파일 읽기는 이벤트 루프를 블로킹합니다.
- 파일 제공은 `Range` 요청과 캐시 헤더를 지원하지 않습니다.
