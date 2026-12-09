#include <ieum/__name__.hpp>

#include <cstdio>
#include <cstdlib>

#define CHECK(condition) do { if (!(condition)) { std::fprintf(stderr, "%s:%d: check failed: %s\n", __FILE__, __LINE__, #condition); std::exit(1); } } while (0)

int main() {
    CHECK(ieum::__name__::greeting() == "hello from __name__");
    std::puts("ok");
}
