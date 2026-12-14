#include "azazel6/vtimer_time.hpp"

#include <cstdint>
#include <limits>
#include <map>

#define CHECK(condition) do { if (!(condition)) return __LINE__; } while (false)

struct Memory {
    std::map<std::uint32_t, std::uint32_t> words;
    bool contains(std::uint32_t at, unsigned size) const {
        return size == 8u && at >= 0x08000000u && at <= 0x080000F8u;
    }
    std::uint32_t load32(std::uint32_t at) const { return words.at(at); }
    void store32(std::uint32_t at, std::uint32_t value) { words[at] = value; }
};

struct Timer {
    bool active{};
    std::uint64_t base_us{};
    std::uint64_t accumulated_us{};
};

int main() {
    using namespace azazel6::vtimer_time;
    constexpr std::uint32_t clock = 0x08000020u;
    Memory memory;
    memory.words[clock] = 123u;
    memory.words[clock + 4u] = 1u;
    const auto missing = set_time<Memory, Timer>(memory, nullptr, 1000u, clock);
    CHECK(missing == kUnknownVtid);
    CHECK(memory.words.at(clock) == 123u);

    Timer stopped{false, 0u, 0x123456789ULL};
    CHECK(set_time(memory, &stopped, 1000u, 0u) == kIllegalArgument);
    CHECK(set_time(memory, &stopped, 1000u, clock + 2u) == kIllegalArgument);
    CHECK(set_time(memory, &stopped, 1000u, 0xFFFFFFFCu) == kIllegalArgument);
    CHECK(stopped.accumulated_us == 0x123456789ULL);
    CHECK(memory.words.at(clock) == 123u);
    CHECK(set_time(memory, &stopped, 1000u, clock) == 0u);
    CHECK(stopped.accumulated_us == 0x10000007BULL);
    CHECK(stopped.base_us == 1000u);
    CHECK(memory.words.at(clock) == 0x23456789u);
    CHECK(memory.words.at(clock + 4u) == 1u);

    Timer running{true, 1000u, 500u};
    memory.words[clock] = 0u;
    memory.words[clock + 4u] = 0u;
    CHECK(set_time(memory, &running, 1250u, clock) == 0u);
    CHECK(memory.words.at(clock) == 750u);
    CHECK(memory.words.at(clock + 4u) == 0u);
    CHECK(running.accumulated_us == 0u);
    CHECK(running.base_us == 1250u);

    Timer invalid_clock{true, 2000u, 500u};
    CHECK(set_time(memory, &invalid_clock, 1500u, clock) == kIllegalArgument);
    CHECK(invalid_clock.accumulated_us == 500u);
    Timer overflow{true, 0u, std::numeric_limits<std::uint64_t>::max()};
    CHECK(set_time(memory, &overflow, 1u, clock) == kIllegalArgument);
    CHECK(overflow.accumulated_us == std::numeric_limits<std::uint64_t>::max());
    CHECK(memory.words.at(clock) == 750u);

    CHECK(stop<Timer>(nullptr, 1000u) == kUnknownVtid);
    Timer already_stopped{false, 20u, 123u};
    CHECK(stop(&already_stopped, 1000u) == 0u);
    CHECK(already_stopped.accumulated_us == 123u);
    Timer stop_running{true, 1000u, 500u};
    CHECK(stop(&stop_running, 1250u) == 1u);
    CHECK(!stop_running.active);
    CHECK(stop_running.accumulated_us == 750u);
    CHECK(stop(&stop_running, 2000u) == 0u);
    CHECK(stop_running.accumulated_us == 750u);
    Timer stop_clock_error{true, 2000u, 500u};
    CHECK(stop(&stop_clock_error, 1500u) == kIllegalArgument);
    CHECK(stop_clock_error.active && stop_clock_error.accumulated_us == 500u);
    Timer stop_overflow{true, 0u, std::numeric_limits<std::uint64_t>::max()};
    CHECK(stop(&stop_overflow, 1u) == kIllegalArgument);
    CHECK(stop_overflow.active && stop_overflow.accumulated_us == std::numeric_limits<std::uint64_t>::max());

    memory.words[clock] = 77u;
    memory.words[clock + 4u] = 88u;
    CHECK((get_time<Memory, Timer>(memory, nullptr, 1000u, clock) == kUnknownVtid));
    CHECK(get_time(memory, &already_stopped, 1000u, 0u) == kIllegalArgument);
    CHECK(get_time(memory, &already_stopped, 1000u, clock + 2u) == kIllegalArgument);
    CHECK(get_time(memory, &already_stopped, 1000u, 0xFFFFFFFCu) == kIllegalArgument);
    CHECK(memory.words.at(clock) == 77u && memory.words.at(clock + 4u) == 88u);
    CHECK(get_time(memory, &already_stopped, 1000u, clock) == 0u);
    CHECK(memory.words.at(clock) == 123u && memory.words.at(clock + 4u) == 0u);
    CHECK(get_time(memory, &stop_running, 2000u, clock) == 0u);
    CHECK(memory.words.at(clock) == 750u && memory.words.at(clock + 4u) == 0u);
    Timer get_running{true, 1000u, 0x100000000ULL};
    CHECK(get_time(memory, &get_running, 1500u, clock) == 0u);
    CHECK(memory.words.at(clock) == 500u && memory.words.at(clock + 4u) == 1u);
    Timer get_clock_error{true, 2000u, 500u};
    CHECK(get_time(memory, &get_clock_error, 1500u, clock) == kIllegalArgument);
    Timer get_overflow{true, 0u, std::numeric_limits<std::uint64_t>::max()};
    CHECK(get_time(memory, &get_overflow, 1u, clock) == kIllegalArgument);
    CHECK(memory.words.at(clock) == 500u && memory.words.at(clock + 4u) == 1u);
}
