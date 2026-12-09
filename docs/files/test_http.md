# test_http.cpp

| 테스트 | 확인 내용 |
|---|---|
| `test_parser` | 정상 요청, keep-alive 규칙, 잘못된 입력별 상태 코드 |
| `test_parser_mutations` | 무작위로 훼손한 입력 10만 개에서 비정상 종료가 없는지 확인 |
| `test_server` | pipelining, 1바이트씩 전송, `HEAD`, 400/431/500, 헤더 주입 차단, 본문이 끊긴 요청 |
| `test_timeouts` | 유휴 연결, 느리게 보내는 헤더와 본문이 닫히고 정상 요청은 처리되는지 확인 |
