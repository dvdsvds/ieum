#pragma once
#include "ieum/tcp.hpp"
#include <cstddef>
#include <functional>
#include <optional>
#include <string>
#include <string_view>
#include <vector>

namespace ieum::http {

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
    bool keep_alive = true;
};

// Parses a request line and headers ending in an empty line.
Head parse_head(std::string_view head);

using Handler = std::function<Task<Response>(const Request &)>;

// Accepts connections until the loop stops.
Task<> serve(EventLoop &loop, TcpListener &listener, Handler handler);

} // namespace ieum::http
