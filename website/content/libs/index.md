# 라이브러리
IEUM 패키지에 들어 있는 라이브러리입니다. 라이브러리마다 따로 빌드되므로 필요한 것만 링크하세요.

| 라이브러리 | 하는 일 | 타깃 | 헤더 |
|---|---|---|---|
| [itda](@libs/itda/index) | 코루틴 기반 네트워크. HTTP 서버와 클라이언트, WebSocket, TCP, TLS, JSON | `ieum::itda` | `<ieum/itda.hpp>` |
| [dure](@libs/dure/index) | 고정 크기 Thread Pool | `ieum::dure` | `<ieum/dure.hpp>` |

라이브러리를 새로 만드는 방법은 [기여하기](@project/contributing#새-라이브러리-만들기)에 있습니다.
