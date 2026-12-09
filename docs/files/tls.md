# tls.hpp / tls.cpp

OpenSSL 3으로 서버 쪽 TLS를 붙이는 선택 모듈입니다. 쓰는 방법은 [사용법 7](../usage/07-tls.md), 배경 지식과 결정 이유, 측정, 다음 단계는 [학습 10](../learn/10-tls.md)입니다. `-DITDA_TLS=ON`일 때만 빌드되고 타깃은 `itda::tls`입니다. 암호 코드는 직접 구현하지 않고 OpenSSL에 맡깁니다.

## 구성

| 이름 | 역할 |
|---|---|
| `TlsContext` | `SSL_CTX` 소유자. 인증서 체인과 개인 키(PEM 파일 경로)를 읽고, 최소 TLS 1.2, 재협상 금지, `RELEASE_BUFFERS`(유휴 연결 메모리 절약)를 설정. 실패하면 `std::runtime_error` |
| `TlsStream` | `TcpStream` 하나를 감싼 TLS 연결. `read_some`/`write_all`은 `TcpStream`과 같은 규칙(0은 상대 종료, 마감 시 `timed_out`) |
| `http::serve_tls` | `http::serve`와 같되 모든 연결이 TLS. `Timeouts::handshake`가 핸드셰이크를 제한 |

헤더는 OpenSSL 헤더를 포함하지 않습니다 (`ssl_st`, `ssl_ctx_st`만 전방 선언).

## 동작 방식

- **소켓 BIO**: OpenSSL 기본 소켓 BIO는 `write(2)`를 써서 SIGPIPE를 일으킬 수 있어, `recv`/`send(MSG_NOSIGNAL)`을 쓰는 BIO를 직접 만들었습니다 (`tls.cpp`의 `bio_*`). 소켓은 논블로킹이라 `EAGAIN`이면 재시도 표시만 남깁니다.
- **대기**: `SSL_read_ex`/`SSL_write_ex`/`SSL_accept`가 실패하면 `SSL_get_error`로 이유를 보고, `WANT_READ`는 `readable`, `WANT_WRITE`는 `writable`을 기다린 뒤 재시도합니다. `WANT_*`는 실제로 `EAGAIN`이 난 뒤에만 나오므로 edge-triggered 루프와 맞고, `TcpStream`의 `drained_` 힌트는 필요 없습니다. 오래된 edge 때문에 한 번 더 깨어나도 재시도하면 되어 안전합니다.
- **핸드셰이크 위치**: `accept` 루프가 아니라 연결별 세션 코루틴 안입니다. 느린 클라이언트가 accept를 막지 못하고 `max_connections`에는 포함됩니다.
- **종료**: 정상 상태면 소멸자에서 `SSL_shutdown`을 한 번 시도(close_notify)하고 소켓을 닫습니다. 오류가 난 연결에서는 보내지 않습니다. close_notify 없이 소켓만 닫는 상대는 `SSL_OP_IGNORE_UNEXPECTED_EOF` 덕분에 일반 EOF로 읽힙니다 (본문 잘림은 HTTP의 길이 검사가 잡음).
- **오류 처리**: 모든 TLS 실패는 `std::system_error`(`protocol_error`, `connection_reset` 등)로 던져져 세션이 조용히 연결을 닫습니다.
- **503 busy**: 연결 수 제한을 넘으면 평문 503을 보내는 대신 그냥 닫습니다 (TLS 포트에 평문을 보내면 안 되므로).

## HTTP와의 공유

연결 처리(`send`, `fill`, `exchange`, accept 루프)는 `src/http_internal.hpp`의 템플릿으로 옮겨 평문과 TLS가 같은 코드를 씁니다. 템플릿이라 평문 경로에 가상 호출이 늘지 않습니다.

## 테스트 (`tests/test_tls.cpp`)

테스트마다 자체 서명 인증서를 임시 폴더에 만들고, 스레드에서 블로킹 OpenSSL 클라이언트로 접속합니다.

- 파이프라이닝, 1바이트씩/한 번에 보내기
- 1 MiB 본문 (여러 레코드, 부분 쓰기)
- 잘못된 요청에 400, TLS 포트에 평문 접속은 닫힘, 이후에도 서버가 정상
- 핸드셰이크 타임아웃 (연결만 하고 말이 없는 클라이언트)
- 없는 인증서 파일은 `std::runtime_error`

## 코드를 고칠 때 지킬 것

| 규칙 | 이유 |
|---|---|
| 모든 `SSL_*` 호출 앞에 `ERR_clear_error()` | 오류 큐는 스레드 전역이라 찌꺼기가 `SSL_get_error`를 오염시킴 |
| `WANT_READ`/`WANT_WRITE` 뒤에는 같은 호출을 같은 인자로 재시도 | OpenSSL 규칙. 읽기가 `WANT_WRITE`를, 쓰기가 `WANT_READ`를 낼 수 있어 `next()`가 구분 없이 처리 |
| 오류가 나면 `broken_`을 세움 | 소멸자가 오류 난 연결에 close_notify를 보내지 않게 함 |
| BIO 콜백은 `EAGAIN`/`EINTR`에 `BIO_set_retry_*` 표시 | 빠뜨리면 재시도 가능한 상태가 치명적 오류가 됨 |
| `TlsStream`을 옮기지 않음 | `SSL`이 BIO를 소유하고 BIO에 fd가 들어 있음 |
| `TlsContext`에서 실패하면 `SSL_CTX_free` 후 던짐 | 생성자가 던지면 소멸자가 불리지 않음 |

## 아직 없는 것

SNI, ALPN/HTTP/2, 클라이언트 인증서(mTLS), kTLS는 다음 단계로 미뤘습니다. 클라이언트 쪽 TLS(`connect`)도 없습니다.
