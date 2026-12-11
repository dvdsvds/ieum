# 예제
저장소의 [`libs/itda/examples`](https://github.com/dvdsvds/ieum/tree/main/libs/itda/examples)에 있는 예제입니다. IEUM을 최상위 프로젝트로 빌드하면 예제 실행 파일이 `build/` 바로 아래에 생깁니다.

| 실행 파일 | 포트 | 내용 |
|---|---|---|
| `echo_server` | 9000 | TCP echo |
| `tcp_line_server` | 9001 | 줄 단위 처리, 마감 시각 |
| `http_server` | 8080 | `http::run` |
| `http_router` | 8081 | 라우팅, 제한 |
| `http_run_async` | 8082 | 코루틴 핸들러 |
| `http_json` | 8083 | JSON, 스레드 2개 |
| `http_files public` | 8084 | 스트리밍, 파일 제공 |
| `offload` | 8085 | Thread Pool에 작업 넘기기 |
| `websocket_chat` | 8086 | WebSocket 에코, 채팅 |
| `http_client <URL>` | | HTTP Client |
| `https_server cert.pem key.pem` | 8443 | HTTPS (`ITDA_TLS=ON`) |

## 라우터
```cpp
{{include router}}
```
## JSON
```cpp
{{include json}}
```
## WebSocket 채팅
```cpp
{{include chat}}
```
## TCP 줄 단위 서버
```cpp
{{include tcp}}
```
## HTTPS 서버
```cpp
{{include https}}
```
## HTTP 클라이언트
```cpp
{{include client}}
```
