# 1. C++ 기초

## RAII: 자원은 객체가 소유한다

생성자에서 자원을 얻고 소멸자에서 반납합니다. 예외가 나도 소멸자는 실행되므로 누수가 없습니다. `TcpStream`은 파일 디스크립터를, `Task`는 코루틴 프레임을 소유합니다.

```cpp
~TcpStream() { close(); }
```

## 이동(move)과 복사 금지

파일 디스크립터를 두 객체가 가지면 두 번 닫게 됩니다. 그래서 복사는 막고 이동만 허용합니다. `std::exchange`는 값을 꺼내면서 원본을 비웁니다.

```cpp
TcpStream(TcpStream &&other) noexcept : loop_(other.loop_), fd_(std::exchange(other.fd_, -1)) {}
```

## 소유하지 않는 뷰

| 타입 | 의미 | 주의 |
|---|---|---|
| `std::string_view` | 문자열의 일부를 가리킴 | 원본이 바뀌거나 사라지면 무효 |
| `std::span<T>` | 연속 메모리를 가리킴 | 위와 같음 |

`parse_head`는 `string_view`로 잘라 가며 읽고, `Request`에 저장할 때만 `std::string`으로 복사합니다. `session`의 버퍼는 곧 지워지기 때문입니다.

## 그 밖에 자주 나오는 문법

| 문법 | 뜻 |
|---|---|
| `std::optional<T>` | 값이 있거나 없음 |
| `std::byte` | 문자가 아닌 순수한 바이트 |
| `noexcept` | 예외를 던지지 않겠다는 약속 |
| `[[nodiscard]]` | 반환값을 버리면 경고 |
| `[[noreturn]]` | 호출하면 돌아오지 않음 |
| `.status = 404` | 지정 초기화(designated initializer, C++20) |
| `::close(fd)` | 전역 이름공간의 함수(OS API)를 명시 |
| `std::shared_ptr` | 마지막 사용자가 사라질 때 해제 |
| `std::function` | 호출 가능한 것을 담는 타입 |

## 확인 질문

1. `TcpStream`의 복사를 허용하면 어떤 버그가 생길까요?
2. `session`이 `handler`를 `shared_ptr`로 받는 이유는 무엇일까요?
