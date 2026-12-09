#pragma once
#include "itda/task.hpp"
#include <atomic>
#include <chrono>
#include <cstdint>
#include <map>
#include <unordered_map>
#include <unordered_set>

namespace itda {

using Clock = std::chrono::steady_clock;
using Deadline = Clock::time_point;
inline constexpr Deadline no_deadline = Deadline::max();

// Single-threaded epoll loop; only stop() may be called from another thread.
class EventLoop {
public:
    enum class Event { read, write };

    struct IoAwaiter {
        EventLoop &loop;
        int fd;
        Event event;
        Deadline deadline;
        std::coroutine_handle<> handle{};
        bool timed_out = false;
        bool await_ready() noexcept { return loop.consume(fd, event); } // an edge arrived while nobody waited
        void await_suspend(std::coroutine_handle<> h) { handle = h; loop.watch(*this); }
        bool await_resume() const noexcept { return !timed_out; } // false means the deadline passed
    };

    struct SleepAwaiter {
        EventLoop &loop;
        Deadline deadline;
        bool await_ready() const noexcept { return false; }
        void await_suspend(std::coroutine_handle<> h) { loop.sleepers_.emplace(deadline, h); }
        void await_resume() const noexcept {}
    };

    EventLoop();
    ~EventLoop();
    EventLoop(const EventLoop &) = delete;
    EventLoop &operator=(const EventLoop &) = delete;

    IoAwaiter readable(int fd, Deadline deadline = no_deadline) noexcept { return {*this, fd, Event::read, deadline}; }
    SleepAwaiter sleep_for(std::chrono::milliseconds duration) noexcept { return {*this, Clock::now() + duration}; } // needs no fd
    IoAwaiter writable(int fd, Deadline deadline = no_deadline) noexcept { return {*this, fd, Event::write, deadline}; }

    void spawn(Task<> task); // starts the task now and owns it until it finishes
    void run();              // returns on stop() or when nothing is waiting
    void stop() noexcept;
    void forget(int fd) noexcept; // call before closing a watched fd

private:
    struct Detached;
    using Timers = std::multimap<Deadline, IoAwaiter *>;
    struct Slot {
        IoAwaiter *waiter = nullptr;
        Timers::iterator timer{}; // valid only when timed
        bool timed = false; // kept here because the awaiter may already be destroyed when the slot is released
    };
    struct Watch {
        Slot reader, writer;
        bool registered = false;
        bool read_ready = false, write_ready = false; // edges seen and not yet consumed
        bool read_closed = false, write_closed = false; // peer shutdown or error: stays ready, no new edge will come
    };

    static Detached detach(Task<> task);
    void watch(IoAwaiter &waiter);
    bool consume(int fd, Event event) noexcept;
    IoAwaiter *release(Slot &slot) noexcept;
    int next_timeout() const noexcept;
    void expire();
    void close_fds() noexcept;

    int epoll_fd_ = -1;
    int wake_fd_ = -1;
    std::atomic<bool> stopped_{false};
    std::unordered_map<int, Watch> watches_;
    Timers timers_;
    std::multimap<Deadline, std::coroutine_handle<>> sleepers_;
    std::size_t pending_ = 0;
    std::unordered_set<void *> roots_;
};

} // namespace itda
