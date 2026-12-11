# 변경 기록
## v0.1.2 (2026-12-11)
- `TlsContext::add_certificate`로 SNI에 따라 서버 인증서를 고릅니다.
- 클라이언트 인증서를 요구하고 핸들러에 클라이언트 이름을 넘깁니다.
- 일반 HTTP/1.1에서는 `sendfile`로 파일을 보냅니다.
- Nagle 알고리즘을 끄고 TLS 레코드와 파일을 꽉 찬 패킷으로 보냅니다.

## v0.1.1 (2026-12-11)
- HTTP/2, 기본으로 켜짐.
- `Group`과 Origin 검사를 갖춘 WebSocket 서버.
- `http::Body`로 요청 본문을 나눠 받기.
- IPv6.
- 핸들러 시간 제한.
- `const Request &`를 받는 바인딩 핸들러에서 요청 수명 문제 수정.

## v0.1.0 (2026-12-10)
- 첫 릴리스: `itda`(TCP, HTTP, JSON, 스트리밍 응답, 파일 제공)와 `dure` 스레드 풀.
