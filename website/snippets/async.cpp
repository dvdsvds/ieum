#include <ieum/itda.hpp>
#include <chrono>
#include <cstdio>

namespace itda = ieum::itda;

itda::Async<int> add(int a, int b) { co_return a + b; }

itda::Async<int> job() {
    co_await itda::sleep_for(std::chrono::milliseconds(200));
    co_return co_await add(2, 3);
}

int main() {
    std::printf("%d\n", itda::block_on(job()));
}
