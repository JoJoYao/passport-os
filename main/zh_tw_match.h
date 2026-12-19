#pragma once

#include <cstddef>
#include <cstring>
#include <strings.h>

// Traditional/Simplified equivalence for *matching only*.
//
// Fixed UI copy is Taiwan Traditional Chinese, but remote music/radio/podcast
// catalogs and Xiaozhi recognition results may use Simplified Chinese.  These
// helpers canonicalize both sides to Simplified before comparison; stored and
// displayed text is never rewritten.
#include "zh_tw_match_table.inc"

inline std::size_t zh_tw_canonicalize(const char *in, char *out, std::size_t capacity) {
    if (!out || capacity == 0) return 0;
    if (!in) in = "";
    std::size_t used = 0;
    while (*in && used + 1 < capacity) {
        const auto first = static_cast<unsigned char>(*in);
        std::size_t length = first < 0x80 ? 1 : first < 0xE0 ? 2 : first < 0xF0 ? 3 : 4;
        if (length > std::strlen(in)) length = 1;
        const char *replacement = in;
        if (length == 3) {
            for (const char *pair = kZhTwMatchPairs; pair[0]; pair += 6) {
                if (!std::memcmp(in, pair, 3)) {
                    replacement = pair + 3;
                    break;
                }
            }
        }
        if (used + length >= capacity) break;
        std::memcpy(out + used, replacement, length);
        used += length;
        in += length;
    }
    out[used] = '\0';
    return used;
}

inline bool zh_tw_equal(const char *a, const char *b) {
    char left[160], right[160];
    zh_tw_canonicalize(a, left, sizeof(left));
    zh_tw_canonicalize(b, right, sizeof(right));
    return !strcasecmp(left, right);
}

inline bool zh_tw_contains(const char *haystack, const char *needle) {
    if (!haystack || !needle || !needle[0]) return false;
    char left[192], right[128];
    zh_tw_canonicalize(haystack, left, sizeof(left));
    zh_tw_canonicalize(needle, right, sizeof(right));
    return right[0] && strcasestr(left, right) != nullptr;
}
