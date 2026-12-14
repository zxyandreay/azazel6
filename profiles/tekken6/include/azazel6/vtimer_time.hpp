#pragma once

#include <cstdint>
#include <limits>

namespace azazel6::vtimer_time {

inline constexpr std::uint32_t kUnknownVtid = 0x800201BEu;
inline constexpr std::uint32_t kIllegalArgument = 0x800200D2u;

// SceKernelSysClock is an in/out pair of low and high 32-bit words. Keep the
// pinned PortableKit VTimer as the sole owner of time and handler state.
template <typename Memory, typename Timer>
std::uint32_t set_time(Memory &memory, Timer *timer, std::uint64_t now_us,
                       std::uint32_t clock_address) {
    if (timer == nullptr) return kUnknownVtid;
    if ((clock_address & 3u) != 0u || !memory.contains(clock_address, 8u))
        return kIllegalArgument;

    std::uint64_t old_us = timer->accumulated_us;
    if (timer->active) {
        if (now_us < timer->base_us) return kIllegalArgument;
        const auto elapsed = now_us - timer->base_us;
        if (elapsed > std::numeric_limits<std::uint64_t>::max() - old_us)
            return kIllegalArgument;
        old_us += elapsed;
    }
    const auto requested_us = static_cast<std::uint64_t>(memory.load32(clock_address)) |
                              (static_cast<std::uint64_t>(memory.load32(clock_address + 4u)) << 32u);
    memory.store32(clock_address, static_cast<std::uint32_t>(old_us));
    memory.store32(clock_address + 4u, static_cast<std::uint32_t>(old_us >> 32u));
    timer->accumulated_us = requested_us;
    timer->base_us = now_us;
    return 0u;
}

// PSP StopVTimer reports whether a running timer was stopped. The pinned
// kernel owns both the timer and virtual clock; retain elapsed time there.
template <typename Timer>
std::uint32_t stop(Timer *timer, std::uint64_t now_us) {
    if (timer == nullptr) return kUnknownVtid;
    if (!timer->active) return 0u;
    if (now_us < timer->base_us) return kIllegalArgument;
    const auto elapsed = now_us - timer->base_us;
    if (elapsed > std::numeric_limits<std::uint64_t>::max() - timer->accumulated_us)
        return kIllegalArgument;
    timer->accumulated_us += elapsed;
    timer->active = false;
    return 1u;
}

template <typename Memory, typename Timer>
std::uint32_t get_time(Memory &memory, const Timer *timer, std::uint64_t now_us,
                       std::uint32_t clock_address) {
    if (timer == nullptr) return kUnknownVtid;
    if ((clock_address & 3u) != 0u || !memory.contains(clock_address, 8u))
        return kIllegalArgument;
    std::uint64_t value = timer->accumulated_us;
    if (timer->active) {
        if (now_us < timer->base_us) return kIllegalArgument;
        const auto elapsed = now_us - timer->base_us;
        if (elapsed > std::numeric_limits<std::uint64_t>::max() - value)
            return kIllegalArgument;
        value += elapsed;
    }
    memory.store32(clock_address, static_cast<std::uint32_t>(value));
    memory.store32(clock_address + 4u, static_cast<std::uint32_t>(value >> 32u));
    return 0u;
}

} // namespace azazel6::vtimer_time
