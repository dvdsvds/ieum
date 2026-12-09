#include "itda/http.hpp"
#include <arpa/inet.h>
#include <array>
#include <cerrno>
#include <cstdio>
#include <cstdlib>
#include <netinet/in.h>
#include <random>
#include <stdexcept>
#include <string>
#include <sys/socket.h>
#include <thread>
#include <unistd.h>

#define CHECK(cond) do { if (!(cond)) { std::fprintf(stderr, "%s:%d: CHECK(%s) failed\n", __FILE__, __LINE__, #cond); std::exit(1); } } while (0)

using namespace itda;

int error_of(const std::string &fields, const std::string &line = "GET / HTTP/1.1") { return http::parse_head(line + "\r\n" + fields + "\r\n").error; }

void test_parser() {
    const auto ok = http::parse_head("POST /a?b=1 HTTP/1.1\r\nHost: x\r\nContent-Length:  5 \r\n\r\n");
    CHECK(ok.error == 0 && ok.request.method == "POST" && ok.request.target == "/a?b=1" && ok.content_length == 5 && ok.keep_alive);
    CHECK(ok.request.header("content-length") == "5");
    CHECK(!http::parse_head("GET / HTTP/1.0\r\n\r\n").keep_alive);
    CHECK(http::parse_head("GET / HTTP/1.0\r\nConnection: Keep-Alive\r\n\r\n").keep_alive);
    CHECK(!http::parse_head("GET / HTTP/1.1\r\nHost: x\r\nConnection: foo, close\r\n\r\n").keep_alive);
    CHECK(error_of("") == 400);
    CHECK(error_of("Host: x\r\nHost: y\r\n") == 400);
    CHECK(error_of("Host : x\r\n") == 400);
    CHECK(error_of("Host: x\r\n folded\r\n") == 400);
    CHECK(error_of("Host: x\nEvil: 1\r\n") == 400);
    CHECK(error_of("Host: x\r\nContent-Length: 1\r\nContent-Length: 1\r\n") == 400);
    CHECK(error_of("Host: x\r\nContent-Length: +1\r\n") == 400);
    CHECK(error_of("Host: x\r\nContent-Length: 1, 1\r\n") == 400);
    CHECK(error_of("Host: x\r\nContent-Length: 99999999999999999999999\r\n") == 413);
    CHECK(error_of("Host: x\r\nContent-Length: 1048577\r\n") == 413);
    CHECK(error_of("Host: x\r\nTransfer-Encoding: chunked\r\n") == 501);
    CHECK(error_of("Host: x\r\n", "GET / HTTP/2.0") == 505);
    CHECK(error_of("Host: x\r\n", "GET /a b HTTP/1.1") == 400);
    CHECK(error_of("Host: x\r\n", "GET HTTP/1.1") == 400);
}

// Random corruption must never crash the parser; run under sanitizers.
void test_parser_mutations() {
    const std::string seed = "POST /x HTTP/1.1\r\nHost: a\r\nContent-Length: 3\r\nConnection: close\r\n\r\n";
    std::mt19937 rng(1);
    for (int i = 0; i < 100'000; ++i) {
        std::string s = seed;
        for (int k = 1 + static_cast<int>(rng() % 4); k > 0; --k) {
            const auto at = rng() % s.size();
            if (rng() % 2) s[at] = static_cast<char>(rng()); else s.erase(at, 1 + rng() % 8);
            if (s.empty()) s = "\r\n";
        }
        (void)http::parse_head(s);
    }
}

Task<http::Response> handle(const http::Request &r) {
    if (r.target == "/throw") throw std::runtime_error("handler failed");
    if (r.target == "/inject") co_return http::Response{.status = 200, .headers = {{"X", "a\r\nEvil: 1"}}};
    co_return http::Response{.body = r.method + " " + r.target + " " + r.body};
}

int open_to(std::uint16_t port);

// Sends the input in pieces of the given size and returns everything the server sends back.
std::string exchange(std::uint16_t port, const std::string &input, std::size_t piece) {
    const int fd = open_to(port);
    for (std::size_t off = 0; off < input.size(); off += piece)
        if (::send(fd, input.data() + off, std::min(piece, input.size() - off), MSG_NOSIGNAL) <= 0) break;
    ::shutdown(fd, SHUT_WR);
    std::string out;
    std::array<char, 4096> buffer;
    for (ssize_t n; (n = ::recv(fd, buffer.data(), buffer.size(), 0)) > 0;) out.append(buffer.data(), static_cast<std::size_t>(n));
    ::close(fd);
    return out;
}

std::size_t count(const std::string &s, const std::string &what) {
    std::size_t n = 0;
    for (auto at = s.find(what); at != std::string::npos; at = s.find(what, at + 1)) ++n;
    return n;
}

int open_to(std::uint16_t port) {
    const int fd = ::socket(AF_INET, SOCK_STREAM, 0);
    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(port);
    ::inet_pton(AF_INET, "127.0.0.1", &addr.sin_addr);
    CHECK(::connect(fd, reinterpret_cast<sockaddr *>(&addr), sizeof addr) == 0);
    return fd;
}

// Sends a prefix, then optionally one byte every 20 ms, and returns once the server closes.
void expect_close(std::uint16_t port, const std::string &prefix, bool trickle) {
    const int fd = open_to(port);
    ::send(fd, prefix.data(), prefix.size(), MSG_NOSIGNAL);
    const auto start = Clock::now();
    char byte;
    while (true) {
        const ssize_t n = ::recv(fd, &byte, 1, MSG_DONTWAIT);
        if (n == 0 || (n < 0 && errno != EAGAIN)) break;
        CHECK(Clock::now() - start < std::chrono::seconds(5));
        if (trickle) ::send(fd, "a", 1, MSG_NOSIGNAL);
        std::this_thread::sleep_for(std::chrono::milliseconds(20));
    }
    ::close(fd);
}

void test_timeouts() {
    using namespace std::chrono_literals;
    EventLoop loop;
    TcpListener listener(loop, "127.0.0.1", 0);
    loop.spawn(http::serve(loop, listener, handle, {.idle = 200ms, .header = 200ms, .body = 200ms, .write = 200ms}));
    std::thread client([&, port = listener.port()] {
        expect_close(port, "", false);
        expect_close(port, "GET / HTTP/1.1\r\nX: ", true);
        expect_close(port, "POST / HTTP/1.1\r\nHost: x\r\nContent-Length: 1000\r\n\r\n", true);
        CHECK(exchange(port, "GET /ok HTTP/1.1\r\nHost: x\r\n\r\n", 100).starts_with("HTTP/1.1 200"));
        loop.stop();
    });
    loop.run();
    client.join();
}

void test_server() {
    EventLoop loop;
    TcpListener listener(loop, "127.0.0.1", 0);
    loop.spawn(http::serve(loop, listener, handle));
    std::thread client([&, port = listener.port()] {
        const std::string two = "POST /a HTTP/1.1\r\nHost: x\r\nContent-Length: 3\r\n\r\nabcGET /b HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n";
        for (std::size_t piece : {std::size_t{1}, two.size()}) {
            const auto out = exchange(port, two, piece);
            CHECK(count(out, "HTTP/1.1 200 OK") == 2 && out.find("POST /a abc") != std::string::npos && out.ends_with("GET /b "));
        }
        const auto head = exchange(port, "HEAD /h HTTP/1.1\r\nHost: x\r\n\r\n", 100);
        CHECK(head.find("Content-Length: 8\r\n") != std::string::npos && head.ends_with("\r\n\r\n"));
        CHECK(exchange(port, "bad\r\n\r\n", 100).starts_with("HTTP/1.1 400"));
        CHECK(exchange(port, std::string(http::max_head_size + 1, 'a'), 65536).starts_with("HTTP/1.1 431"));
        CHECK(exchange(port, "GET /throw HTTP/1.1\r\nHost: x\r\n\r\n", 100).starts_with("HTTP/1.1 500"));
        const auto injected = exchange(port, "GET /inject HTTP/1.1\r\nHost: x\r\n\r\n", 100);
        CHECK(injected.starts_with("HTTP/1.1 500") && injected.find("Evil") == std::string::npos);
        CHECK(exchange(port, "POST / HTTP/1.1\r\nHost: x\r\nContent-Length: 9\r\n\r\nabc", 100).empty());
        loop.stop();
    });
    loop.run();
    client.join();
}

int main() {
    test_parser();
    test_parser_mutations();
    test_server();
    test_timeouts();
    std::puts("all http tests passed");
}
