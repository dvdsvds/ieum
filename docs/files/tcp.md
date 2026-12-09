# tcp.hpp / tcp.cpp

- `TcpListener`: IPv4 주소에서 대기하고 `accept()`로 `TcpStream`을 만듭니다. 포트 0은 빈 포트를 고릅니다.
- `TcpStream::read_some`: 받은 바이트 수를 반환하며 0은 상대가 연결을 닫았다는 뜻입니다.
- `TcpStream::write_all`: 전부 보낼 때까지 반복합니다.

I/O를 먼저 시도하고 `EAGAIN`일 때만 이벤트 루프에서 기다립니다. 오류는 `std::system_error`로 던집니다. `MSG_NOSIGNAL`로 `SIGPIPE`를 막습니다. 작업이 대기 중인 객체는 이동하거나 소멸시키면 안 됩니다.
