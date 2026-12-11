# 기여 안내

1. 변경 전에 이슈로 방향을 먼저 알려 주세요.
2. 일반 빌드와 sanitizer 빌드(`-DIEUM_SANITIZE=ON`) 테스트를 모두 통과해야 합니다.
3. 주석은 한 줄로 쓰고, 한 줄로 쓸 수 있는 코드는 늘려 쓰지 않습니다 (`.clang-format` 참고).
4. 공개 API를 바꾸면 그 라이브러리의 README와 `docs/`의 사용법도 함께 고칩니다.
5. 새 라이브러리는 `python3 tools/new-lib.py <이름>`으로 시작합니다 ([libs/_template/README.md](libs/_template/README.md)). 라이브러리는 서로 독립적으로 빌드되어야 하고, 다른 라이브러리를 쓰면 `ieum::<이름>`을 링크해 의존을 드러냅니다.

## 처음 기여하기 좋은 작업

- 쓰기만 닫는 `TcpStream::shutdown`
- 파일 서빙의 `Range` 요청과 `ETag`, `Last-Modified`
- HTTP 클라이언트의 연결 재사용과 리다이렉트
- 목록은 [제한 사항](libs/itda/README.md#제한-사항)에 있습니다.
