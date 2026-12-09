#include "http_internal.hpp"
#include <algorithm>
#include <charconv>
#include <stdexcept>

namespace itda::http {

namespace {

using detail::iequals;

bool clean(std::string_view s) noexcept { return std::ranges::none_of(s, [](unsigned char c) { return c <= 0x20 || c >= 0x7f; }); }
bool value_ok(std::string_view s) noexcept { return std::ranges::none_of(s, [](unsigned char c) { return c == '\r' || c == '\n' || c == 0; }); }

struct Url {
    std::string host, authority, target;
    std::uint16_t port = 80;
};

Url parse_url(const std::string &url) {
    if (url.starts_with("https://")) throw std::invalid_argument("itda: the client does not support https");
    if (!url.starts_with("http://")) throw std::invalid_argument("itda: URL must start with http://");
    std::string rest = url.substr(7);
    rest.erase(std::min(rest.find('#'), rest.size()));
    const auto slash = rest.find_first_of("/?");
    Url out;
    out.authority = rest.substr(0, slash);
    out.target = slash == std::string::npos ? "/" : rest.substr(slash);
    if (out.target.front() == '?') out.target.insert(0, "/");
    const auto colon = out.authority.rfind(':');
    out.host = out.authority.substr(0, colon);
    if (colon != std::string::npos) {
        const std::string_view digits = std::string_view(out.authority).substr(colon + 1);
        unsigned port = 0;
        const auto [end, error] = std::from_chars(digits.data(), digits.data() + digits.size(), port);
        if (digits.empty() || error != std::errc{} || end != digits.data() + digits.size() || port == 0 || port > 65535) throw std::invalid_argument("itda: bad port in URL");
        out.port = static_cast<std::uint16_t>(port);
    }
    if (out.host.empty() || !clean(out.authority) || !clean(out.target) || out.authority.find_first_of("@[]") != std::string::npos) throw std::invalid_argument("itda: bad URL: " + url);
    return out;
}

std::string_view trim(std::string_view s) noexcept {
    while (!s.empty() && (s.front() == ' ' || s.front() == '\t')) s.remove_prefix(1);
    while (!s.empty() && (s.back() == ' ' || s.back() == '\t')) s.remove_suffix(1);
    return s;
}

[[noreturn]] void malformed(const char *why) { throw std::runtime_error(std::string("itda: malformed response: ") + why); }

// Parses "HTTP/1.x SSS reason" and the header lines of text (which ends with an empty line).
Response parse_response_head(std::string_view text) {
    Response response;
    bool first = true;
    while (!text.empty()) {
        const auto end = text.find("\r\n");
        if (end == std::string_view::npos) malformed("unterminated line");
        const std::string_view line = text.substr(0, end);
        text.remove_prefix(end + 2);
        if (line.empty()) break;
        if (first) {
            first = false;
            if (!line.starts_with("HTTP/1.") || line.size() < 12 || line[8] != ' ') malformed("bad status line");
            const auto [stop, error] = std::from_chars(line.data() + 9, line.data() + 12, response.status);
            if (error != std::errc{} || stop != line.data() + 12 || response.status < 100 || response.status > 599) malformed("bad status code");
            continue;
        }
        const auto colon = line.find(':');
        if (colon == std::string_view::npos || colon == 0 || !clean(line.substr(0, colon))) malformed("bad header");
        response.headers.push_back({std::string(line.substr(0, colon)), std::string(trim(line.substr(colon + 1)))});
    }
    if (first) malformed("empty head");
    return response;
}

constexpr std::size_t no_length = static_cast<std::size_t>(-1);

std::size_t content_length(const Response &response) {
    std::optional<std::size_t> found;
    for (const auto &h : response.headers) {
        if (!iequals(h.name, "content-length")) continue;
        std::size_t n = 0;
        const auto [end, error] = std::from_chars(h.value.data(), h.value.data() + h.value.size(), n);
        if (h.value.empty() || error != std::errc{} || end != h.value.data() + h.value.size() || (found && *found != n)) malformed("bad Content-Length");
        found = n;
    }
    if (found && *found > max_body_size) throw std::runtime_error("itda: response body is larger than max_body_size");
    return found.value_or(no_length);
}

} // namespace

Task<Response> fetch(std::string method, std::string url, std::string body, ClientOptions options) {
    const Deadline deadline = Clock::now() + options.timeout;
    const Url target = parse_url(url);
    if (method.empty() || !clean(method) || method.find_first_of("()<>@,;:\\\"/[]?={}") != std::string::npos) throw std::invalid_argument("itda: bad method");
    for (const auto &h : options.headers) {
        if (h.name.empty() || !clean(h.name) || h.name.find(':') != std::string::npos || !value_ok(h.value)) throw std::invalid_argument("itda: bad header: " + h.name);
        for (const char *own : {"host", "content-length", "transfer-encoding", "connection"})
            if (iequals(h.name, own)) throw std::invalid_argument("itda: the client sets the " + h.name + " header itself");
    }

    std::string out = method + " " + target.target + " HTTP/1.1\r\nHost: " + target.authority + "\r\nConnection: close\r\n";
    for (const auto &h : options.headers) out += h.name + ": " + h.value + "\r\n";
    if (!body.empty() || method == "POST" || method == "PUT" || method == "PATCH") out += "Content-Length: " + std::to_string(body.size()) + "\r\n";
    out += "\r\n" + body;

    TcpStream stream = co_await connect(target.host, target.port, deadline);
    co_await stream.write_all(std::as_bytes(std::span(out)), deadline);

    std::string buffer;
    Response response;
    while (true) { // an interim 1xx response (other than 101) is skipped
        std::size_t end;
        while ((end = buffer.find("\r\n\r\n")) == std::string::npos) {
            if (buffer.size() > max_head_size) malformed("head too large");
            if (!co_await detail::fill(stream, buffer, deadline)) throw std::runtime_error("itda: connection closed before the response head");
        }
        response = parse_response_head(std::string_view(buffer).substr(0, end + 4));
        buffer.erase(0, end + 4);
        if (response.status < 200 && response.status != 101) continue;
        break;
    }

    const bool no_body = method == "HEAD" || response.status < 200 || response.status == 204 || response.status == 304;
    if (no_body) co_return response;
    const std::string encoding = response.header("transfer-encoding");
    if (!encoding.empty()) {
        if (!iequals(trim(encoding), "chunked")) throw std::runtime_error("itda: unsupported Transfer-Encoding: " + encoding);
        ChunkedDecoder decoder;
        ChunkedDecoder::Status status;
        while ((status = decoder.feed(buffer, response.body)) == ChunkedDecoder::Status::need_more)
            if (!co_await detail::fill(stream, buffer, deadline)) malformed("truncated chunked body");
        if (status == ChunkedDecoder::Status::error) malformed("bad chunked body");
        co_return response;
    }
    const std::size_t length = content_length(response);
    if (length != no_length) {
        while (buffer.size() < length)
            if (!co_await detail::fill(stream, buffer, deadline)) malformed("truncated body");
        response.body = buffer.substr(0, length);
    } else { // no length: the body ends when the server closes
        while (co_await detail::fill(stream, buffer, deadline))
            if (buffer.size() > max_body_size) throw std::runtime_error("itda: response body is larger than max_body_size");
        response.body = std::move(buffer);
    }
    co_return response;
}

} // namespace itda::http
