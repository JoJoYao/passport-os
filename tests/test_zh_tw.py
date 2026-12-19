"""Taiwan Traditional Chinese UI, glyph coverage and matching checks."""

import json
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# All 16 drawer apps retain their functions and use Traditional display names.
registry = (ROOT / "main/launcher/app_registry.cc").read_text(encoding="utf-8")
array = registry.split("const passport_app_t *s_apps[] = {", 1)[1].split("};", 1)[0]
registered = re.findall(r"&g_(\w+)_app", array)
apps = {}
for path in (ROOT / "main").rglob("*.cc"):
    source = path.read_text(encoding="utf-8")
    for match in re.finditer(
        r"const passport_app_t g_(\w+)_app\s*=\s*\{([\s\S]+?)\};", source
    ):
        name = re.search(r'\.name\s*=\s*"([^"]+)"', match[2])
        if name:
            apps[match[1]] = name[1]
expected = [
    "小智 AI", "城市收音機", "網易雲音樂", "QQ音樂", "播客", "聽書",
    "隨身 AI 語音", "Muse", "番茄鐘", "碼錶", "備忘提醒", "文字清單",
    "俄羅斯方塊", "你在狗叫什麼", "聲音跳一跳", "設定",
]
assert [apps[key] for key in registered] == expected

# Phone setup is zh-TW and the catalog is Taiwan's 22 counties/cities only.
phone = (ROOT / "main/apps/home/phone_setup.html").read_text(encoding="utf-8")
assert '<html lang="zh-TW">' in phone
assert "手機設定" in phone and "全部地區" in phone and "省份" not in phone
cities = json.loads((ROOT / "main/apps/home/cities.json").read_text(encoding="utf-8"))
assert len(cities) == 22 and {row[6] for row in cities} == {"TW"}
assert any(row[1] == "臺北市" and row[4] == "北部" and row[5] == "台北" for row in cities)
assert any(row[1] == "連江縣（馬祖）" and row[5] == "馬祖" for row in cities)

# Every Han/fullwidth character in fixed device literals and city display or
# query fields is present in the 16px body font.  This includes 氣, which was
# missing from the previous subset and rendered as a box in Muse replies.
def glyphs(path):
    return {
        chr(int(code, 16))
        for code in re.findall(r"/\* U\+([0-9A-Fa-f]{4,6})", path.read_text(encoding="utf-8"))
    }

body = glyphs(ROOT / "main/fonts/buddy_font_16.c")
title = glyphs(ROOT / "main/fonts/ui_font_20.c")
assert "氣" in body
assert set("".join(expected)) <= title
fixed = set()
for base in (ROOT / "main", ROOT / "components/passport_muse"):
    for path in base.rglob("*"):
        if not path.is_file() or path.suffix not in {".c", ".cc", ".cpp", ".h", ".inc"}:
            continue
        if "fonts" in path.parts or path.name.endswith("_font_20.c"):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        for literal in re.findall(r'"((?:[^"\\]|\\.)*)"', text):
            fixed.update(re.findall(r"[\u3400-\u9fff\uf900-\ufaff\u3000-\u303f\uff00-\uffef]", literal))
for row in cities:
    fixed.update(row[1] + row[4] + row[5])
missing = sorted(fixed - body)
assert not missing, f"missing body glyphs: {''.join(missing)}"

# Matching canonicalizes Traditional/Simplified without rewriting display text.
with tempfile.TemporaryDirectory(prefix="passport-zh-tw-") as temporary:
    source = Path(temporary) / "match.cc"
    executable = Path(temporary) / "match"
    source.write_text(
        """
#include "zh_tw_match.h"
#include <cassert>
#include <cstring>
int main() {
    char out[64];
    zh_tw_canonicalize("經濟之聲", out, sizeof(out));
    assert(!std::strcmp(out, "经济之声"));
    assert(zh_tw_equal("網易雲音樂", "网易云音乐"));
    assert(zh_tw_contains("经济之声北京", "經濟之聲"));
    assert(zh_tw_contains("我的歌單", "歌单"));
    assert(!zh_tw_contains("城市收音機", "网易云"));
    return 0;
}
""",
        encoding="utf-8",
    )
    subprocess.run(
        ["c++", "-std=c++17", "-Wall", "-Wextra", "-Werror", "-Imain",
         str(source), "-o", str(executable)],
        cwd=ROOT,
        check=True,
    )
    subprocess.run([str(executable)], check=True)

print(
    f"zh-TW: 16 app names, phone setup, {len(fixed)} fixed/city characters "
    f"covered by {len(body)} body glyphs (including 氣), matching PASS"
)
