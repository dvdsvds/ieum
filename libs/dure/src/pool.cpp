#include "ieum/dure/pool.hpp"
#include <condition_variable>
#include <cstdio>
#include <deque>
#include <mutex>
#include <stdexcept>
#include <thread>
#include <vector>

namespace ieum::dure {

namespace {

// Owned by the handle and by every worker, so a worker can outlive the last handle.
struct Queue {
    std::mutex mutex;
    std::condition_variable ready;
    std::deque<std::function<void()>> jobs;
    bool closing = false;
};

void work(std::shared_ptr<Queue> queue) {
    std::unique_lock lock(queue->mutex);
    while (true) {
        queue->ready.wait(lock, [&] { return queue->closing || !queue->jobs.empty(); });
        if (queue->jobs.empty()) return; // closing and drained
        auto job = std::move(queue->jobs.front());
        queue->jobs.pop_front();
        lock.unlock();
        try { job(); }
        catch (const std::exception &e) { std::fprintf(stderr, "dure: job failed: %s\n", e.what()); }
        catch (...) { std::fprintf(stderr, "dure: job failed with unknown exception\n"); }
        job = nullptr; // captures are destroyed outside the lock, they may post or drop a Pool
        lock.lock();
    }
}

} // namespace

struct Pool::Workers {
    std::shared_ptr<Queue> queue = std::make_shared<Queue>();
    std::vector<std::thread> threads;

    ~Workers() {
        {
            const std::lock_guard lock(queue->mutex);
            queue->closing = true;
        }
        queue->ready.notify_all();
        for (auto &thread : threads) {
            if (thread.get_id() == std::this_thread::get_id()) thread.detach(); // the last Pool was dropped by a job
            else thread.join();
        }
    }
};

Pool::Pool(std::size_t threads) : workers_(std::make_shared<Workers>()) {
    if (threads == 0) threads = std::max(1u, std::thread::hardware_concurrency());
    for (std::size_t i = 0; i < threads; ++i) workers_->threads.emplace_back(work, workers_->queue); // ~Workers joins them if one fails to start
}

void Pool::post(std::function<void()> job) const {
    if (!job) throw std::invalid_argument("dure: empty job");
    {
        const std::lock_guard lock(workers_->queue->mutex);
        workers_->queue->jobs.push_back(std::move(job));
    }
    workers_->queue->ready.notify_one();
}

std::size_t Pool::size() const noexcept { return workers_->threads.size(); }

} // namespace ieum::dure
