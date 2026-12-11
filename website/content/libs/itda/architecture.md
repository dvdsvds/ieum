# 구조
itda 내부가 어떻게 나뉘고 스레드를 어떻게 쓰는지 설명합니다.

## 내부 계층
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

## 다른 라이브러리와의 관계
itda는 다른 IEUM 라이브러리 없이 빌드됩니다. 헤더 전용 기능인 `<ieum/itda/offload.hpp>`만 dure의 Thread Pool을 쓰므로, 이 헤더를 포함할 때는 `ieum::dure`도 함께 링크합니다. dure는 itda에 의존하지 않습니다.
