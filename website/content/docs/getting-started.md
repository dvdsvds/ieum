# Getting Started
IEUM is a set of C++20 libraries for Linux. `itda` handles networking and `dure` is a thread pool. You can link either one on its own.

## Requirements
| Requirement | Detail |
|---|---|
| Platform | Linux. `itda` is built on epoll. |
| Compiler | C++20. Checked with GCC 13.3 and clang 18.1.3. |
| CMake | 3.22 or newer (checked with 3.28) |
| OpenSSL | 3.0 or newer, only for the TLS module |

## Next steps
1. [Install IEUM](@docs/installation) in your CMake project.
2. [Run your first server](@docs/quick-start).
3. Read [Core Concepts](@docs/core-concepts) before you write handlers that wait.
