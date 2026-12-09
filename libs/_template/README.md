# __name__

한 줄 설명을 여기에 적으세요.

## 시작하기 (이 틀을 쓰는 사람에게)

저장소 루트에서 다음을 실행하면 이 틀이 `libs/<이름>/`으로 복사되고 이름이 바뀝니다.

```sh
python3 tools/new-lib.py <이름>        # 소문자, 숫자, 밑줄. 첫 글자는 소문자 (예: memory)
cmake -S . -B build && cmake --build build && ctest --test-dir build
```

| 하는 일 | 위치 |
|---|---|
| 공개 헤더 | `include/ieum/<이름>/*.hpp`, 통합 헤더는 `include/ieum/<이름>.hpp` |
| 구현 | `src/` |
| 테스트 | `tests/` (`<이름>_tests`로 등록됨) |
| 예제 | `examples/` |
| 문서 | `docs/` |

규칙은 컬렉션 전체가 같습니다. 라이브러리끼리는 독립적으로 빌드되어야 하고, 다른 라이브러리를 쓰려면 `ieum::<이름>`을 링크해서 의존을 드러냅니다. 공개 API는 참조와 포인터 없이 쓸 수 있게 하고, 소스를 바꾸면 `docs/`도 함께 고칩니다. 이 안내 문단은 새 README에서 지우세요.
