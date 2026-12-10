# dure 문서

사용법과 동작은 [dure README](../README.md)에 있습니다.

## 파일

| 파일 | 내용 |
|---|---|
| `include/ieum/dure/pool.hpp`, `src/pool.cpp` | `Pool`. 대기열(`Queue`)은 핸들과 작업 스레드가 함께 소유합니다. 그래서 마지막 핸들이 작업 안에서 사라져도 스레드가 해제된 메모리를 읽지 않습니다. |
| `include/ieum/dure/itda.hpp` | `run`. 결과를 힙의 상태 객체에 저장하고 `itda::suspend_until`로 기다립니다. |
| `tests/test_pool.cpp` | 결과, 이동 전용 작업, 예외, 작업 안에서의 `post`, 종료 시 대기 작업 처리 |
| `tests/test_itda.cpp` | 작업 스레드와 루프 스레드, 예외, 대기 중 다른 코루틴 실행, 작업 중 루프 소멸 |
| `examples/offload.cpp` | HTTP 서버에서 블로킹 작업 분리 |
