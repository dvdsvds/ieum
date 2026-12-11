# 튜토리얼
## 상태를 공유하는 JSON API
`itda::State<T>`는 복사해도 같은 객체 하나를 가리킵니다. 한 번 만들어 두고 핸들러에 값으로 넘기면 됩니다. 아래 서버는 할 일 목록을 메모리에 저장하고, 스레드 하나로 돌기 때문에 잠금이 필요 없습니다.
```cpp
{{include todos}}
```
```sh
curl -d '{"title":"write docs"}' localhost:8080/todos
curl localhost:8080/todos
```

## offload로 블로킹 작업 넘기기
`ieum::itda`와 `ieum::dure`를 함께 링크하세요.
```cpp
{{include offload}}
```

## 응답 스트리밍
```cpp
{{include files}}
```
