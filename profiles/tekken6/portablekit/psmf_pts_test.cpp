#include "azazel6/psmf_pts.hpp"

#include <cstdint>
#include <map>

#define CHECK(condition) do { if (!(condition)) return __LINE__; } while (false)

struct Memory {
    std::map<std::uint32_t, std::uint32_t> words;
    bool contains(std::uint32_t at, unsigned size) const {
        return size == 4u && at >= 0x08000000u && at <= 0x080000FCu && (at & 3u) == 0u;
    }
    void store32(std::uint32_t at, std::uint32_t value) { words[at] = value; }
};

int main() {
    using namespace azazel6::psmf_pts;
    Memory memory;
    constexpr std::uint32_t output = 0x08000020u;
    CHECK(write_current_pts(memory, {}, output) == kInvalidStatus);
    CHECK(write_current_pts(memory, {true, 1u, true, 6006}, output) == kInvalidStatus);
    CHECK(write_current_pts(memory, {true, 4u, false, 6006}, output) == kNoMoreData);
    CHECK(write_current_pts(memory, {true, 4u, true, -1}, output) == kNoMoreData);
    CHECK(memory.words.empty());
    CHECK(write_current_pts(memory, {true, 4u, true, 6006}, 0u) == kIllegalArgument);
    CHECK(write_current_pts(memory, {true, 4u, true, 6006}, 0x080000FEu) == kIllegalArgument);
    CHECK(write_current_pts(memory, {true, 4u, true, 0x100000000LL}, output) == kIllegalArgument);
    CHECK(memory.words.empty());
    CHECK(write_current_pts(memory, {true, 4u, true, 6006}, output) == 0u);
    CHECK(memory.words.at(output) == 6006u);
    CHECK(write_current_pts(memory, {true, 2u, true, 0}, output) == 0u);
    CHECK(memory.words.at(output) == 0u);
}
