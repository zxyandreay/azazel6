// Compile the exact pinned ATRAC translation unit once, then bind the missing
// second-buffer query against its authoritative private decoder ID table.
#include "hle/hle_atrac.cpp"
#include "azazel6/atrac_second_buffer.hpp"

namespace portablekit {

void register_azazel6_atrac_second_buffer(HleRegistrar &hle) {
    if (!audio::AtracDecoder::available()) return;
    static_assert(azazel6::atrac_second_buffer::kNoData == atrac_error::kNoData);
    static_assert(azazel6::atrac_second_buffer::kBadAtracId == atrac_error::kBadAtracId);
    hle.bind("sceAtrac3plus", 0xECA32A99u, [](Runtime &, AllegrexContext &ctx) {
        const auto id = arg(ctx, 0);
        const bool loaded = find_context(id) != nullptr;
        const auto result = azazel6::atrac_second_buffer::query(id, kMaxAtracIds, loaded);
        static std::uint32_t logged = 0;
        if (logged++ < 8u)
            std::cout << "[atrac_second_buffer] id=" << id << " loaded=" << loaded
                      << " result=" << psprecomp::hex32(result) << '\n';
        finish_traced(ctx, "sceAtracIsSecondBufferNeeded", result);
    });
}

} // namespace portablekit
