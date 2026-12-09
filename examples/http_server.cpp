#include "itda/http.hpp"
#include <cstdio>

itda::Task<itda::http::Response> handle(const itda::http::Request &request) {
    if (request.target != "/") co_return itda::http::Response{.status = 404, .body = "not found\n"};
    co_return itda::http::Response{.headers = {{"Content-Type", "text/plain"}}, .body = "hello from itda\n"};
}

int main() {
    itda::EventLoop loop;
    itda::TcpListener listener(loop, "127.0.0.1", 8080);
    std::printf("http server on http://127.0.0.1:%u\n", unsigned{listener.port()});
    std::fflush(stdout);
    loop.spawn(itda::http::serve(loop, listener, handle));
    loop.run();
}
