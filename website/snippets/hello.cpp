#include <ieum/itda/http.hpp>

namespace itda = ieum::itda;
using itda::Json;
using itda::http::Request, itda::http::Response;

Response hello() { return Response::text("hello\n"); }

Response user(Request request) { return Response::json(Json{{"id", request.param_int("id")}}); }

int main() {
    itda::http::Router router;
    router.get("/", hello).get("/users/:id", user);
    itda::http::run(8080, router);
}
