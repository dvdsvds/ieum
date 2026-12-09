# 9. 요청 하나의 전체 흐름

`examples/http_server.cpp`를 실행하고 `curl http://127.0.0.1:8080/`을 보낼 때입니다.

1. `main`이 `EventLoop`와 `TcpListener`를 만듭니다.
2. `spawn(http::serve(...))`가 실행되어 `accept()`에서 `EAGAIN`을 만나 멈춥니다.
3. `loop.run()`이 `epoll_wait`에서 기다립니다.
4. 연결이 오면 대기 소켓이 읽기 가능해지고 `serve`가 재개됩니다.
5. `serve`가 `session`을 `spawn`하고 다시 `accept`를 기다립니다.
6. `exchange`가 `fill` → `read_some`으로 요청을 모읍니다.
7. `parse_head`가 해석하고, 필요하면 본문을 마저 읽습니다.
8. `handler`가 `Response`를 만듭니다.
9. `valid` 확인 후 `serialize` → `write_all`로 보냅니다.
10. keep-alive면 6번으로 돌아가고, 상대가 닫으면 `session`이 끝나며 `TcpStream`이 소켓을 닫습니다.

## 호출 계층

```
Detached → session → exchange → fill → read_some → IoAwaiter
```

가장 안쪽이 멈추면 전체가 멈추고 제어는 이벤트 루프로 돌아갑니다. 이벤트가 오면 가장 안쪽부터 재개됩니다.

## 직접 해보기

1. `/time` 경로를 추가해 현재 시각을 돌려줍니다.
2. `idle` 타임아웃을 1초로 줄이고 `nc 127.0.0.1 8080`으로 확인합니다.
3. `strace -f ./build/http_server`로 시스템 호출 순서를 관찰합니다(`strace` 설치 필요).
