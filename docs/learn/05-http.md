# 5. HTTP/1.1

## 메시지 형식

```
POST /items HTTP/1.1\r\n
Host: example.com\r\n
Content-Length: 5\r\n
\r\n
hello
```

요청 줄(메서드, 대상, 버전), 헤더들, 빈 줄, 본문 순서입니다. 응답은 첫 줄이 상태 줄(`HTTP/1.1 200 OK`)입니다.

## 본문의 끝을 아는 방법

TCP에는 경계가 없으므로 `Content-Length` 또는 `Transfer-Encoding: chunked`로 알려야 합니다.

`chunked`는 본문을 "크기(16진수)\r\n데이터\r\n" 조각으로 보내고 크기 0으로 끝냅니다. 길이를 미리 모를 때 쓰며, 끝에 트레일러 헤더가 붙을 수 있습니다.

```
5\r\nhello\r\n6\r\n world\r\n0\r\n\r\n
```

두 방식이 함께 오면 서버와 프록시가 경계를 다르게 해석할 수 있어(request smuggling) itda는 400으로 거절합니다.

## 연결 재사용

| 개념 | 설명 |
|---|---|
| keep-alive | 한 연결로 여러 요청. 1.1은 기본, 1.0은 명시해야 함 |
| pipelining | 응답을 기다리지 않고 연달아 보냄. 응답 순서는 요청 순서 |
| `Expect: 100-continue` | 본문을 보내기 전에 서버의 허락을 기다림 |
| `HEAD` | 헤더는 `GET`과 같고 본문은 없음 |

## 상태 코드

2xx 성공, 3xx 이동, 4xx 클라이언트 잘못, 5xx 서버 잘못입니다.

## 확인 질문

1. `session`의 `buffer`가 반복문 밖에 있는 이유는 무엇일까요?
2. `HEAD` 응답의 `Content-Length`는 왜 0이 아닐까요?
3. `Content-Length`와 `Transfer-Encoding`이 함께 오면 왜 위험할까요?

참고: [RFC 9110 (의미)](https://www.rfc-editor.org/rfc/rfc9110), [RFC 9112 (HTTP/1.1 문법)](https://www.rfc-editor.org/rfc/rfc9112)
