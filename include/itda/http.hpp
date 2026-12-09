#pragma once
#include "itda/tcp.hpp"
#include <chrono>
#include <cstddef>
#include <cstdint>
#include <functional>
#include <optional>
#include <string>
#include <string_view>
#include <type_traits>
#include <vector>

namespace itda::http {

inline constexpr std::size_t max_head_size = 8 * 1024;
inline constexpr std::size_t max_body_size = 1024 * 1024;

struct Header { std::string name, value; };

struct Request {
    std::string method, target, body;
    int minor_version = 1;
    std::vector<Header> headers;
    std::vector<Header> params{}; // path parameters filled in by Router, values are not percent-decoded
    std::optional<std::string_view> header(std::string_view name) const noexcept; // case-insensitive, first match
    std::optional<std::string_view> param(std::string_view name) const noexcept;  // a Router path parameter, e.g. "id" for "/users/:id"
    std::string_view path() const noexcept; // target without the query string
};

struct Response {
    int status = 200;
    std::vector<Header> headers{}; // Content-Length, Connection and Transfer-Encoding are set by the server
    std::string body{};

    static Response text(std::string body, int status = 200) { return make("text/plain; charset=utf-8", std::move(body), status); }
    static Response html(std::string body, int status = 200) { return make("text/html; charset=utf-8", std::move(body), status); }
    static Response json(std::string body, int status = 200) { return make("application/json", std::move(body), status); } // body is sent as is
    static Response redirect(std::string location, int status = 302) { return Response{.status = status, .headers = {{"Location", std::move(location)}}}; }

private:
    static Response make(std::string type, std::string body, int status) { return Response{.status = status, .headers = {{"Content-Type", std::move(type)}}, .body = std::move(body)}; }
};

struct Head {
    int error = 0; // 0 on success, otherwise the HTTP status to reply with
    Request request;
    std::size_t content_length = 0;
    bool chunked = false; // body uses Transfer-Encoding: chunked, content_length is unused
    bool keep_alive = true;
};

// Parses a request line and headers ending in an empty line.
Head parse_head(std::string_view head);

// Incremental decoder for a chunked request body. Feed it whatever has been read so far.
class ChunkedDecoder {
public:
    enum class Status { need_more, done, error };
    // Consumes bytes from the front of buffer and appends decoded data to body; bytes after the body stay in buffer.
    Status feed(std::string &buffer, std::string &body);
    int error() const noexcept { return error_; } // HTTP status to reply with after Status::error

private:
    Status fail(int status) noexcept { error_ = status; return Status::error; }
    enum class State { size, data, data_end, trailer } state_ = State::size;
    std::size_t remaining_ = 0, total_ = 0, trailer_bytes_ = 0;
    int error_ = 0;
};

using Handler = std::function<Task<Response>(const Request &)>;

// Connections are closed when a limit passes; the handler itself is not timed.
struct Timeouts {
    std::chrono::milliseconds idle{60'000};   // waiting for the first byte of a request
    std::chrono::milliseconds header{10'000}; // whole header, from its first byte
    std::chrono::milliseconds body{30'000};   // whole body
    std::chrono::milliseconds write{30'000};  // whole response
    std::chrono::milliseconds handshake{10'000}; // TLS handshake only, ignored by plain serve
};

struct Limits {
    std::size_t max_connections = 0; // 0 means RLIMIT_NOFILE minus a reserve; extra connections get 503 and are closed
    std::chrono::milliseconds accept_backoff{50}; // pause after accept fails for lack of fds or memory
};

// Accepts connections until the loop stops.
Task<> serve(EventLoop &loop, TcpListener &listener, Handler handler, Timeouts timeouts = {}, Limits limits = {});

// One-call server: owns the loop and listener, stops on SIGINT/SIGTERM, then returns.
struct Options {
    std::string host = "127.0.0.1"; // loopback by default; use "0.0.0.0" to accept from other machines
    std::uint16_t port = 8080;
    Timeouts timeouts{};
    Limits limits{};
};

using LoopHandler = std::function<Task<Response>(EventLoop &, const Request &)>;

namespace detail {
inline Task<Response> ready(Response response) { co_return std::move(response); }
void run_impl(const Options &options, LoopHandler handler);

// Accepts f(request) or f(loop, request), returning Response or Task<Response>.
template <class F> LoopHandler adapt(F f) {
    auto call = [f = std::move(f)](EventLoop &loop, const Request &request) {
        if constexpr (std::is_invocable_v<const F &, EventLoop &, const Request &>) return f(loop, request);
        else return f(request);
    };
    if constexpr (std::is_same_v<std::invoke_result_t<decltype(call) &, EventLoop &, const Request &>, Task<Response>>) return call;
    else return [call](EventLoop &loop, const Request &request) { return ready(call(loop, request)); };
}
} // namespace detail

// Maps method and path to handlers. Patterns are exact paths or have ":name" segments (one non-empty segment each).
// A path that matches only under another method gets 405 with Allow; no match gets 404. HEAD uses the GET route.
// Handlers take the same shapes as for run(), and a Router can be passed to run() itself.
class Router {
public:
    template <class F> Router &get(std::string pattern, F handler) { return add("GET", std::move(pattern), detail::adapt(std::move(handler))); }
    template <class F> Router &post(std::string pattern, F handler) { return add("POST", std::move(pattern), detail::adapt(std::move(handler))); }
    template <class F> Router &put(std::string pattern, F handler) { return add("PUT", std::move(pattern), detail::adapt(std::move(handler))); }
    template <class F> Router &patch(std::string pattern, F handler) { return add("PATCH", std::move(pattern), detail::adapt(std::move(handler))); }
    template <class F> Router &del(std::string pattern, F handler) { return add("DELETE", std::move(pattern), detail::adapt(std::move(handler))); }
    Task<Response> operator()(EventLoop &loop, const Request &request) const;

private:
    struct Route { std::string method; std::vector<std::string> segments; LoopHandler handler; };
    Router &add(std::string method, std::string pattern, LoopHandler handler);
    std::vector<Route> routes_;
};

template <class F> void run(const Options &options, F handler) { detail::run_impl(options, detail::adapt(std::move(handler))); }
template <class F> void run(std::uint16_t port, F handler) { run(Options{.port = port}, std::move(handler)); }

} // namespace itda::http
