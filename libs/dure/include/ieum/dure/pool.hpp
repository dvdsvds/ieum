#pragma once
#include <cstddef>
#include <functional>
#include <future>
#include <memory>
#include <type_traits>
#include <utility>

namespace ieum::dure {

// A fixed set of worker threads with one FIFO queue. Copies share the same workers, so pass it by value.
// When the last copy goes away, queued jobs are finished first.
class Pool {
public:
    explicit Pool(std::size_t threads = 0); // 0 means one per hardware thread

    void post(std::function<void()> job) const; // runs the job on a worker; an exception it throws is printed and dropped

    // Runs work on a worker; the future holds its result or exception. Waiting inside a job for another job of the same pool can deadlock.
    template <class F> auto submit(F work) const -> std::future<std::invoke_result_t<F &>> {
        using R = std::invoke_result_t<F &>;
        auto task = std::make_shared<std::packaged_task<R()>>(std::move(work));
        auto result = task->get_future();
        post([task] { (*task)(); });
        return result;
    }

    std::size_t size() const noexcept;

private:
    struct Workers;
    std::shared_ptr<Workers> workers_;
};

} // namespace ieum::dure
