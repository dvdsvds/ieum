# 기여하기
1. 코드를 고치기 전에 이슈를 열어 방향을 먼저 논의해 주세요.
2. 일반 빌드와 새니타이저 빌드(`-DIEUM_SANITIZE=ON`)에서 모두 테스트가 통과해야 합니다.
3. 주석은 한 줄로 쓰고, 코드 스타일은 `.clang-format`을 따릅니다.
4. 공개 API를 바꿨다면 해당 라이브러리의 README와 `docs/`도 함께 고칩니다.
5. 새 라이브러리는 `python3 tools/new-lib.py <name>`으로 만듭니다.

## 빌드와 테스트
```sh
cmake -S . -B build -G Ninja
cmake --build build
ctest --test-dir build --output-on-failure
```
[이슈 열기](https://github.com/dvdsvds/ieum/issues)
