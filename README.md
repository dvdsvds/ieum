# itda

**ieum-net** 프로젝트의 C++20 코루틴 기반 네트워크 라이브러리입니다 (Linux, epoll). 초기 개발 단계이며 API는 바뀔 수 있습니다. 이름은 "잇다(연결하다)"에서 왔습니다.

```cpp
itda::Task<> session(itda::TcpStream stream) {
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
./build/echo_server        # 127.0.0.1:9000
./build/http_server        # http://127.0.0.1:8080
./build/http_router        # http://127.0.0.1:8081 (라우팅, 제한, Ctrl-C 종료)
./build/tcp_line_server    # 127.0.0.1:9001 (마감 시각, 줄 단위)
./build/https_server cert.pem key.pem   # https://127.0.0.1:8443 (-DITDA_TLS=ON 필요)
```

내 프로젝트에서 쓰는 방법은 [사용법](docs/usage/README.md)에 있습니다 (CMake `add_subdirectory` 또는 `g++`로 소스 직접 컴파일).

## 로드맵

- [x] `Task` 코루틴, epoll 이벤트 루프, TCP 서버
- [x] HTTP/1.1 서버 (keep-alive, pipelining, chunked 요청)
- [x] 벤치마크 ([방법과 결과](docs/benchmarks/README.md))
- [x] TLS 서버 (OpenSSL, 선택 모듈 `-DITDA_TLS=ON`)
- [ ] TLS 확장: SNI, ALPN, 클라이언트 인증서, kTLS
- [ ] HTTP/2, io_uring
- [ ] 백엔드 라이브러리, 백엔드 플랫폼

## 현재 한계

- IPv4 서버만 지원 (클라이언트 `connect` 없음)
- 작업 취소 없음, 핸들러 실행 시간은 제한하지 않음
- 단일 스레드
- 핸들러 실행 시간 제한이 없으므로 인터넷에 직접 노출하지 말 것 (리버스 프록시 뒤에서 사용). TLS는 선택 모듈이며 SNI, ALPN, 클라이언트 인증서는 아직 없음
- 스트리밍 응답 미지원 (응답은 한 번에 메모리에 만들어 보냄)
- 오류 응답 직후 연결을 닫아, 큰 본문을 보내던 클라이언트는 응답을 못 받을 수 있음
- 데이터가 계속 준비된 연결은 다른 작업에 실행 기회를 넘기지 않음
- GCC 13.3에서만 확인함 (CI에 clang이 있으나 아직 실행해 보지 않음)

## 문서

사용법: [docs/usage](docs/usage/README.md) · 학습 문서: [docs/learn](docs/learn/README.md) · 파일별 설명: [docs/files](docs/files/README.md) · 기여 방법: [CONTRIBUTING.md](CONTRIBUTING.md) · 라이선스: [MIT](LICENSE)
