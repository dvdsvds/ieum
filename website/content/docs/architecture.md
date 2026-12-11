# 아키텍처
## 라이브러리
저장소는 `libs/` 아래의 라이브러리를 각각 따로 빌드하고 `ieum::<이름>`으로 등록합니다.

| 라이브러리 | 역할 | 의존 대상 |
|---|---|---|
| `itda` | 네트워크 | 스레드. TLS 모듈은 OpenSSL. |
| `dure` | 스레드 풀 | 스레드 |

`<ieum/itda/offload.hpp>`가 둘을 잇습니다. 헤더 전용이며 두 타깃을 모두 링크해야 합니다.

## itda의 계층
| 계층 | 소스 |
|---|---|
| 런타임 | `event_loop.cpp`, `task.hpp` |
| 전송 | `tcp.cpp`, `tls.cpp` |
| HTTP | `http_message.cpp`, `http_router.cpp`, `http_server.cpp`, `http_client.cpp`, `http_files.cpp` |
| HTTP/2 | `http2.cpp`, `hpack.cpp` |
| WebSocket과 데이터 | `websocket.cpp`, `encoding.cpp`, `json.cpp` |

## 스레드
`EventLoop`는 단일 스레드 epoll 루프입니다. `Options::threads`가 1보다 크면 `http::run`이 그 수만큼 루프를 각자의 스레드에서 시작합니다. 각 루프는 자기 `SO_REUSEPORT` 리스너와 핸들러 복사본을 가집니다.

## 공정성
바쁜 연결은 작업 32번마다 양보해서 다른 연결이 실행되게 합니다. `co_await` 없이 오래 계산하는 코드는 양보하지 않습니다.
