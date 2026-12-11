# 아키텍처
## 라이브러리 구성
`libs/` 아래 라이브러리는 각각 따로 빌드되고 `ieum::<이름>` 타깃으로 제공됩니다.

| 라이브러리 | 역할 | 의존성 |
|---|---|---|
| `itda` | 네트워크 | `Threads`. TLS 모듈은 OpenSSL도 필요 |
| `dure` | 스레드 풀 | `Threads` |

dure는 itda에 의존하지 않습니다. 반대로 itda의 헤더 전용 기능인 `<ieum/itda/offload.hpp>`는 dure 풀을 쓰므로, 이 헤더를 쓸 때만 `ieum::dure`도 함께 링크합니다.

## itda 내부 계층
| 계층 | 소스 |
|---|---|
| 런타임 | `event_loop.cpp`, `task.hpp` |
| 전송 | `tcp.cpp`, `tls.cpp` |
| HTTP | `http_message.cpp`, `http_router.cpp`, `http_server.cpp`, `http_client.cpp`, `http_files.cpp` |
| HTTP/2 | `http2.cpp`, `hpack.cpp` |
| WebSocket·데이터 | `websocket.cpp`, `encoding.cpp`, `json.cpp` |

## 스레드 모델
`EventLoop`는 단일 스레드 epoll 루프입니다. `Options::threads`가 2 이상이면 `http::run`이 그 수만큼 스레드를 만들고, 스레드마다 루프를 하나씩 띄웁니다. 각 루프는 `SO_REUSEPORT` 리스너와 핸들러 복사본을 따로 가집니다.

## 공정성
연결 하나가 루프를 독점하지 않도록 32번 실행할 때마다 다른 연결에 차례를 넘깁니다. 다만 `co_await` 없이 오래 계산하는 코드는 중간에 차례를 넘기지 못합니다.
