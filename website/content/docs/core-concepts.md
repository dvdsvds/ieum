# 핵심 개념
## 핸들러
핸들러는 요청을 값으로 받아 응답을 반환하는 함수입니다. 다음 형태를 받습니다.

| 형태 | 사용하는 경우 |
|---|---|
| `Response f()` | 요청 내용이 필요 없을 때 |
| `Response f(Request)` | 요청을 읽을 때 |
| `Async<Response> f(Request)` | `co_await`할 때 |
| `f(Request, values...)` 또는 `f(values...)` | 등록할 때 상태를 넘길 때 |
| `f(EventLoop &, Request)` | 이벤트 루프가 필요할 때 |
| `Async<Response> f(Request, http::Body)` | 본문을 나눠서 읽을 때 |

## Async
`itda::Async<T>`는 `T`를 반환하는 지연 실행 코루틴입니다. 함수를 호출하는 것만으로는 실행되지 않습니다. `co_await`, `EventLoop::spawn`, `block_on`이 실행합니다.
```cpp
{{include async}}
```

## 이벤트 루프
`EventLoop` 하나는 스레드 하나에서 실행됩니다. 코루틴이 기다리는 동안 루프는 다른 작업을 실행합니다. 동기 데이터베이스 쿼리나 `std::this_thread::sleep_for` 같은 블로킹 호출은 그 루프의 모든 연결을 멈춥니다. 이런 작업은 [`itda::offload`](@api/dure)로 스레드 풀에 넘깁니다.

## 오류
| 상황 | 결과 |
|---|---|
| 핸들러가 `http::Error`를 던짐 | 그 상태 코드와 `{"error": message}` |
| `json()`, `param_int()`, `query_int()`에 잘못된 입력 | 400 |
| spawn한 작업에서 예외가 빠져나감 | 표준 오류에 출력되고 그 작업만 끝남 |
