#pragma once
#include "ieum/task.hpp"
#include <atomic>
#include <cstdint>
#include <unordered_map>
#include <unordered_set>

namespace ieum {

// Single-threaded epoll loop; only stop() may be called from another thread.
class EventLoop {
public:
    enum class Event { read, write };

    struct IoAwaiter {
        EventLoop &loop;
        int fd;
        Event event;
        bool await_ready() const noexcept { return false; }
        void await_suspend(std::coroutine_handle<> h) { loop.watch(fd, event, h); }
        void await_resume() const noexcept {}
    };

    EventLoop();
    ~EventLoop();
    EventLoop(const EventLoop &) = delete;
    EventLoop &operator=(const EventLoop &) = delete;

    IoAwaiter readable(int fd) noexcept { return {*this, fd, Event::read}; }
    IoAwaiter writable(int fd) noexcept { return {*this, fd, Event::write}; }

    void spawn(Task<> task); // starts the task now and owns it until it finishes
    void run();              // returns on stop() or when nothing is waiting
    void stop() noexcept;
    void forget(int fd) noexcept; // call before closing a watched fd

private:
    struct Detached;
    struct Watch {
        std::coroutine_handle<> reader, writer;
        bool registered = false;
    };

    static Detached detach(Task<> task);
    void watch(int fd, Event event, std::coroutine_handle<> h);
    void arm(int fd, Watch &w);
    bool waiting() const noexcept;
    void close_fds() noexcept;

    int epoll_fd_ = -1;
    int wake_fd_ = -1;
    std::atomic<bool> stopped_{false};
    std::unordered_map<int, Watch> watches_;
    std::unordered_set<void *> roots_;
};

} // namespace ieum
