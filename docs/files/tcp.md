# tcp.hpp / tcp.cpp

- `TcpListener`: IPv4 주소에서 대기하고 `accept()`로 `TcpStream`을 만듭니다. 포트 0은 빈 포트를 고릅니다.
- `TcpStream::read_some`: 받은 바이트 수를 반환하며 0은 상대가 연결을 닫았다는 뜻입니다.
- `TcpStream::write_all`: 전부 보낼 때까지 반복합니다.
- `TcpStream::send_now`: 기다리지 않고 한 번만 보내며 오류는 무시합니다(503 같은 마지막 응답용).
- `TcpListener::accept`: 연결 하나에 한정된 오류(`ECONNABORTED`, `EPROTO` 등)는 다시 시도하고, fd 고갈 같은 오류는 예외로 던집니다.

두 함수는 선택적으로 마감 시각(`Deadline`)을 받으며, 기다리는 중에 지나면 `std::errc::timed_out`을 던집니다.

쓰기는 먼저 시도하고 `EAGAIN`일 때만 기다립니다. 읽기는 직전 `recv`가 버퍼를 다 채우지 못했으면(소켓이 비었을 가능성이 높음) `recv` 없이 먼저 기다립니다. 이벤트 루프가 edge-triggered라 이 힌트가 안전하려면 "준비됨" 표시와 상대 종료 표시를 유지해야 합니다([event_loop.md](event_loop.md)). 오류는 `std::system_error`로 던집니다. `MSG_NOSIGNAL`로 `SIGPIPE`를 막습니다. 작업이 대기 중인 객체는 이동하거나 소멸시키면 안 됩니다.
