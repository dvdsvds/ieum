# itda 학습 문서

itda의 코드를 이해하는 데 필요한 지식을 순서대로 정리했습니다. 위에서부터 읽으세요.

| 순서 | 문서 | 이해하게 되는 코드 |
|---|---|---|
| 1 | [C++ 기초](01-cpp.md) | 전체 |
| 2 | [코루틴](02-coroutines.md) | `task.hpp` |
| 3 | [소켓과 TCP](03-sockets-tcp.md) | `tcp.cpp` |
| 4 | [epoll과 이벤트 루프](04-epoll-event-loop.md) | `event_loop.cpp` |
| 5 | [HTTP/1.1](05-http.md) | `http.cpp` |
| 6 | [보안과 타임아웃](06-security.md) | `http.cpp`, `Deadline` |
| 7 | [빌드와 테스트](07-build-test.md) | `CMakeLists.txt`, `tests/` |
| 8 | [벤치마크](08-benchmarking.md) | `docs/benchmarks/` |
| 9 | [요청 하나의 전체 흐름](09-walkthrough.md) | 전체 연결 |
| - | [용어집](glossary.md) | |

## 읽는 방법

1. 문서를 읽고 마지막의 **확인 질문**에 답해 봅니다.
2. 해당 소스 파일을 열어 [파일별 설명](../files/README.md)과 함께 봅니다.
3. 코드를 조금 바꾸고 테스트가 어떻게 실패하는지 확인합니다.
