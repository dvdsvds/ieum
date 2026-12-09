# test_http.cpp

| 테스트 | 확인 내용 |
|---|---|
| `test_parser` | 정상 요청, keep-alive 규칙, 잘못된 입력별 상태 코드 |
| `test_parser_mutations` | 무작위로 훼손한 입력 10만 개에서 비정상 종료가 없는지 확인 |
| `test_server` | pipelining, 1바이트씩 전송, `HEAD`, 400/431/500, 헤더 주입 차단, 본문이 끊긴 요청 |
| `test_chunked_decoder` | 임의로 나눠 공급한 chunk 3,000개 조합의 복원 일치, 잘못된 입력별 상태 코드, 미완성은 오류가 아님 |
| `test_chunked_decoder_mutations` | 훼손한 chunk 인코딩 2만 개에서 비정상 종료나 본문 상한 초과가 없는지 |
| `test_chunked_server` | 1바이트씩 전송, 확장과 트레일러, pipelining, 400/413/501, 잘린 본문 |
| `test_destroy_loop_with_waiting_sessions` | 대기 중인 연결이 남은 채 루프를 소멸해도 해제된 메모리를 읽지 않는지 (sanitizer 회귀) |
| `test_connection_limit` | 제한을 넘은 연결은 503, 자리가 나면 다시 받음 |
| `test_accept_recovers_from_fd_exhaustion` | fd를 고갈시켜도 서버가 살아 있고 이후 연결을 처리하는지 (클라이언트는 `fork`한 별도 프로세스) |
| `test_timeouts` | 유휴 연결, 느리게 보내는 헤더와 본문이 닫히고 정상 요청은 처리되는지 확인 |
