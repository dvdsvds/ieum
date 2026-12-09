# ieum-net

C++20 코루틴 기반 네트워크 라이브러리 (Linux, epoll). 초기 개발 단계이며 API는 바뀔 수 있습니다.

```cpp
ieum::Task<> session(ieum::TcpStream stream) {
    std::array<std::byte, 4096> buffer;
    while (auto n = co_await stream.read_some(buffer)) co_await stream.write_all(std::span(buffer).first(n));
}
```

전체 예제: [examples/echo_server.cpp](examples/echo_server.cpp)

## 빌드

GCC 13, CMake 3.28, Ubuntu 24.04에서 확인했습니다.

```sh
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build
ctest --test-dir build --output-on-failure
./build/echo_server   # 127.0.0.1:9000
./build/http_server   # http://127.0.0.1:8080
```

## 로드맵

- [x] `Task` 코루틴, epoll 이벤트 루프, TCP 서버
- [x] HTTP/1.1 서버 (chunked 요청 제외)
- [ ] 벤치마크 ([계획](docs/benchmarks/README.md))
- [ ] TLS, HTTP/2, io_uring
- [ ] 백엔드 라이브러리, 백엔드 플랫폼

## 현재 한계

- IPv4 서버만 지원 (클라이언트 `connect` 없음)
- 타임아웃, 작업 취소 없음
- 단일 스레드
- 타임아웃이 없어 느린 연결 공격(slowloris)에 취약하므로 인터넷에 직접 노출하지 말 것
- HTTP chunked 요청과 스트리밍 응답 미지원
- 오류 응답 직후 연결을 닫아, 큰 본문을 보내던 클라이언트는 응답을 못 받을 수 있음
- 데이터가 계속 준비된 연결은 다른 작업에 실행 기회를 넘기지 않음
- `accept` 오류(파일 디스크립터 고갈 등)가 나면 해당 accept 작업이 종료됨

## 문서

파일별 설명: [docs/files](docs/files/README.md) · 기여 방법: [CONTRIBUTING.md](CONTRIBUTING.md) · 라이선스: [MIT](LICENSE)
