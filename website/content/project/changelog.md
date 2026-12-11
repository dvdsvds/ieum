# 변경 기록
## v0.1.2 (2026-12-11)
- itda: SNI에 따라 서버 인증서를 고르는 `TlsContext::add_certificate` 추가
- itda: 클라이언트 인증서 요구 기능 추가, 핸들러에서 클라이언트 이름 확인 가능
- itda: 일반 HTTP/1.1에서 `sendfile`로 파일 전송
- itda: Nagle 알고리즘을 끄고 TLS 레코드와 파일을 패킷을 꽉 채워 전송

## v0.1.1 (2026-12-11)
- itda: HTTP/2 지원 (기본으로 켜짐)
- itda: `Group`과 Origin 검사를 갖춘 WebSocket 서버
- itda: `http::Body`로 요청 본문을 나눠 받기
- itda: IPv6 지원
- itda: 핸들러 시간 제한
- itda: `const Request &`를 받는 바인딩 핸들러의 요청 수명 문제 수정

## v0.1.0 (2026-12-10)
- 첫 릴리스. 네트워크 라이브러리 itda(TCP, HTTP, JSON, 스트리밍 응답, 파일 제공)와 Thread Pool 라이브러리 dure를 담았습니다.
