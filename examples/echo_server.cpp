#include "ieum/tcp.hpp"
#include <array>
#include <cstdio>

ieum::Task<> session(ieum::TcpStream stream) {
    std::array<std::byte, 4096> buffer;
    while (auto n = co_await stream.read_some(buffer)) co_await stream.write_all(std::span(buffer).first(n));
}

ieum::Task<> serve(ieum::EventLoop &loop, ieum::TcpListener &listener) {
    while (true) loop.spawn(session(co_await listener.accept()));
}

int main() {
    ieum::EventLoop loop;
    ieum::TcpListener listener(loop, "127.0.0.1", 9000);
    std::printf("echo server on 127.0.0.1:%u\n", unsigned{listener.port()});
    std::fflush(stdout);
    loop.spawn(serve(loop, listener));
    loop.run();
}
