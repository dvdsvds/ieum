#pragma once
#include "itda/tcp.hpp"
#include <chrono>
#include <cstddef>
#include <functional>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace itda::http {

inline constexpr std::size_t max_head_size = 8 * 1024;
inline constexpr std::size_t max_body_size = 1024 * 1024;

struct Header { std::string name, value; };

struct Request {
    std::string method, target, body;
    int minor_version = 1;
    std::vector<Header> headers;
    std::optional<std::string_view> header(std::string_view name) const noexcept; // case-insensitive, first match
};

struct Response {
    int status = 200;
    std::vector<Header> headers{}; // Content-Length, Connection and Transfer-Encoding are set by the server
    std::string body{};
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

} // namespace itda::http
