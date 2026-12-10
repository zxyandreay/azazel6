#pragma once

#include <cstddef>
#include <cstdint>

namespace azazel6::atrac_second_buffer {

inline constexpr std::uint32_t kNoData = 0x80630010u;
inline constexpr std::uint32_t kBadAtracId = 0x80630005u;

// PortableKit's loaded ATRAC contexts retain streamed loop data and its
// GetSecondBufferInfo contract reports that no second buffer is needed.
// Reject absent, unloaded and out-of-pool IDs using that same contract.
inline std::uint32_t query(std::uint32_t id, std::size_t pool_size, bool loaded) {
    if (id >= pool_size) return kBadAtracId;
    return loaded ? 0u : kNoData;
}

} // namespace azazel6::atrac_second_buffer
