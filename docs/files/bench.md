# bench/

| 파일 | 내용 |
|---|---|
| `run.py` | 전체 빌드, 측정, `docs/benchmarks/results.md` 생성 |
| `CMakeLists.txt` | C++ 서버 5개 빌드 |
| `cpp/itda_http.cpp`, `cpp/itda_echo.cpp` | itda 서버 |
| `cpp/beast_http.cpp` | Boost.Beast 코루틴 HTTP 서버 |
| `cpp/asio_echo.cpp` | Boost.Asio 코루틴 echo 서버 |
| `cpp/drogon_http.cpp` | Drogon HTTP 서버 |
| `go/http/main.go`, `go/echo/main.go` | Go 표준 라이브러리 서버 |
| `go/load/main.go` | echo 부하 생성기 (closed-loop) |
| `rust/src/bin/hyper_http.rs` | hyper HTTP 서버 |
| `rust/src/bin/tokio_echo.rs` | tokio echo 서버 |
| `rust/Cargo.toml`, `Cargo.lock` | Rust 의존성 고정 (Cargo 1.75 호환) |

## `run.py` 옵션

`--seconds`, `--warmup`, `--repeats`, `--connections`, `--build-dir`, `--out`, `--resume`(중단된 측정 이어서 실행), `--report`(원본 JSON에서 결과 문서만 생성)
