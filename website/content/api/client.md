# HTTP Client
## fetch, get, post
```cpp
Task<Response> fetch(std::string method, std::string url, std::string body = {}, ClientOptions options = {});
Task<Response> get(std::string url, ClientOptions options = {});
Task<Response> post(std::string url, std::string body, ClientOptions options = {});
```
The client follows no redirects and reuses no connections. The response body is limited to 1 MiB. `https://` needs the TLS module.

## struct ClientOptions
| Member | Default | Meaning |
|---|---|---|
| `timeout` | 30 s | the whole exchange |
| `headers` | none | extra headers |
| `ca_file` | empty | trusted CAs, else the system store |
| `certificate`, `private_key` | empty | client certificate |

## Exceptions
`std::invalid_argument` for a bad URL, method or header. `std::system_error` for socket errors and timeouts. `std::runtime_error` for a malformed response.

## Example
```cpp
{{include client}}
```
