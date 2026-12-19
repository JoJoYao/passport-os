"""Validate the full offline payload and every city glyph, without the Internet."""
import gzip
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, 'tools/generate_city_catalog.py', '--check'], cwd=ROOT, check=True)

# cities.json is the source of truth. Simulate a stale gzip at the build
# output path and prove the CMake helper replaces it deterministically from
# cities.json; the tracked legacy source-tree gzip is never read.
cities_json = ROOT / 'main/apps/home/cities.json'
expected_payload = cities_json.read_bytes()
assert expected_payload.endswith(b'\n')
expected_payload = expected_payload[:-1]
with tempfile.TemporaryDirectory(prefix='passport-cities-') as temporary:
    generated_gz = Path(temporary) / 'cities.json.gz'
    generated_gz.write_bytes(b'stale gzip that must not be embedded')
    command = [
        sys.executable,
        str(ROOT / 'tools/gzip_city_catalog.py'),
        str(cities_json),
        str(generated_gz),
    ]
    subprocess.run(command, cwd=ROOT, check=True)
    first = generated_gz.read_bytes()
    subprocess.run(command, cwd=ROOT, check=True)
    assert generated_gz.read_bytes() == first, 'city gzip is not deterministic'
    assert first[4:8] == b'\0\0\0\0', 'gzip mtime must be zero'
    raw = gzip.decompress(first)
assert raw == expected_payload
rows = json.loads(raw)
assert rows == json.loads(cities_json.read_text('utf-8'))

cmake = (ROOT / 'main/CMakeLists.txt').read_text('utf-8')
assert 'EMBED_FILES "apps/home/cities.json.gz"' not in cmake
assert 'set(cities_gz "${CMAKE_CURRENT_BINARY_DIR}/cities.json.gz")' in cmake
assert 'tools/gzip_city_catalog.py' in cmake
assert 'target_add_binary_data(${COMPONENT_LIB} "${cities_gz}" BINARY)' in cmake
home_upload = (ROOT / 'main/apps/home/home_upload.cc').read_text('utf-8')
assert '_binary_cities_json_gz_start' in home_upload
assert '_binary_cities_json_gz_end' in home_upload
expected = {
    "臺北市", "新北市", "桃園市", "臺中市", "臺南市", "高雄市", "基隆市",
    "新竹市", "嘉義市", "宜蘭縣", "新竹縣", "苗栗縣", "彰化縣", "南投縣",
    "雲林縣", "嘉義縣", "屏東縣", "花蓮縣", "臺東縣", "澎湖縣", "金門縣",
    "連江縣（馬祖）",
}
assert len(rows) == 22
assert {r[1] for r in rows} == expected
assert {r[6] for r in rows} == {"TW"}
assert len({r[0] for r in rows}) == 22
assert all(21.5 <= r[2] <= 26.5 and 117.5 <= r[3] <= 122.5 for r in rows)
for key, maximum in ((1, 47), (4, 31), (5, 47)):
    assert all(len(r[key].encode("utf-8")) <= maximum for r in rows)
glyphs = {int(c, 16) for c in re.findall(r"/\* U\+([0-9A-Fa-f]{4,6})",
                                     (ROOT / "main/fonts/buddy_font_16.c").read_text("utf-8"))}
missing = {c for r in rows for c in r[1] + r[4] + r[5] if ord(c) not in glyphs}
assert not missing, f"missing city glyphs: {missing}"
by_name = {r[1]: r for r in rows}
assert by_name["連江縣（馬祖）"][5] == "馬祖"
assert by_name["新竹市"][2] < by_name["新竹縣"][2]
assert by_name["嘉義市"][3] > by_name["嘉義縣"][3]
assert by_name["桃園市"][5] == "桃園"
radio = (ROOT / "main/apps/radio/radio_cities.inc").read_text("utf-8")
assert radio.count('{"') == 22
assert all(name in radio for name in expected)
assert "北京" not in radio and "廣東" not in radio
phone = (ROOT / "main/apps/home/phone_setup.html").read_text("utf-8")
assert "全部地區" in phone and "篩選台灣地區" in phone
assert "省份" not in phone and "廣東" not in phone and "北京" not in phone
assert "const country_code='TW'" in phone
assert "normalizePlace" in phone and "馬祖" in phone
radio_ui = (ROOT / "main/apps/radio/radio_ui.cc").read_text("utf-8")
assert "臺北市" in radio_ui and "北京" not in radio_ui and "上海" not in radio_ui
presets = (ROOT / "main/apps/radio/radio_presets.h").read_text("utf-8")
normal = presets.split("#else", 1)[1]
assert "台灣電台" in normal and "中國之聲" not in normal
print("Offline catalog: 22 Taiwan counties/cities, deterministic gzip, glyphs: PASS")
