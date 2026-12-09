#include "ieum/tcp.hpp"
#include <arpa/inet.h>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <netinet/in.h>
#include <stdexcept>
#include <string>
#include <sys/socket.h>
#include <thread>
#include <unistd.h>
#include <vector>

#define CHECK(cond) do { if (!(cond)) { std::fprintf(stderr, "%s:%d: CHECK(%s) failed\n", __FILE__, __LINE__, #cond); std::exit(1); } } while (0)

using namespace ieum;

Task<int> answer() { co_return 42; }
Task<int> boom() { throw std::runtime_error("boom"); co_return 0; }

Task<> check_task(bool &done) {
    int sum = 0;
    for (int i = 0; i < 1'000'000; ++i) sum += co_await answer();
    CHECK(sum == 42'000'000);
    bool caught = false;
    try { co_await boom(); } catch (const std::runtime_error &) { caught = true; }
    CHECK(caught);
    done = true;
}

void test_task() {
    EventLoop loop;
    bool done = false;
    loop.spawn(check_task(done));
    CHECK(done);
}

Task<> echo(TcpStream stream, int &remaining, EventLoop &loop) {
    std::array<std::byte, 4096> buffer;
    while (auto n = co_await stream.read_some(buffer)) co_await stream.write_all(std::span(buffer).first(n));
    if (--remaining == 0) loop.stop();
}

Task<> accept_n(EventLoop &loop, TcpListener &listener, int count, int &remaining) {
    for (int i = 0; i < count; ++i) loop.spawn(echo(co_await listener.accept(), remaining, loop));
}

int connect_to(std::uint16_t port) {
    const int fd = ::socket(AF_INET, SOCK_STREAM, 0);
    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(port);
    ::inet_pton(AF_INET, "127.0.0.1", &addr.sin_addr);
    CHECK(::connect(fd, reinterpret_cast<sockaddr *>(&addr), sizeof addr) == 0);
    return fd;
}

void client(std::uint16_t port, char fill) {
    const int fd = connect_to(port);
    const std::string sent(4 * 1024 * 1024, fill);
    std::thread writer([&] {
        for (std::size_t off = 0; off < sent.size();) {
            const ssize_t n = ::send(fd, sent.data() + off, sent.size() - off, MSG_NOSIGNAL);
            CHECK(n > 0);
            off += static_cast<std::size_t>(n);
        }
        ::shutdown(fd, SHUT_WR);
    });
    std::string received;
    std::array<char, 8192> buffer;
    for (ssize_t n; (n = ::recv(fd, buffer.data(), buffer.size(), 0)) > 0;) received.append(buffer.data(), static_cast<std::size_t>(n));
    writer.join();
    ::close(fd);
    CHECK(received == sent);
}

void test_echo() {
    constexpr int count = 8;
    EventLoop loop;
    TcpListener listener(loop, "127.0.0.1", 0);
    int remaining = count;
    loop.spawn(accept_n(loop, listener, count, remaining));
    std::vector<std::thread> clients;
    for (int i = 0; i < count; ++i) clients.emplace_back(client, listener.port(), static_cast<char>('a' + i));
    loop.run();
    for (auto &t : clients) t.join();
    CHECK(remaining == 0);
}

Task<> accept_forever(TcpListener &listener) { co_await listener.accept(); }

void test_stop_with_pending_task() {
    EventLoop loop;
    TcpListener listener(loop, "127.0.0.1", 0);
    loop.spawn(accept_forever(listener));
    std::thread stopper([&] { loop.stop(); });
    loop.run();
    stopper.join();
}

void test_bad_address() {
    EventLoop loop;
    bool caught = false;
    try { TcpListener listener(loop, "not-an-ip", 0); } catch (const std::invalid_argument &) { caught = true; }
    CHECK(caught);
}

int main() {
    test_task();
    test_echo();
    test_stop_with_pending_task();
    test_bad_address();
    std::puts("all tests passed");
}
