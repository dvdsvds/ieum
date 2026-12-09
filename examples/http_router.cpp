#include "itda/http.hpp"
#include <csignal>
#include <cstdio>

using namespace itda;
using http::Request, http::Response;

EventLoop *g_loop = nullptr; // stop() is safe to call from a signal handler

Task<Response> route(EventLoop &loop, const Request &request) {
    const std::string_view path = std::string_view(request.target).substr(0, request.target.find('?'));
    if (path == "/") co_return Response{.headers = {{"Content-Type", "text/plain"}}, .body = "itda router example\n"};
    if (path == "/echo") {
        if (request.method != "POST") co_return Response{.status = 405, .headers = {{"Allow", "POST"}}};
        const auto type = request.header("content-type").value_or("application/octet-stream"); // a string_view: copy it into a std::string
        co_return Response{.headers = {{"Content-Type", std::string(type)}}, .body = request.body};
    }
    if (path == "/slow") { co_await loop.sleep_for(std::chrono::milliseconds(200)); co_return Response{.body = "done after 200 ms\n"}; }
    if (path == "/headers") {
        std::string out;
        for (const auto &h : request.headers) out += h.name + ": " + h.value + "\n";
        co_return Response{.headers = {{"Content-Type", "text/plain"}}, .body = out};
    }
    co_return Response{.status = 404, .body = "not found\n"};
}

int main() {
    EventLoop loop;
    g_loop = &loop;
    std::signal(SIGINT, [](int) { g_loop->stop(); });
    std::signal(SIGTERM, [](int) { g_loop->stop(); });
    TcpListener listener(loop, "127.0.0.1", 8081);
    const http::Timeouts timeouts{.idle = std::chrono::seconds(30), .header = std::chrono::seconds(5)};
    const http::Limits limits{.max_connections = 10'000};
    std::printf("router example on http://127.0.0.1:%u (Ctrl-C to stop)\n", unsigned{listener.port()});
    std::fflush(stdout);
    loop.spawn(http::serve(loop, listener, [&loop](const Request &request) { return route(loop, request); }, timeouts, limits));
    loop.run();
    std::printf("stopped\n");
}
