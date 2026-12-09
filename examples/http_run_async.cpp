#include "itda/http.hpp"
#include <chrono>

int main() {
    // A coroutine handler can take the loop to wait without blocking other connections.
    itda::http::run({.host = "0.0.0.0", .port = 8082}, [](itda::EventLoop &loop, const itda::http::Request &) -> itda::Task<itda::http::Response> {
        co_await loop.sleep_for(std::chrono::milliseconds(200));
        co_return itda::http::Response{.body = "done after 200 ms\n"};
    });
}
