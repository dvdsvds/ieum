#include "ieum/http.hpp"
#include <cstdio>

ieum::Task<ieum::http::Response> handle(const ieum::http::Request &request) {
    if (request.target != "/") co_return ieum::http::Response{.status = 404, .body = "not found\n"};
    co_return ieum::http::Response{.headers = {{"Content-Type", "text/plain"}}, .body = "hello from ieum-net\n"};
}

int main() {
    ieum::EventLoop loop;
    ieum::TcpListener listener(loop, "127.0.0.1", 8080);
    std::printf("http server on http://127.0.0.1:%u\n", unsigned{listener.port()});
    std::fflush(stdout);
    loop.spawn(ieum::http::serve(loop, listener, handle));
    loop.run();
}
