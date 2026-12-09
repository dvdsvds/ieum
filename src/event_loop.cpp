#include "ieum/event_loop.hpp"
#include <array>
#include <cerrno>
#include <cstdio>
#include <stdexcept>
#include <sys/epoll.h>
#include <sys/eventfd.h>
#include <system_error>
#include <unistd.h>
#include <utility>

namespace ieum {

namespace {
[[noreturn]] void fail(const char *what) { throw std::system_error(errno, std::system_category(), what); }
} // namespace

// Root coroutine that frees itself and removes itself from the loop.
struct EventLoop::Detached {
    struct promise_type {
        EventLoop *loop = nullptr;
        Detached get_return_object() noexcept { return {std::coroutine_handle<promise_type>::from_promise(*this)}; }
        std::suspend_always initial_suspend() noexcept { return {}; }
        std::suspend_never final_suspend() noexcept { return {}; }
        void return_void() noexcept {}
        void unhandled_exception() noexcept { std::terminate(); }
        ~promise_type() { if (loop) loop->roots_.erase(std::coroutine_handle<promise_type>::from_promise(*this).address()); }
    };
    std::coroutine_handle<promise_type> handle;
};

EventLoop::Detached EventLoop::detach(Task<> task) {
    try { co_await task; }
    catch (const std::exception &e) { std::fprintf(stderr, "ieum: task failed: %s\n", e.what()); }
    catch (...) { std::fprintf(stderr, "ieum: task failed with unknown exception\n"); }
}

EventLoop::EventLoop() {
    epoll_fd_ = ::epoll_create1(EPOLL_CLOEXEC);
    if (epoll_fd_ < 0) fail("epoll_create1");
    wake_fd_ = ::eventfd(0, EFD_NONBLOCK | EFD_CLOEXEC);
    epoll_event ev{.events = EPOLLIN, .data = {.fd = wake_fd_}};
    if (wake_fd_ < 0 || ::epoll_ctl(epoll_fd_, EPOLL_CTL_ADD, wake_fd_, &ev) < 0) { close_fds(); fail("eventfd"); }
}

EventLoop::~EventLoop() {
    while (!roots_.empty()) std::coroutine_handle<>::from_address(*roots_.begin()).destroy();
    close_fds();
}

void EventLoop::close_fds() noexcept {
    if (wake_fd_ >= 0) ::close(wake_fd_);
    if (epoll_fd_ >= 0) ::close(epoll_fd_);
}

void EventLoop::spawn(Task<> task) {
    auto handle = detach(std::move(task)).handle;
    handle.promise().loop = this;
    roots_.insert(handle.address());
    handle.resume();
}

void EventLoop::watch(int fd, Event event, std::coroutine_handle<> h) {
    Watch &w = watches_[fd];
    auto &slot = event == Event::read ? w.reader : w.writer;
    if (slot) throw std::logic_error("ieum: fd already awaited for this event");
    slot = h;
    try { arm(fd, w); } catch (...) { slot = {}; throw; }
}

void EventLoop::arm(int fd, Watch &w) {
    std::uint32_t mask = EPOLLONESHOT;
    if (w.reader) mask |= EPOLLIN | EPOLLRDHUP;
    if (w.writer) mask |= EPOLLOUT;
    epoll_event ev{.events = mask, .data = {.fd = fd}};
    if (::epoll_ctl(epoll_fd_, w.registered ? EPOLL_CTL_MOD : EPOLL_CTL_ADD, fd, &ev) < 0) fail("epoll_ctl");
    w.registered = true;
}

void EventLoop::forget(int fd) noexcept {
    if (auto it = watches_.find(fd); it != watches_.end()) {
        if (it->second.registered) ::epoll_ctl(epoll_fd_, EPOLL_CTL_DEL, fd, nullptr);
        watches_.erase(it);
    }
}

bool EventLoop::waiting() const noexcept {
    for (const auto &[fd, w] : watches_) if (w.reader || w.writer) return true;
    return false;
}

void EventLoop::stop() noexcept {
    stopped_ = true;
    const std::uint64_t one = 1;
    [[maybe_unused]] auto n = ::write(wake_fd_, &one, sizeof one);
}

void EventLoop::run() {
    std::array<epoll_event, 64> events;
    while (!stopped_ && waiting()) {
        const int count = ::epoll_wait(epoll_fd_, events.data(), static_cast<int>(events.size()), -1);
        if (count < 0 && errno != EINTR) fail("epoll_wait");
        for (int i = 0; i < count; ++i) {
            const int fd = events[i].data.fd;
            const std::uint32_t got = events[i].events;
            if (fd == wake_fd_) { std::uint64_t value; [[maybe_unused]] auto n = ::read(wake_fd_, &value, sizeof value); continue; }
            auto it = watches_.find(fd);
            if (it == watches_.end()) continue;
            Watch &w = it->second;
            const bool broken = got & (EPOLLERR | EPOLLHUP);
            std::coroutine_handle<> reader, writer;
            if (broken || (got & (EPOLLIN | EPOLLRDHUP))) reader = std::exchange(w.reader, {});
            if (broken || (got & EPOLLOUT)) writer = std::exchange(w.writer, {});
            if (w.reader || w.writer) arm(fd, w);
            // w may be invalidated by resume(), so it is not used past this point
            if (reader) reader.resume();
            if (writer) writer.resume();
        }
    }
    stopped_ = false;
}

} // namespace ieum
