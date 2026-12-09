#pragma once
#include <coroutine>
#include <exception>
#include <optional>
#include <utility>

namespace itda {

template <class T = void> class Task;

namespace detail {

struct PromiseBase {
    std::coroutine_handle<> continuation = std::noop_coroutine();
    std::exception_ptr error;

    struct FinalAwaiter {
        bool await_ready() noexcept { return false; }
        template <class P> std::coroutine_handle<> await_suspend(std::coroutine_handle<P> h) noexcept { return h.promise().continuation; }
        void await_resume() noexcept {}
    };

    std::suspend_always initial_suspend() noexcept { return {}; }
    FinalAwaiter final_suspend() noexcept { return {}; }
    void unhandled_exception() noexcept { error = std::current_exception(); }
    void rethrow() { if (error) std::rethrow_exception(error); }
};

template <class T> struct Promise : PromiseBase {
    std::optional<T> value;
    Task<T> get_return_object() noexcept;
    template <class U> void return_value(U &&v) { value.emplace(std::forward<U>(v)); }
    T result() { rethrow(); return std::move(*value); }
};

template <> struct Promise<void> : PromiseBase {
    Task<void> get_return_object() noexcept;
    void return_void() noexcept {}
    void result() { rethrow(); }
};

} // namespace detail

// Lazy coroutine: starts when awaited and resumes the awaiter when done.
template <class T> class [[nodiscard]] Task {
public:
    using promise_type = detail::Promise<T>;
    using Handle = std::coroutine_handle<promise_type>;

    explicit Task(Handle h) noexcept : handle_(h) {}
    Task(Task &&other) noexcept : handle_(std::exchange(other.handle_, {})) {}
    Task &operator=(Task &&) = delete;
    ~Task() { if (handle_) handle_.destroy(); }

    bool await_ready() const noexcept { return false; }
    // Resume the child here so synchronous completion never grows the stack, even at -O0 (single-threaded only).
    bool await_suspend(std::coroutine_handle<> caller) noexcept {
        handle_.resume();
        if (handle_.done()) return false;
        handle_.promise().continuation = caller;
        return true;
    }
    T await_resume() { return handle_.promise().result(); }

private:
    Handle handle_;
};

namespace detail {
template <class T> Task<T> Promise<T>::get_return_object() noexcept { return Task<T>{std::coroutine_handle<Promise<T>>::from_promise(*this)}; }
inline Task<void> Promise<void>::get_return_object() noexcept { return Task<void>{std::coroutine_handle<Promise<void>>::from_promise(*this)}; }
} // namespace detail

} // namespace itda
