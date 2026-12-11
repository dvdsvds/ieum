# 문제 해결
## 함수를 불렀는데 아무 일도 안 일어남
코루틴은 `co_await`해야 실행됩니다. 반환값을 버리면 컴파일러가 경고를 띄웁니다.
```cpp
stream.write_all(data);          // 아무것도 보내지 않음
co_await stream.write_all(data); // 보냄
```

## co_await 다음 줄에서 비정상 종료
spawn한 코루틴은 호출한 함수의 지역 변수보다 오래 살 수 있습니다. 매개변수는 참조 말고 값으로 받으세요.

## 모든 연결이 멈춤
이벤트 루프에서 블로킹 호출이 돌고 있습니다. [`itda::offload`](@libs/itda/runtime#template-itda-offload)로 스레드 풀에 넘기세요.

## 다른 컴퓨터에서 접속이 안 됨
`Options::host` 기본값이 `127.0.0.1`입니다. IPv4만 받으려면 `0.0.0.0`, IPv4와 IPv6를 모두 받으려면 `::`로 지정하세요.

## TLS 헤더를 쓰면 링크 오류가 남
`ITDA_TLS`를 `ON`으로 켜고 `ieum::itda_tls`를 링크하세요.

## 503이 돌아옴
핸들러가 `Timeouts::handler`(기본 30초)보다 오래 기다렸습니다. 응답은 503으로 나가지만 핸들러는 끝까지 실행됩니다.

## 413이 돌아옴
한 번에 받는 요청 본문은 1 MiB까지입니다. 더 큰 본문은 `http::Body`로 나눠 받으면 `Limits::max_streamed_body`(100 MiB)까지 받을 수 있습니다.

## 브라우저 WebSocket이 403을 받음
페이지 출처(origin)가 서버와 다릅니다. `Router::allow_origin`으로 허용할 출처를 추가하세요.

## 수명 관련 버그 찾기
`-DIEUM_SANITIZE=ON`으로 빌드하면 AddressSanitizer와 UBSan으로 잡을 수 있습니다.
