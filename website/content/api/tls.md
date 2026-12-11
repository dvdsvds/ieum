# TLS
`ieum::itda_tls`를 링크합니다. TLS 1.2 이상을 지원합니다.

## class TlsContext
| 멤버 | 의미 |
|---|---|
| `TlsContext(chain_pem, key_pem)` | 서버용 |
| `TlsContext(TlsContext::client, ca_file, chain_pem, key_pem)` | 클라이언트용 |
| `add_certificate(name, chain_pem, key_pem)` | SNI 이름별 인증서 |
| `require_client_certificate(ca_file)` | 상호 TLS 요구 |

## class TlsStream
읽기와 쓰기 규약은 `TcpStream`과 같습니다. 먼저 `handshake(deadline)`를 호출합니다.

## serve_tls
```cpp
Task<> serve_tls(EventLoop &loop, TcpListener &listener, TlsContext &context, Handler handler, Timeouts timeouts = {}, Limits limits = {});
```

## 테스트용 인증서
```sh
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes \
  -keyout key.pem -out cert.pem -days 30 -subj "/CN=localhost" \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
```

## 예제
```cpp
{{include https}}
```
