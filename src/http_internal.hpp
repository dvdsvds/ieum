#pragma once
#include "itda/http.hpp"
#include <array>
#include <memory>
#include <span>
#include <system_error>

// Connection logic shared by the plain and TLS servers; Stream needs read_some and write_all like TcpStream.
namespace itda::http::detail {

bool iequals(std::string_view a, std::string_view b) noexcept;
bool valid(const Response &r) noexcept;
std::string serialize(const Response &r, bool keep_alive, bool head_only);
Head failed(int status);
std::size_t default_max_connections() noexcept;
bool out_of_resources(const std::error_code &e) noexcept;

struct Shared {
    Handler handler;
    Timeouts timeouts;
    std::size_t active = 0, max_connections = 0;
};

template <class Stream> Task<> send(Stream &stream, std::string_view text, std::chrono::milliseconds limit) { co_await stream.write_all(std::as_bytes(std::span(text)), Clock::now() + limit); }

template <class Stream> Task<bool> fill(Stream &stream, std::string &buffer, Deadline deadline) {
    std::array<char, 4096> chunk;
    const auto n = co_await stream.read_some(std::as_writable_bytes(std::span(chunk)), deadline);
    buffer.append(chunk.data(), n);
    co_return n != 0;
}

template <class Stream> Task<> exchange(Stream &stream, const Handler &handler, Timeouts limits) {
    std::string buffer; // may already hold the next pipelined request
    while (true) {
        if (buffer.empty() && !co_await fill(stream, buffer, Clock::now() + limits.idle)) co_return;
        const auto header_deadline = Clock::now() + limits.header;
        std::size_t end;
        while ((end = buffer.find("\r\n\r\n")) == std::string::npos && buffer.size() <= max_head_size)
            if (!co_await fill(stream, buffer, header_deadline)) co_return;
        Head head = end == std::string::npos || end + 4 > max_head_size ? failed(431) : parse_head(std::string_view(buffer).substr(0, end + 4));
        if (head.error) { co_await send(stream, serialize({.status = head.error}, false, false), limits.write); co_return; }
        buffer.erase(0, end + 4);
        const auto expect = head.request.header_view("expect");
        const bool body_pending = head.chunked ? buffer.empty() : buffer.size() < head.content_length;
        if (head.request.minor_version == 1 && expect && iequals(*expect, "100-continue") && body_pending) co_await send(stream, "HTTP/1.1 100 Continue\r\n\r\n", limits.write);
        const auto body_deadline = Clock::now() + limits.body;
        if (head.chunked) {
            ChunkedDecoder decoder;
            ChunkedDecoder::Status status;
            while ((status = decoder.feed(buffer, head.request.body)) == ChunkedDecoder::Status::need_more)
                if (!co_await fill(stream, buffer, body_deadline)) co_return;
            if (status == ChunkedDecoder::Status::error) { co_await send(stream, serialize({.status = decoder.error()}, false, false), limits.write); co_return; }
        } else {
            while (buffer.size() < head.content_length)
                if (!co_await fill(stream, buffer, body_deadline)) co_return;
            head.request.body = buffer.substr(0, head.content_length);
            buffer.erase(0, head.content_length);
        }

        const bool head_only = head.request.method == "HEAD"; // the handler may move the request away
        Response response;
        try { response = co_await handler(std::move(head.request)); }
        catch (...) { response = {.status = 500}; head.keep_alive = false; }
        if (!valid(response)) { response = {.status = 500}; head.keep_alive = false; }
        co_await send(stream, serialize(response, head.keep_alive, head_only), limits.write);
        if (!head.keep_alive) co_return;
    }
}

// Accepts connections and runs make(stream, shared) for each; busy_reply sends a plaintext 503 to connections over the limit.
template <class Make> Task<> accept_loop(EventLoop &loop, TcpListener &listener, Handler handler, Timeouts timeouts, Limits limits, bool busy_reply, Make make) {
    const auto shared = std::make_shared<Shared>(Shared{std::move(handler), timeouts, 0, limits.max_connections ? limits.max_connections : default_max_connections()});
    static constexpr std::string_view busy = "HTTP/1.1 503 Service Unavailable\r\nRetry-After: 1\r\nConnection: close\r\nContent-Length: 0\r\n\r\n";
    while (true) {
        std::optional<TcpStream> stream;
        bool exhausted = false;
        try { stream.emplace(co_await listener.accept()); }
        catch (const std::system_error &e) { if (!out_of_resources(e.code())) throw; exhausted = true; }
        if (exhausted) { co_await loop.sleep_for(limits.accept_backoff); continue; }
        if (shared->active >= shared->max_connections) { if (busy_reply) stream->send_now(std::as_bytes(std::span(busy))); continue; } // the stream closes here
        ++shared->active;
        loop.spawn(make(std::move(*stream), shared));
    }
}

} // namespace itda::http::detail
