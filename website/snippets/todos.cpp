#include <ieum/itda/http.hpp>
#include <string>
#include <vector>

namespace itda = ieum::itda;
using itda::Json;
using itda::http::Request, itda::http::Response;

struct Todos { std::vector<std::string> titles; };

Response list(Request, itda::State<Todos> todos) {
    Json items = Json::array();
    for (const auto &title : todos->titles) items.push_back(title);
    return Response::json(items);
}

Response add(Request request, itda::State<Todos> todos) {
    const Json body = request.json(); // not JSON: answered with 400
    if (!body.contains("title")) return Response::json(Json{{"error", "title is required"}}, 400);
    todos->titles.push_back(body["title"].as_string());
    return Response::json(Json{{"count", todos->titles.size()}}, 201);
}

int main() {
    itda::State<Todos> todos;
    itda::http::Router router;
    router.get("/todos", list, todos).post("/todos", add, todos);
    itda::http::run(8080, router);
}
