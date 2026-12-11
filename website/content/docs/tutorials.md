# 튜토리얼
## 상태를 공유하는 JSON API
`itda::State<T>`는 모든 핸들 복사본이 공유하는 객체 하나를 가집니다. 한 번 선언하고 핸들러에 값으로 넘깁니다. 이 서버는 목록을 메모리에 보관합니다. 스레드 하나로 실행하므로 목록에 잠금이 필요 없습니다.
```cpp
{{include todos}}
```
```sh
curl -d '{"title":"write docs"}' localhost:8080/todos
curl localhost:8080/todos
```

## 블로킹 없이 느린 작업 처리
`ieum::itda`와 `ieum::dure`를 링크합니다.
```cpp
{{include offload}}
```

## 응답 스트리밍
```cpp
{{include files}}
```
