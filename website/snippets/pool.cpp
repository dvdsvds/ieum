#include <ieum/dure.hpp>
#include <cstdio>

namespace dure = ieum::dure;

int main() {
    dure::Pool pool(4);
    auto result = pool.submit([] { return 6 * 7; });
    pool.post([] { std::puts("no result needed"); });
    std::printf("%d\n", result.get());
}
