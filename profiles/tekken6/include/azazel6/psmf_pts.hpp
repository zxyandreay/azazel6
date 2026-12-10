#pragma once

#include <cstdint>
#include <limits>

namespace azazel6::psmf_pts {

inline constexpr std::uint32_t kInvalidStatus = 0x80616001u;
inline constexpr std::uint32_t kNoMoreData = 0x8061600Cu;
inline constexpr std::uint32_t kIllegalArgument = 0x800200D2u;

struct PlayerView {
    bool exists{};
    std::uint32_t status{};
    bool has_picture{};
    std::int64_t picture_pts{-1};
};

template <typename Memory>
std::uint32_t write_current_pts(Memory &memory, const PlayerView player, std::uint32_t output) {
    if (!player.exists || player.status < 0x2u) return kInvalidStatus;
    if (!player.has_picture || player.picture_pts < 0) return kNoMoreData;
    if (player.picture_pts > std::numeric_limits<std::uint32_t>::max() || (output & 3u) != 0u ||
        !memory.contains(output, 4u))
        return kIllegalArgument;
    memory.store32(output, static_cast<std::uint32_t>(player.picture_pts));
    return 0u;
}

} // namespace azazel6::psmf_pts
