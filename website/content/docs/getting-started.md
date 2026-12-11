# 시작하기
IEUM은 Linux용 C++20 라이브러리 모음입니다. `itda`는 네트워크를, `dure`는 스레드 풀을 담당합니다. 둘 중 하나만 링크해서 쓸 수 있습니다.

## 요구 사항
| 항목 | 내용 |
|---|---|
| 플랫폼 | Linux. `itda`는 epoll 위에 만들어졌습니다. |
| 컴파일러 | C++20. GCC 13.3, clang 18.1.3에서 확인했습니다. |
| CMake | 3.22 이상 (3.28에서 확인) |
| OpenSSL | 3.0 이상, TLS 모듈에서만 필요 |

## 다음 단계
1. CMake 프로젝트에 [IEUM을 설치](@docs/installation)합니다.
2. [첫 서버를 실행](@docs/quick-start)합니다.
3. 기다리는 핸들러를 작성하기 전에 [핵심 개념](@docs/core-concepts)을 읽습니다.
