# WebSocket
## class WebSocket
복사해도 같은 연결을 가리킵니다. `send`, `post`, `close`는 어느 스레드에서나 부를 수 있지만, `receive`는 그 연결을 맡은 핸들러에서만 불러야 합니다.

| 함수 | 반환값 |
|---|---|
| `receive()` | `Task<std::optional<std::string>>`. 연결이 끝나면 빈 값 |
| `send(text)`, `send_binary(data)` | `Task<bool>`. 전송이 끝나면 완료 |
| `post(text)`, `post_binary(data)` | `bool`. 큐에 넣고 바로 반환 |
| `close(code = 1000, reason)` | 종료 핸드셰이크 시작 |
| `binary()`, `is_open()`, `close_code()` | 연결 상태 |

## class Group
| 함수 | 설명 |
|---|---|
| `add(socket)`, `remove(socket)` | 멤버 추가·제거. 끊긴 연결은 자동으로 빠짐 |
| `post(text)`, `post_binary(data)` | 전체에 전송하고 보낸 연결 수 반환 |
| `members()`, `size()` | 현재 멤버 |

## 예제
```cpp
{{include chat}}
```
## 지원하지 않는 기능
WebSocket 클라이언트, 압축, 서브프로토콜은 지원하지 않습니다.
