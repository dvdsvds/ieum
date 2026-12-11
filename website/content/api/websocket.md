# WebSocket
## class WebSocket
Copies refer to the same connection. `send`, `post` and `close` work from any thread. `receive` is for its own handler.

| Function | Returns |
|---|---|
| `receive()` | `Task<std::optional<std::string>>`, empty when the connection ended |
| `send(text)`, `send_binary(data)` | `Task<bool>`, after the message is written |
| `post(text)`, `post_binary(data)` | `bool`, queues and returns at once |
| `close(code = 1000, reason)` | starts the closing handshake |
| `binary()`, `is_open()`, `close_code()` | state of the connection |

## class Group
| Function | Meaning |
|---|---|
| `add(socket)`, `remove(socket)` | change membership. Ended connections leave by themselves. |
| `post(text)`, `post_binary(data)` | send to all, returns the count |
| `members()`, `size()` | current connections |

## Example
```cpp
{{include chat}}
```
## Limits
There is no WebSocket client, compression or subprotocol support.
