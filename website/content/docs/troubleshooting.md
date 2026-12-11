# 문제 해결
## 함수를 호출해도 아무 일도 일어나지 않음
코루틴은 await할 때만 실행됩니다. 버려진 작업은 컴파일러가 경고합니다.
```cpp
stream.write_all(data);          // 아무것도 보내지 않음
co_await stream.write_all(data); // 보냄
```

## co_await 뒤에 비정상 종료
spawn한 코루틴은 호출한 쪽의 지역 변수보다 오래 살 수 있습니다. 매개변수는 값으로 받습니다.

## 모든 연결이 멈춤
이벤트 루프에서 블로킹 호출이 실행 중입니다. [`itda::offload`](@api/dure)를 사용합니다.

## 다른 컴퓨터에서 접속할 수 없음
`Options::host`의 기본값은 `127.0.0.1`입니다. IPv4는 `0.0.0.0`, IPv4와 IPv6 모두는 `::`로 지정합니다.

## TLS 헤더에서 링크 오류
`ITDA_TLS`를 `ON`으로 하고 `ieum::itda_tls`를 링크합니다.

## 서버가 503으로 응답함
핸들러가 `Timeouts::handler`(30초)보다 오래 멈춰 있었습니다. 핸들러 자체는 끝까지 실행됩니다.

## 서버가 413으로 응답함
한 번에 받는 본문은 1 MiB로 제한됩니다. 더 큰 본문은 `http::Body`로 받으며, `Limits::max_streamed_body`(100 MiB)까지 받을 수 있습니다.

## 브라우저의 WebSocket이 403을 받음
페이지가 다른 출처(origin)에 있습니다. `Router::allow_origin`으로 추가합니다.

## 수명 버그 찾기
`-DIEUM_SANITIZE=ON`으로 빌드합니다.
