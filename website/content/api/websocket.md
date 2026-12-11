# WebSocket
## class WebSocket
복사본은 같은 연결을 가리킵니다. `send`, `post`, `close`는 어느 스레드에서든 쓸 수 있습니다. `receive`는 자기 핸들러에서만 씁니다.

| 함수 | 반환 |
|---|---|
| `receive()` | `Task<std::optional<std::string>>`, 연결이 끝나면 빈 값 |
| `send(text)`, `send_binary(data)` | `Task<bool>`, 메시지를 쓴 뒤 |
| `post(text)`, `post_binary(data)` | `bool`, 큐에 넣고 바로 반환 |
| `close(code = 1000, reason)` | 종료 핸드셰이크 시작 |
| `binary()`, `is_open()`, `close_code()` | 연결 상태 |

## class Group
| 함수 | 의미 |
|---|---|
| `add(socket)`, `remove(socket)` | 구성원 변경. 끝난 연결은 알아서 빠집니다. |
| `post(text)`, `post_binary(data)` | 모두에게 보내고 보낸 수를 반환 |
| `members()`, `size()` | 현재 연결 |

## 예제
```cpp
{{include chat}}
```
## 제한
WebSocket 클라이언트, 압축, 서브프로토콜은 지원하지 않습니다.
