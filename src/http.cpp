#include "itda/http.hpp"
#include <algorithm>
#include <array>
#include <charconv>
#include <memory>
#include <span>
#include <sys/resource.h>
#include <system_error>

namespace itda::http {

namespace {

char lower(char c) noexcept { return c >= 'A' && c <= 'Z' ? static_cast<char>(c - 'A' + 'a') : c; }
bool iequals(std::string_view a, std::string_view b) noexcept { return std::ranges::equal(a, b, {}, lower, lower); }
bool is_alnum(char c) noexcept { return (c >= '0' && c <= '9') || (lower(c) >= 'a' && lower(c) <= 'z'); }
bool is_token(std::string_view s) noexcept { return !s.empty() && std::ranges::all_of(s, [](char c) { return is_alnum(c) || std::string_view("!#$%&'*+-.^_`|~").find(c) != std::string_view::npos; }); }
bool is_value(std::string_view s) noexcept { return std::ranges::all_of(s, [](unsigned char c) { return c == '\t' || (c >= 0x20 && c != 0x7f); }); }
bool is_target(std::string_view s) noexcept { return !s.empty() && std::ranges::all_of(s, [](unsigned char c) { return c > 0x20 && c < 0x7f; }); }

std::string_view trim(std::string_view s) noexcept {
    while (!s.empty() && (s.front() == ' ' || s.front() == '\t')) s.remove_prefix(1);
    while (!s.empty() && (s.back() == ' ' || s.back() == '\t')) s.remove_suffix(1);
    return s;
}

// True if a comma-separated header value contains the token.
bool has_token(std::string_view list, std::string_view token) noexcept {
    while (true) {
        const auto comma = list.find(',');
        if (iequals(trim(list.substr(0, comma)), token)) return true;
        if (comma == std::string_view::npos) return false;
        list.remove_prefix(comma + 1);
    }
}

Head failed(int status) { Head head; head.error = status; return head; }

std::string_view reason(int status) noexcept {
    switch (status) {
    case 200: return "OK";
    case 201: return "Created";
    case 204: return "No Content";
    case 301: return "Moved Permanently";
    case 302: return "Found";
    case 304: return "Not Modified";
    case 400: return "Bad Request";
    case 401: return "Unauthorized";
    case 403: return "Forbidden";
    case 404: return "Not Found";
    case 405: return "Method Not Allowed";
    case 413: return "Content Too Large";
    case 431: return "Request Header Fields Too Large";
    case 500: return "Internal Server Error";
    case 503: return "Service Unavailable";
    case 501: return "Not Implemented";
    case 505: return "HTTP Version Not Supported";
    default: return "Unknown";
    }
}

// Rejects values that would allow response splitting or conflicting framing.
bool valid(const Response &r) noexcept {
    return r.status >= 200 && r.status <= 599 && std::ranges::all_of(r.headers, [](const Header &h) {
        return is_token(h.name) && is_value(h.value) && !iequals(h.name, "content-length") && !iequals(h.name, "transfer-encoding") && !iequals(h.name, "connection");
    });
}

std::string serialize(const Response &r, bool keep_alive, bool head_only) {
    std::string out = "HTTP/1.1 " + std::to_string(r.status) + ' ';
    out.append(reason(r.status)).append("\r\n");
    for (const auto &h : r.headers) out.append(h.name).append(": ").append(h.value).append("\r\n");
    const bool bodiless = r.status == 204 || r.status == 304;
    if (!bodiless) out += "Content-Length: " + std::to_string(r.body.size()) + "\r\n";
    out += keep_alive ? "Connection: keep-alive\r\n\r\n" : "Connection: close\r\n\r\n";
    if (!bodiless && !head_only) out += r.body;
    return out;
}

Task<> send(TcpStream &stream, std::string_view text, std::chrono::milliseconds limit) { co_await stream.write_all(std::as_bytes(std::span(text)), Clock::now() + limit); }

Task<bool> fill(TcpStream &stream, std::string &buffer, Deadline deadline) {
    std::array<char, 4096> chunk;
    const auto n = co_await stream.read_some(std::as_writable_bytes(std::span(chunk)), deadline);
    buffer.append(chunk.data(), n);
    co_return n != 0;
}

Task<> exchange(TcpStream &stream, const Handler &handler, Timeouts limits) {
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
        const auto expect = head.request.header("expect");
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

        Response response;
        try { response = co_await handler(head.request); }
        catch (...) { response = {.status = 500}; head.keep_alive = false; }
        if (!valid(response)) { response = {.status = 500}; head.keep_alive = false; }
        co_await send(stream, serialize(response, head.keep_alive, head.request.method == "HEAD"), limits.write);
        if (!head.keep_alive) co_return;
    }
}

struct Shared {
    Handler handler;
    Timeouts timeouts;
    std::size_t active = 0, max_connections = 0;
};

std::size_t default_max_connections() noexcept {
    rlimit limit{};
    if (::getrlimit(RLIMIT_NOFILE, &limit) != 0 || limit.rlim_cur == RLIM_INFINITY) return 100'000;
    return limit.rlim_cur > 64 ? limit.rlim_cur - 32 : 32; // keep a reserve for the listener, files and the loop
}

bool out_of_resources(const std::error_code &e) noexcept { return e == std::errc::too_many_files_open || e == std::errc::too_many_files_open_in_system || e == std::errc::no_buffer_space || e == std::errc::not_enough_memory; }

// Timeouts and peer resets just end the connection without logging.
Task<> session(TcpStream stream, std::shared_ptr<Shared> shared) {
    struct Active { Shared &s; ~Active() { --s.active; } } active{*shared}; // the caller already counted this connection
    try { co_await exchange(stream, shared->handler, shared->timeouts); } catch (const std::system_error &) {}
}

} // namespace

std::optional<std::string_view> Request::header(std::string_view name) const noexcept {
    for (const auto &h : headers) if (iequals(h.name, name)) return h.value;
    return std::nullopt;
}

Head parse_head(std::string_view text) {
    if (!text.ends_with("\r\n\r\n")) return failed(400);
    text.remove_suffix(2);
    auto next_line = [&text] {
        const auto end = text.find("\r\n");
        const auto line = text.substr(0, end);
        text.remove_prefix(end + 2);
        return line;
    };

    Head head;
    const auto line = next_line();
    const auto first = line.find(' ');
    const auto last = line.rfind(' ');
    if (first == std::string_view::npos || first == last) return failed(400);
    const auto method = line.substr(0, first), target = line.substr(first + 1, last - first - 1), version = line.substr(last + 1);
    if (!is_token(method) || !is_target(target)) return failed(400);
    if (version != "HTTP/1.1" && version != "HTTP/1.0") return failed(version.starts_with("HTTP/") ? 505 : 400);
    head.request.method = method;
    head.request.target = target;
    head.request.minor_version = version.back() - '0';

    bool has_length = false, has_encoding = false, close = false, keep = false;
    int hosts = 0;
    while (!text.empty()) {
        const auto field = next_line();
        const auto colon = field.find(':');
        if (colon == std::string_view::npos) return failed(400);
        const auto name = field.substr(0, colon), value = trim(field.substr(colon + 1));
        if (!is_token(name) || !is_value(value)) return failed(400);
        if (iequals(name, "transfer-encoding")) {
            if (has_encoding) return failed(400);
            has_encoding = true;
            if (!iequals(value, "chunked")) return failed(501); // only the chunked coding is understood
            head.chunked = true;
        }
        if (iequals(name, "content-length")) {
            const auto [ptr, ec] = std::from_chars(value.data(), value.data() + value.size(), head.content_length);
            if (has_length || value.empty() || ptr != value.data() + value.size()) return failed(400);
            if (ec != std::errc{} || head.content_length > max_body_size) return failed(413);
            has_length = true;
        }
        if (iequals(name, "host")) ++hosts;
        if (iequals(name, "connection")) { close |= has_token(value, "close"); keep |= has_token(value, "keep-alive"); }
        head.request.headers.push_back({std::string(name), std::string(value)});
    }
    if (hosts > 1 || (head.request.minor_version == 1 && hosts == 0)) return failed(400);
    if (head.chunked && (has_length || head.request.minor_version == 0)) return failed(400); // ambiguous framing
    head.keep_alive = !close && (head.request.minor_version == 1 || keep);
    return head;
}

ChunkedDecoder::Status ChunkedDecoder::feed(std::string &buffer, std::string &body) {
    constexpr std::size_t max_size_line = 1024;
    while (true) {
        switch (state_) {
        case State::size: {
            const auto end = buffer.find("\r\n");
            if (end == std::string::npos) return buffer.size() > max_size_line ? fail(400) : Status::need_more;
            if (buffer.find_first_of("\r\n") < end) return fail(400); // a lone CR or LF
            const std::string_view line = std::string_view(buffer).substr(0, end);
            const auto semicolon = line.find(';');
            const auto digits = trim(line.substr(0, semicolon));
            const auto hex = [](char ch) { return (ch >= '0' && ch <= '9') || (lower(ch) >= 'a' && lower(ch) <= 'f'); };
            if (digits.empty() || !std::ranges::all_of(digits, hex) || (semicolon != std::string_view::npos && !is_value(line.substr(semicolon)))) return fail(400);
            std::size_t size = 0;
            if (std::from_chars(digits.data(), digits.data() + digits.size(), size, 16).ec != std::errc{}) return fail(413);
            buffer.erase(0, end + 2);
            if (size == 0) { state_ = State::trailer; break; }
            if (size > max_body_size - total_) return fail(413);
            total_ += size;
            remaining_ = size;
            state_ = State::data;
            break;
        }
        case State::data: {
            const auto n = std::min(remaining_, buffer.size());
            body.append(buffer, 0, n);
            buffer.erase(0, n);
            remaining_ -= n;
            if (remaining_ > 0) return Status::need_more;
            state_ = State::data_end;
            break;
        }
        case State::data_end:
            if (buffer.size() < 2) return Status::need_more;
            if (buffer[0] != '\r' || buffer[1] != '\n') return fail(400);
            buffer.erase(0, 2);
            state_ = State::size;
            break;
        case State::trailer: {
            const auto end = buffer.find("\r\n");
            if (end == std::string::npos) return trailer_bytes_ + buffer.size() > max_head_size ? fail(431) : Status::need_more;
            if (buffer.find_first_of("\r\n") < end) return fail(400);
            const std::string_view line = std::string_view(buffer).substr(0, end);
            if (line.empty()) { buffer.erase(0, 2); return Status::done; }
            const auto colon = line.find(':');
            if (colon == std::string_view::npos || !is_token(line.substr(0, colon)) || !is_value(line.substr(colon + 1))) return fail(400);
            trailer_bytes_ += end + 2;
            if (trailer_bytes_ > max_head_size) return fail(431);
            buffer.erase(0, end + 2); // trailer fields are validated and dropped
            break;
        }
        }
    }
}

Task<> serve(EventLoop &loop, TcpListener &listener, Handler handler, Timeouts timeouts, Limits limits) {
    const auto shared = std::make_shared<Shared>(Shared{std::move(handler), timeouts, 0, limits.max_connections ? limits.max_connections : default_max_connections()});
    static constexpr std::string_view busy = "HTTP/1.1 503 Service Unavailable\r\nRetry-After: 1\r\nConnection: close\r\nContent-Length: 0\r\n\r\n";
    while (true) {
        std::optional<TcpStream> stream;
        bool exhausted = false;
        try { stream.emplace(co_await listener.accept()); }
        catch (const std::system_error &e) { if (!out_of_resources(e.code())) throw; exhausted = true; }
        if (exhausted) { co_await loop.sleep_for(limits.accept_backoff); continue; }
        if (shared->active >= shared->max_connections) { stream->send_now(std::as_bytes(std::span(busy))); continue; } // the stream closes here
        ++shared->active;
        loop.spawn(session(std::move(*stream), shared));
    }
}

} // namespace itda::http
