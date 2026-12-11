# HTTP Client
## fetch, get, post
```cpp
Task<Response> fetch(std::string method, std::string url, std::string body = {}, ClientOptions options = {});
Task<Response> get(std::string url, ClientOptions options = {});
Task<Response> post(std::string url, std::string body, ClientOptions options = {});
```
리다이렉트는 따라가지 않고 연결도 재사용하지 않습니다. 응답 본문은 최대 1 MiB이고, `https://` 주소에는 TLS 모듈이 필요합니다.

## struct ClientOptions
| 멤버 | 기본값 | 설명 |
|---|---|---|
| `timeout` | 30초 | 요청부터 응답까지 전체 시간 |
| `headers` | 없음 | 추가로 보낼 헤더 |
| `ca_file` | 비어 있음 | 신뢰할 CA 파일. 비우면 시스템 기본값 사용 |
| `certificate`, `private_key` | 비어 있음 | 클라이언트 인증서 |

## 예외
URL, 메서드, 헤더가 잘못되면 `std::invalid_argument`, 소켓 오류나 시간 초과는 `std::system_error`, 응답 형식이 잘못되면 `std::runtime_error`를 던집니다.

## 예제
```cpp
{{include client}}
```
