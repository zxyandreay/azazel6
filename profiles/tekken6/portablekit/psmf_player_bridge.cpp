// Compile the exact pinned movie-player translation unit once, then add the
// missing game-profile NID against its authoritative private Player table.
// CMake replaces the original source entry and verifies the pinned checkout.
#include "hle/hle_psmfplayer.cpp"
#include "azazel6/psmf_pts.hpp"

namespace portablekit {

void register_azazel6_psmf_pts(HleRegistrar &hle) {
    if (!movie::AvcDecoder::available()) return;
    static_assert(azazel6::psmf_pts::kInvalidStatus == player_error::kInvalidStatus);
    static_assert(azazel6::psmf_pts::kNoMoreData == player_error::kNoMoreData);
    static_assert(azazel6::psmf_pts::kIllegalArgument == player_error::kIllegalArgument);
    hle.bind("scePsmfPlayer", 0x3ED62233u, [](Runtime &rt, AllegrexContext &ctx) {
        auto &memory = rt.memory();
        const Player *player = find_player(memory, arg(ctx, 0));
        const azazel6::psmf_pts::PlayerView view{
            player != nullptr,
            player != nullptr ? player->status : 0u,
            player != nullptr && player->picture.has_value(),
            player != nullptr ? player->picture_pts : -1,
        };
        const auto result = azazel6::psmf_pts::write_current_pts(memory, view, arg(ctx, 1));
        finish_traced(ctx, "scePsmfPlayerGetCurrentPts", result,
                      result == 0u ? "pts=" + std::to_string(view.picture_pts) : "", 2u);
    });
}

} // namespace portablekit
