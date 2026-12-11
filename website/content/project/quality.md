# 성능과 테스트
## 성능
HTTP/1.1, 서버 스레드 1개, 연결 64개로 2026-12-10에 측정했습니다.

| 서버 | 초당 요청 | p99 (ms) |
|---|---|---|
| itda | 106,780 | 0.75 |
| Rust hyper | 104,639 | 0.74 |
| Drogon | 88,588 | 1.39 |
| Boost.Beast | 69,916 | 1.21 |
| Go net/http | 45,712 | 2.91 |

6 vCPU 가상 머신에서 루프백으로 비교한 값이며 실제 네트워크 성능이 아닙니다. itda는 라우터 없이 핸들러를 직접 써서 측정했습니다. [측정 방법과 전체 결과](https://github.com/dvdsvds/ieum/blob/main/libs/itda/docs/benchmarks/README.md)

## 퍼징
| 항목 | 값 |
|---|---|
| 퍼징 대상 | 11개 |
| 대상별 실행 시간 | 1시간 |
| 라인 커버리지 | 92% |

파서, 서버 연결 전체, TLS, 클라이언트, 멀티스레드 WebSocket 경로를 AddressSanitizer, UBSan, ThreadSanitizer 아래에서 libFuzzer로 퍼징하고, CI에서도 짧게 돌립니다. 퍼징으로 라이브러리 버그 1건을 찾아 고쳤습니다. [대상, 결과, 다루지 않는 부분](https://github.com/dvdsvds/ieum/blob/main/libs/itda/docs/testing/fuzzing.md)
