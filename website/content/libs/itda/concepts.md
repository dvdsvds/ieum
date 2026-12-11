# 핵심 개념
itda로 서버를 만들 때 알아야 할 개념입니다.
## 핸들러
핸들러는 요청을 값으로 받아 응답을 반환하는 함수입니다. 아래 형태를 모두 쓸 수 있습니다.

| 형태 | 용도 |
|---|---|
| `Response f()` | 요청 내용이 필요 없을 때 |
| `Response f(Request)` | 요청을 읽을 때 |
| `Async<Response> f(Request)` | 안에서 `co_await`할 때 |
| `f(Request, values...)` 또는 `f(values...)` | 라우트를 등록하면서 상태를 넘길 때 |
| `f(EventLoop &, Request)` | 이벤트 루프에 접근해야 할 때 |
| `Async<Response> f(Request, http::Body)` | 요청 본문을 나눠 받을 때 |

## Async
`itda::Async<T>`는 `T`를 반환하는 지연(lazy) 코루틴입니다. 호출만 해서는 실행되지 않고, `co_await`하거나 `EventLoop::spawn`, `block_on`에 넘겨야 실행됩니다.
```cpp
{{include async}}
```

## 이벤트 루프
`EventLoop`는 스레드 하나에서 돌아갑니다. 코루틴이 기다리는 동안 루프는 다른 연결을 처리합니다. 그래서 동기 DB 쿼리나 `std::this_thread::sleep_for` 같은 블로킹 호출을 하면 같은 루프의 연결이 전부 멈춥니다. 이런 작업은 [`itda::offload`](@libs/itda/runtime#template-itda-offload)로 스레드 풀에 넘기세요.

## 오류 처리
| 상황 | 결과 |
|---|---|
| 핸들러가 `http::Error`를 던짐 | 해당 상태 코드와 `{"error": message}`로 응답 |
| `json()`, `param_int()`, `query_int()`에 잘못된 값 | 400으로 응답 |
| spawn한 작업에서 예외를 처리하지 않음 | 표준 오류에 출력하고 그 작업만 종료 |
