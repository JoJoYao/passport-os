#pragma once

#include "lvgl.h"

#ifdef __cplusplus
extern "C" {
#endif

// Type roles are recorded in DESIGN.md (Typography). Every font here is linked;
// do not add one without a role there.

// Body (正文): 7,350-glyph Noto Sans CJK TC 16px subset, 2bpp. It retains the
// previous Simplified repertoire and adds Traditional equivalents, fixed UI
// characters and city names, so Traditional UI/Muse replies and dynamic
// Simplified catalog text both render. See tools/generate_zh_tw_fonts.py and
// NotoSansCJK-OFL.txt. Top-bar app names, body text, lists, key hints and all
// dynamic text use this font. 2bpp is a flash budget decision.
LV_FONT_DECLARE(buddy_font_16);
// Title (標題): 761-glyph Noto Sans CJK TC 20px/4bpp subset for static titles.
// Missing glyphs fall back to the 16px body font, so new title text must add
// its glyphs; regenerate with tools/generate_zh_tw_fonts.py.
LV_FONT_DECLARE(ui_font_20);
// Display readout (大讀數): Montserrat 32 digits, '.', ':', space and "NET",
// copied from LVGL's built-in font by tools/gen_digit_font.py.
LV_FONT_DECLARE(ui_digits_32);
// Six additional Traditional 20px glyphs (番茄專注休息), with ui_font_20 fallback.
LV_FONT_DECLARE(pomodoro_font_20);
// Hero readout (特大讀數): digits and colon only; do not link the full
// Montserrat 48px repertoire.
LV_FONT_DECLARE(pomodoro_digits_48);

#ifdef __cplusplus
}
#endif
