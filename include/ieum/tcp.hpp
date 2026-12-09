#pragma once
#include "ieum/event_loop.hpp"
#include <cstddef>
#include <cstdint>
#include <span>
#include <string>
#include <utility>

namespace ieum {

// Non-blocking connected socket; do not move or destroy it while an operation is pending.
class TcpStream {
public:
    TcpStream(EventLoop &loop, int fd) noexcept : loop_(&loop), fd_(fd) {}
    TcpStream(TcpStream &&other) noexcept : loop_(other.loop_), fd_(std::exchange(other.fd_, -1)) {}
    TcpStream &operator=(TcpStream &&) = delete;
    ~TcpStream() { close(); }

    Task<std::size_t> read_some(std::span<std::byte> buffer); // 0 means the peer closed
    Task<> write_all(std::span<const std::byte> data);
    void close() noexcept;

private:
    EventLoop *loop_;
    int fd_;
};

// IPv4 listening socket; port 0 picks a free port.
class TcpListener {
public:
    TcpListener(EventLoop &loop, const std::string &host, std::uint16_t port, int backlog = 1024);
    TcpListener(const TcpListener &) = delete;
    TcpListener &operator=(const TcpListener &) = delete;
    ~TcpListener();

    Task<TcpStream> accept();
    std::uint16_t port() const noexcept { return port_; }

private:
    EventLoop *loop_;
    int fd_ = -1;
    std::uint16_t port_ = 0;
};

} // namespace ieum
