# Contributing
1. Open an issue to discuss the direction before you change code.
2. Tests must pass in a normal build and in a sanitizer build (`-DIEUM_SANITIZE=ON`).
3. Keep comments to one line and follow `.clang-format`.
4. When you change a public API, update the library README and its `docs/`.
5. Start a new library with `python3 tools/new-lib.py <name>`.

## Build and test
```sh
cmake -S . -B build -G Ninja
cmake --build build
ctest --test-dir build --output-on-failure
```
[Open an issue](https://github.com/dvdsvds/ieum/issues)
