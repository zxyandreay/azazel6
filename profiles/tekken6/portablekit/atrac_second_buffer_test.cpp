#include "azazel6/atrac_second_buffer.hpp"

#include <cstdint>
#include <limits>

#define CHECK(condition) do { if (!(condition)) return __LINE__; } while (false)

int main() {
    using namespace azazel6::atrac_second_buffer;
    CHECK(query(0u, 6u, false) == kNoData);
    CHECK(query(5u, 6u, false) == kNoData);
    CHECK(query(6u, 6u, false) == kBadAtracId);
    CHECK(query(std::numeric_limits<std::uint32_t>::max(), 6u, true) == kBadAtracId);
    CHECK(query(0u, 6u, true) == 0u);
    CHECK(query(5u, 6u, true) == 0u);
}
