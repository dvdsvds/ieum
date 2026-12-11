# Design Principles
## Values in, values out
Handlers take values and return values. Lookups such as `header()` return copies, so nothing in ordinary code can dangle. Views are available for hot paths and are named `_view`.

## No external dependencies
The libraries use the C++20 standard library and Linux. The TLS module wraps OpenSSL instead of implementing cryptography.

## Safe defaults
The server listens on the loopback address. Headers, bodies, connections and time are limited.

## Independent libraries
Each library builds and tests on its own. A dependency is visible as a linked `ieum::<name>` target.
