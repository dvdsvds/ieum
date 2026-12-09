#pragma once
#include "itda/http.hpp"
#include <string>

struct ssl_st;
struct ssl_ctx_st;

namespace itda {

// Server-side TLS settings (TLS 1.2+); keep it alive while any TlsStream or serve_tls uses it.
class TlsContext {
public:
    TlsContext(const std::string &certificate_chain_pem, const std::string &private_key_pem); // file paths; throws std::runtime_error
    TlsContext(const TlsContext &) = delete;
    TlsContext &operator=(const TlsContext &) = delete;
    ~TlsContext();
    ssl_ctx_st *native() const noexcept { return ctx_; }

private:
    ssl_ctx_st *ctx_;
};

// Server side of one TLS connection over a TcpStream; same read/write contract as TcpStream. Do not move it.
class TlsStream {
public:
    TlsStream(TcpStream tcp, TlsContext &context);
    TlsStream(const TlsStream &) = delete;
    TlsStream &operator=(const TlsStream &) = delete;
    ~TlsStream(); // sends close_notify once if the connection is healthy

    Task<> handshake(Deadline deadline = no_deadline); // throws std::system_error on failure or timeout
    Task<std::size_t> read_some(std::span<std::byte> buffer, Deadline deadline = no_deadline); // 0 means the peer closed
    Task<> write_all(std::span<const std::byte> data, Deadline deadline = no_deadline);

private:
    Task<bool> next(int result, const char *what, Deadline deadline); // waits for the socket and returns true to retry, false on a clean close
    TcpStream tcp_;
    ssl_st *ssl_;
    bool established_ = false, broken_ = false;
};

namespace http {
// Like serve, but every connection is TLS; Timeouts::handshake limits the handshake and the context must outlive the loop.
Task<> serve_tls(EventLoop &loop, TcpListener &listener, TlsContext &context, Handler handler, Timeouts timeouts = {}, Limits limits = {});
} // namespace http

} // namespace itda
