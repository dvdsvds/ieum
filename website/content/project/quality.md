# 성능과 테스트
## itda 성능
2026-12-10에 HTTP/1.1, 서버 스레드 1개, 동시 연결 64개 조건으로 측정했습니다.

| 서버 | 초당 요청 | p99 (ms) |
|---|---|---|
| itda | 106,780 | 0.75 |
| Rust hyper | 104,639 | 0.74 |
| Drogon | 88,588 | 1.39 |
| Boost.Beast | 69,916 | 1.21 |
| Go net/http | 45,712 | 2.91 |

6 vCPU 가상 머신의 루프백 환경에서 비교한 값이라 실제 네트워크 성능과는 다릅니다. itda는 라우터를 거치지 않고 핸들러를 직접 연결해 측정했습니다. [측정 방법과 전체 결과](https://github.com/dvdsvds/ieum/blob/main/libs/itda/docs/benchmarks/README.md)

## itda 퍼징
| 항목 | 값 |
|---|---|
| 퍼징 대상 | 11개 |
| 대상별 실행 시간 | 1시간 |
| 라인 커버리지 | 92% |

파서, 서버 연결 전체, TLS, 클라이언트, 멀티스레드 WebSocket 경로를 AddressSanitizer, UBSan, ThreadSanitizer 아래에서 libFuzzer로 퍼징합니다. CI에서도 짧게 돌리며, 지금까지 라이브러리 버그 1건을 찾아 고쳤습니다. [대상, 결과, 다루지 않는 부분](https://github.com/dvdsvds/ieum/blob/main/libs/itda/docs/testing/fuzzing.md)
