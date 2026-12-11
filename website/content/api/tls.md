# TLS
Link `ieum::itda_tls`. TLS 1.2 or newer.

## class TlsContext
| Member | Meaning |
|---|---|
| `TlsContext(chain_pem, key_pem)` | server side |
| `TlsContext(TlsContext::client, ca_file, chain_pem, key_pem)` | client side |
| `add_certificate(name, chain_pem, key_pem)` | certificate for an SNI name |
| `require_client_certificate(ca_file)` | require mutual TLS |

## class TlsStream
Same read and write contract as `TcpStream`. Call `handshake(deadline)` first.

## serve_tls
```cpp
Task<> serve_tls(EventLoop &loop, TcpListener &listener, TlsContext &context, Handler handler, Timeouts timeouts = {}, Limits limits = {});
```

## Test certificate
```sh
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes \
  -keyout key.pem -out cert.pem -days 30 -subj "/CN=localhost" \
  -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
```

## Example
```cpp
{{include https}}
```
