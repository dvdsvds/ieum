# 기여하기
1. 코드를 고치기 전에 이슈를 열어 방향을 먼저 논의해 주세요.
2. 일반 빌드와 새니타이저 빌드(`-DIEUM_SANITIZE=ON`)에서 모두 테스트가 통과해야 합니다.
3. 주석은 한 줄로 쓰고, 코드 스타일은 `.clang-format`을 따릅니다.
4. 공개 API를 바꿨다면 해당 라이브러리의 README와 `docs/`도 함께 고칩니다.

## 빌드와 테스트
```sh
cmake -S . -B build -G Ninja
cmake --build build
ctest --test-dir build --output-on-failure
```

## 새 라이브러리 만들기
저장소 루트에서 아래 명령을 실행하면 `libs/_template`이 `libs/<이름>/`으로 복사되고 이름이 바뀝니다. 이름은 소문자, 숫자, 밑줄만 쓰고 소문자로 시작합니다.
```sh
python3 tools/new-lib.py <이름>
cmake -S . -B build && cmake --build build && ctest --test-dir build
```
| 넣을 것 | 위치 |
|---|---|
| 공개 헤더 | `include/ieum/<이름>/*.hpp`, 통합 헤더는 `include/ieum/<이름>.hpp` |
| 구현 | `src/` |
| 테스트 | `tests/` |
| 예제 | `examples/` |
| 문서 | `docs/` |

새 라이브러리는 CMake 타깃 `ieum::<이름>`, 빌드 옵션 `IEUM_BUILD_<이름>`, 통합 헤더 `<ieum/ieum.hpp>`에 자동으로 들어갑니다.

[이슈 열기](https://github.com/dvdsvds/ieum/issues)
