# 7. 빌드와 테스트

## 컴파일 과정

전처리(`#include`) → 컴파일(`.cpp`별 목적 파일) → 링크(라이브러리와 실행 파일)입니다. 헤더에는 선언, `.cpp`에는 정의를 둡니다. 템플릿(`Task<T>`)은 정의도 헤더에 있어야 합니다.

## CMake

| 구문 | 의미 |
|---|---|
| `add_library`, `add_executable` | 만들 대상 |
| `target_link_libraries` | 대상 간 의존 |
| `PUBLIC` / `PRIVATE` | 사용하는 쪽에 전파 / 전파하지 않음 |
| `PROJECT_IS_TOP_LEVEL` | 남의 프로젝트에 포함될 때 테스트 제외 |

| 빌드 종류 | 용도 |
|---|---|
| `-DCMAKE_BUILD_TYPE=Release` | 최적화, 성능 측정 |
| `-DITDA_SANITIZE=ON` | AddressSanitizer(잘못된 메모리 접근, 누수), UBSan(정의되지 않은 동작) |

## 테스트

`CHECK`가 실패하면 파일과 줄을 출력하고 종료합니다. 포트 0을 써서 빈 포트를 받으므로 다른 프로그램과 부딪히지 않습니다. 파서는 무작위로 훼손한 입력으로도 시험합니다.

```sh
ctest --test-dir build --output-on-failure
```

## 확인 질문

1. sanitizer 빌드로 성능을 재면 왜 안 될까요?
