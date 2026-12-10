#include <ieum/dure.hpp>

#include <atomic>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

#define CHECK(condition) do { if (!(condition)) { std::fprintf(stderr, "%s:%d: check failed: %s\n", __FILE__, __LINE__, #condition); std::exit(1); } } while (0)

namespace dure = ieum::dure;

int main() {
    CHECK(dure::Pool().size() >= 1);
    {
        const dure::Pool pool(3);
        CHECK(pool.size() == 3);
        std::vector<std::future<int>> results;
        for (int i = 0; i < 1000; ++i) results.push_back(pool.submit([i] { return i * 2; }));
        for (int i = 0; i < 1000; ++i) CHECK(results[static_cast<std::size_t>(i)].get() == i * 2);
        CHECK(pool.submit([text = std::make_unique<std::string>("moved")] { return *text; }).get() == "moved");
        bool threw = false;
        try { pool.submit([]() -> int { throw std::runtime_error("boom"); }).get(); } catch (const std::runtime_error &) { threw = true; }
        CHECK(threw);
        pool.post([] { throw std::runtime_error("printed and dropped"); });
        CHECK(pool.submit([] { return 1; }).get() == 1);
    }
    std::atomic<int> done{0};
    {
        const dure::Pool pool(2);
        for (int i = 0; i < 100; ++i) pool.post([&done, pool] { // a job may hold the pool and post more
            pool.post([&done] { ++done; });
            ++done;
        });
    }
    for (int i = 0; i < 500 && done != 200; ++i) std::this_thread::sleep_for(std::chrono::milliseconds(10)); // the last copy may live in a job
    CHECK(done == 200);
    std::puts("all dure tests passed");
}
