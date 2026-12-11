# Tutorials
## A JSON API with shared state
`itda::State<T>` holds one object shared by every copy of the handle. Declare it once and pass it to handlers by value. This server keeps a list in memory. It runs one thread, so the list needs no lock.
```cpp
{{include todos}}
```
```sh
curl -d '{"title":"write docs"}' localhost:8080/todos
curl localhost:8080/todos
```

## Slow work without blocking
Link `ieum::itda` and `ieum::dure`.
```cpp
{{include offload}}
```

## Streaming a response
```cpp
{{include files}}
```
