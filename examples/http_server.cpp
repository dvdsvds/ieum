#include "itda/http.hpp"

int main() {
    itda::http::run(8080, [](const itda::http::Request &request) {
        if (request.target != "/") return itda::http::Response{.status = 404, .body = "not found\n"};
        return itda::http::Response{.headers = {{"Content-Type", "text/plain"}}, .body = "hello from itda\n"};
    });
}
