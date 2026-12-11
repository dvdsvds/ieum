# TLS
`ieum::itda_tls`를 링크해야 쓸 수 있습니다. TLS 1.2 이상을 지원합니다.

## class TlsContext
| 멤버 | 설명 |
|---|---|
| `TlsContext(chain_pem, key_pem)` | 서버용 |
| `TlsContext(TlsContext::client, ca_file, chain_pem, key_pem)` | 클라이언트용 |
| `add_certificate(name, chain_pem, key_pem)` | SNI 호스트 이름별 인증서 추가 |
| `require_client_certificate(ca_file)` | 클라이언트 인증서 요구 (상호 TLS) |

## class TlsStream
읽기와 쓰기는 `TcpStream`과 같은 방식입니다. 쓰기 전에 `handshake(deadline)`를 먼저 호출하세요.

## serve_tls
```cpp
Task<> serve_tls(EventLoop &loop, TcpListener &listener, TlsContext &context, Handler handler, Timeouts timeouts = {}, Limits limits = {});
```

## 테스트용 인증서 만들기
```sh
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes \
  -keyout key.pem -out cert.pem -days 30 -subj "/CN=localhost" \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
```

## 예제
```cpp
{{include https}}
```
