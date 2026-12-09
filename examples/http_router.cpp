#include "itda/http.hpp"
#include <chrono>

using namespace itda;
using http::Request, http::Response;

int main() {
    http::Router router;
    router.get("/", [](const Request &) { return Response::text("itda router example\n"); })
        .post("/echo", [](const Request &request) {
            const auto type = request.header("content-type").value_or("application/octet-stream"); // a string_view: copy it into a std::string
            return Response{.headers = {{"Content-Type", std::string(type)}}, .body = request.body};
        })
        .get("/hello/:name", [](const Request &request) { return Response::text("hello, " + std::string(*request.param("name")) + "\n"); })
        .get("/slow", [](EventLoop &loop, const Request &) -> Task<Response> {
            co_await loop.sleep_for(std::chrono::milliseconds(200));
            co_return Response::text("done after 200 ms\n");
        })
        .get("/headers", [](const Request &request) {
            std::string out;
            for (const auto &h : request.headers) out += h.name + ": " + h.value + "\n";
            return Response::text(out);
        });
    http::run({.port = 8081, .timeouts = {.idle = std::chrono::seconds(30), .header = std::chrono::seconds(5)}, .limits = {.max_connections = 10'000}}, router);
}
