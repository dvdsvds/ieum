# HTTP 클라이언트
## fetch, get, post
```cpp
Task<Response> fetch(std::string method, std::string url, std::string body = {}, ClientOptions options = {});
Task<Response> get(std::string url, ClientOptions options = {});
Task<Response> post(std::string url, std::string body, ClientOptions options = {});
```
클라이언트는 리다이렉트를 따라가지 않고 연결을 재사용하지 않습니다. 응답 본문은 1 MiB로 제한됩니다. `https://`에는 TLS 모듈이 필요합니다.

## struct ClientOptions
| 멤버 | 기본값 | 의미 |
|---|---|---|
| `timeout` | 30초 | 요청과 응답 전체 |
| `headers` | 없음 | 추가 헤더 |
| `ca_file` | 비어 있음 | 신뢰할 CA, 없으면 시스템 저장소 |
| `certificate`, `private_key` | 비어 있음 | 클라이언트 인증서 |

## 예외
잘못된 URL, 메서드, 헤더에는 `std::invalid_argument`, 소켓 오류와 시간 초과에는 `std::system_error`, 형식이 잘못된 응답에는 `std::runtime_error`를 던집니다.

## 예제
```cpp
{{include client}}
```
