#include "itda/tls.hpp"
#include <arpa/inet.h>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <filesystem>
#include <netinet/in.h>
#include <openssl/err.h>
#include <openssl/pem.h>
#include <openssl/ssl.h>
#include <openssl/x509.h>
#include <string>
#include <sys/socket.h>
#include <thread>
#include <unistd.h>

#define CHECK(cond) do { if (!(cond)) { std::fprintf(stderr, "%s:%d: CHECK(%s) failed\n", __FILE__, __LINE__, #cond); std::exit(1); } } while (0)

using namespace itda;
using namespace std::chrono_literals;

// Writes a throwaway self-signed certificate and key into dir.
void make_certificate(const std::filesystem::path &dir) {
    EVP_PKEY *key = EVP_EC_gen("P-256");
    X509 *cert = X509_new();
    CHECK(key && cert);
    X509_set_version(cert, 2);
    ASN1_INTEGER_set(X509_get_serialNumber(cert), 1);
    X509_gmtime_adj(X509_getm_notBefore(cert), 0);
    X509_gmtime_adj(X509_getm_notAfter(cert), 3600);
    X509_set_pubkey(cert, key);
    X509_NAME *name = X509_get_subject_name(cert);
    X509_NAME_add_entry_by_txt(name, "CN", MBSTRING_ASC, reinterpret_cast<const unsigned char *>("localhost"), -1, -1, 0);
    X509_set_issuer_name(cert, name);
    CHECK(X509_sign(cert, key, EVP_sha256()) > 0);
    FILE *c = std::fopen((dir / "cert.pem").c_str(), "w"), *k = std::fopen((dir / "key.pem").c_str(), "w");
    CHECK(c && k && PEM_write_X509(c, cert) == 1 && PEM_write_PrivateKey(k, key, nullptr, nullptr, 0, nullptr, nullptr) == 1);
    std::fclose(c);
    std::fclose(k);
    X509_free(cert);
    EVP_PKEY_free(key);
}

int open_to(std::uint16_t port) {
    const int fd = ::socket(AF_INET, SOCK_STREAM, 0);
    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(port);
    ::inet_pton(AF_INET, "127.0.0.1", &addr.sin_addr);
    CHECK(::connect(fd, reinterpret_cast<sockaddr *>(&addr), sizeof addr) == 0);
    return fd;
}

// Blocking TLS client without certificate checks; sends input in pieces and returns everything until the server closes.
std::string https(std::uint16_t port, const std::string &input, std::size_t piece = 1 << 20) {
    SSL_CTX *ctx = SSL_CTX_new(TLS_client_method());
    SSL *ssl = SSL_new(ctx);
    const int fd = open_to(port);
    SSL_set_fd(ssl, fd);
    CHECK(SSL_connect(ssl) == 1);
    for (std::size_t off = 0; off < input.size(); off += piece) CHECK(SSL_write(ssl, input.data() + off, static_cast<int>(std::min(piece, input.size() - off))) > 0);
    std::string out;
    std::array<char, 4096> buffer;
    for (int n; (n = SSL_read(ssl, buffer.data(), buffer.size())) > 0;) out.append(buffer.data(), static_cast<std::size_t>(n));
    SSL_free(ssl);
    SSL_CTX_free(ctx);
    ::close(fd);
    return out;
}

std::size_t count(const std::string &s, const std::string &what) {
    std::size_t n = 0;
    for (auto at = s.find(what); at != std::string::npos; at = s.find(what, at + 1)) ++n;
    return n;
}

Task<http::Response> handle(const http::Request &r) { co_return http::Response{.body = r.method + " " + r.target + " " + std::to_string(r.body.size())}; }

// Runs the client body against a TLS server and stops the loop when it returns.
template <class F> void with_server(TlsContext &context, http::Timeouts timeouts, F client_body) {
    EventLoop loop;
    TcpListener listener(loop, "127.0.0.1", 0);
    loop.spawn(http::serve_tls(loop, listener, context, handle, timeouts));
    std::thread client([&, port = listener.port()] { client_body(port); loop.stop(); });
    loop.run();
    client.join();
}

int main() {
    char pattern[] = "/tmp/itda-tls-XXXXXX";
    CHECK(::mkdtemp(pattern));
    const std::filesystem::path dir = pattern;
    make_certificate(dir);
    TlsContext context((dir / "cert.pem").string(), (dir / "key.pem").string());
    bool threw = false;
    try { TlsContext bad((dir / "missing.pem").string(), (dir / "key.pem").string()); } catch (const std::runtime_error &) { threw = true; }
    CHECK(threw);

    with_server(context, {}, [](std::uint16_t port) {
        const std::string two = "POST /a HTTP/1.1\r\nHost: x\r\nContent-Length: 3\r\n\r\nabcGET /b HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n";
        for (const std::size_t piece : {std::size_t{1}, two.size()}) {
            const auto out = https(port, two, piece);
            CHECK(count(out, "HTTP/1.1 200 OK") == 2 && out.find("POST /a 3") != std::string::npos && out.ends_with("GET /b 0"));
        }
        const std::string big(http::max_body_size, 'x'); // many TLS records, with partial writes in both directions
        CHECK(https(port, "POST /big HTTP/1.1\r\nHost: x\r\nConnection: close\r\nContent-Length: " + std::to_string(big.size()) + "\r\n\r\n" + big).ends_with("POST /big 1048576"));
        CHECK(https(port, "bad\r\n\r\n").starts_with("HTTP/1.1 400"));
        const int plain = open_to(port); // plaintext on a TLS port: the server drops it
        ::send(plain, "GET / HTTP/1.1\r\nHost: x\r\n\r\n", 28, MSG_NOSIGNAL);
        char byte;
        CHECK(::recv(plain, &byte, 1, 0) <= 0);
        ::close(plain);
        CHECK(https(port, "GET /again HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n").ends_with("GET /again 0")); // the server survived
    });

    with_server(context, {.handshake = 200ms}, [](std::uint16_t port) {
        const int fd = open_to(port); // connects and never speaks
        const auto start = Clock::now();
        char byte;
        CHECK(::recv(fd, &byte, 1, 0) <= 0);
        CHECK(Clock::now() - start < 5s);
        ::close(fd);
    });

    std::filesystem::remove_all(dir);
    std::puts("all tls tests passed");
}
