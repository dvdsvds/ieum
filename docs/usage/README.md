# itda 사용법

itda를 가져다 쓰는 사람을 위한 문서입니다. 라이브러리 내부가 궁금하면 [학습 문서](../learn/README.md)와 [파일별 설명](../files/README.md)을 보세요.

| 순서 | 문서 | 내용 |
|---|---|---|
| 1 | [설치와 빌드](01-install.md) | 프로젝트에 넣는 방법, 요구 사항 |
| 2 | [Task와 EventLoop](02-tasks-and-loop.md) | 코루틴을 만들고 실행하는 법, 종료, 시그널 |
| 3 | [TCP](03-tcp.md) | 서버 소켓, 읽기와 쓰기, 타임아웃 |
| 4 | [HTTP 서버](04-http-server.md) | 핸들러, 요청과 응답, 라우팅, 제한 |
| 5 | [오류와 흔한 실수](05-errors-and-pitfalls.md) | 어디서 어떤 예외가 나는지, 지켜야 할 규칙 |
| 6 | [API 레퍼런스](06-api-reference.md) | 공개 타입과 함수 전체 |

## 30초 시작

HTTP 서버 전체입니다 ([examples/http_server.cpp](../../examples/http_server.cpp)).

```cpp
#include "itda/http.hpp"
#include <cstdio>

itda::Task<itda::http::Response> handle(const itda::http::Request &request) {
    if (request.target != "/") co_return itda::http::Response{.status = 404, .body = "not found\n"};
    co_return itda::http::Response{.headers = {{"Content-Type", "text/plain"}}, .body = "hello from itda\n"};
}

int main() {
    itda::EventLoop loop;
    itda::TcpListener listener(loop, "127.0.0.1", 8080);
    std::printf("http server on http://127.0.0.1:%u\n", unsigned{listener.port()});
    std::fflush(stdout);
    loop.spawn(itda::http::serve(loop, listener, handle));
    loop.run();
}
```

```sh
g++ -std=c++20 -O2 -I include main.cpp src/*.cpp -o server && ./server
curl http://127.0.0.1:8080/        # hello from itda
curl -i http://127.0.0.1:8080/x    # 404
```

## 핵심 개념 네 가지

| 개념 | 설명 |
|---|---|
| `Task<T>` | `co_await`로 이어 쓰는 코루틴. 만들기만 해서는 실행되지 않습니다 |
| `EventLoop` | 한 스레드에서 모든 연결을 돌리는 반복문. `spawn`으로 작업을 넣고 `run`으로 돌립니다 |
| `TcpListener`, `TcpStream` | 연결을 받는 소켓과 연결된 소켓 |
| `http::serve` | 연결을 받아 요청마다 내 함수(핸들러)를 부르는 `Task` |

## 지금 할 수 있는 것과 없는 것

| 있음 | 없음 |
|---|---|
| IPv4 TCP 서버 | IPv6, 클라이언트 `connect`, UDP, Unix 소켓 |
| HTTP/1.0, 1.1 서버 (keep-alive, pipelining, chunked 요청) | HTTP/2, 스트리밍 응답, 웹소켓 |
| 읽기와 쓰기 마감 시각, 연결 수 제한 | TLS, 작업 취소, 핸들러 실행 시간 제한 |
| 단일 스레드 이벤트 루프 | 여러 스레드로 나눠 처리 |

TLS가 없으므로 인터넷에 직접 노출하지 말고 리버스 프록시 뒤에서 쓰세요.

## 요구 사항

- Linux (epoll, `accept4`, `eventfd`를 씁니다)
- C++20 컴파일러. GCC 13.3에서 확인했습니다. CI에는 clang도 있지만 아직 실행해 보지 않았습니다.
- CMake 3.22 이상 (CMake를 쓸 때)
