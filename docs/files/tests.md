# test_main.cpp

외부 테스트 프레임워크 없이 실행합니다.

| 테스트 | 확인 내용 |
|---|---|
| `test_task` | 값 전달, 예외 전달, 동기 완료 100만 번 반복 |
| `test_echo` | 클라이언트 8개가 각각 4MiB를 주고받아 내용 일치 |
| `test_eof_after_data` | 데이터 직후 종료 신호를 보내는 연결 100개가 모두 EOF를 받는지 (종료 신호 유실 회귀) |
| `test_no_spin_after_peer_shutdown` | 상대가 쓰기를 닫고 읽지 않을 때 루프가 CPU를 쓰며 헛돌지 않는지 |
| `test_stop_with_pending_task` | 다른 스레드의 `stop()`과 대기 중 작업 해제 |
| `test_bad_address` | 잘못된 주소에서 예외 |
| `test_timeout` | 읽기 타임아웃 2회와 쓰기 타임아웃 |
| `test_sleep` | `sleep_for`가 지정 시간만큼 기다리고 루프가 그동안 끝나지 않는지 |
