# 기여 안내

1. 변경 전에 이슈로 방향을 먼저 알려 주세요.
2. 일반 빌드와 sanitizer 빌드(`-DITDA_SANITIZE=ON`) 테스트를 모두 통과해야 합니다.
3. 주석은 한 줄로 쓰고, 한 줄로 쓸 수 있는 코드는 늘려 쓰지 않습니다 (`.clang-format` 참고).
4. 소스 파일을 바꾸면 `docs/files/`의 해당 문서도 함께 고칩니다.

## 처음 기여하기 좋은 작업

- IPv6 지원
- `TcpStream`의 비동기 `connect`
- 쓰기만 닫는 `TcpStream::shutdown`
- 요청 처리 시간 제한(핸들러 타임아웃)
- 스트리밍 응답
