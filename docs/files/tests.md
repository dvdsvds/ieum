# test_main.cpp

외부 테스트 프레임워크 없이 실행합니다.

| 테스트 | 확인 내용 |
|---|---|
| `test_task` | 값 전달, 예외 전달, 동기 완료 100만 번 반복 |
| `test_echo` | 클라이언트 8개가 각각 4MiB를 주고받아 내용 일치 |
| `test_stop_with_pending_task` | 다른 스레드의 `stop()`과 대기 중 작업 해제 |
| `test_bad_address` | 잘못된 주소에서 예외 |
