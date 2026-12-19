#pragma once
#include "radio_player.h"

// Taiwan-only radio: no non-Taiwan station is a built-in default.  The single
// placeholder is replaced by Radio Browser results for the selected Taiwan
// county/city (countrycode=TW) as soon as catalog discovery completes.
inline constexpr RadioStation kRadioPresets[] = {
#ifdef PASSPORT_RADIO_HLS_TEST
    {"經濟之聲", "HLS測試 · TS/AAC", "http://ngcdn002.cnr.cn/live/jjzs/index.m3u8", 0},
    {"華語金曲", "HLS測試 · AAC分片", "http://ls.qingting.fm/live/3412131.m3u8?bitrate=64", 0},
    {"鳳凰資訊", "HLS測試 · TS/AAC", "http://playtv-live.ifeng.com/live/06OLEEWQKN4_audio.m3u8", 0},
    {"SomaFM", "美國 · MP3測試", "https://ice6.somafm.com/groovesalad-128-mp3", 0},
    {"MANGORADIO", "德國 · MP3測試", "https://mangoradio.stream.laut.fm/mangoradio", 0},
#else
    {"台灣電台", "正在尋找本機電台", "", 0},
#endif
};
