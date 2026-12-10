#include <ieum/dure/itda.hpp>
#include <ieum/itda/http.hpp>

#include <chrono>
#include <cstdio>
#include <thread>

namespace itda = ieum::itda;
namespace dure = ieum::dure;
using itda::http::Request, itda::http::Response;

int main() {
    dure::Pool pool(4);
    itda::http::Router router;
    router.get("/", [](Request) { return Response::text("fast\n"); })
          .get("/slow", [pool](Request) -> itda::Task<Response> {
              // A blocking call that would stop every connection if it ran on the event loop.
              const auto text = co_await dure::run(pool, [] {
                  std::this_thread::sleep_for(std::chrono::seconds(1));
                  return std::string("done on a worker\n");
              });
              co_return Response::text(text);
          });
    std::puts("http://127.0.0.1:8085/ and /slow");
    itda::http::run(8085, router);
}
