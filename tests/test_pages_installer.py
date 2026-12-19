"""GitHub Pages installer manifests, offsets and same-origin assets."""

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

with tempfile.TemporaryDirectory(prefix="passport-pages-") as temporary:
    base = Path(temporary)
    firmware = base / "firmware"
    site = base / "_site"
    firmware.mkdir()
    app = b"app-image" * 1024
    full = b"full-image" * 2048
    (firmware / "passport-os.bin").write_bytes(app)
    (firmware / "FoloToy-AI-Passport-full.bin").write_bytes(full)

    subprocess.run(
        [
            sys.executable,
            str(ROOT / "tools/prepare_pages_installer.py"),
            "--firmware-dir",
            str(firmware),
            "--output",
            str(site),
            "--version",
            "v-test-zh-tw",
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )

    app_manifest = json.loads((site / "manifest-app.json").read_text(encoding="utf-8"))
    full_manifest = json.loads((site / "manifest-full.json").read_text(encoding="utf-8"))
    assert app_manifest["version"] == "v-test-zh-tw"
    assert app_manifest["new_install_prompt_erase"] is True
    assert app_manifest["builds"] == [
        {
            "chipFamily": "ESP32-C3",
            "parts": [{"path": "passport-os-zh-tw-app.bin", "offset": 0x10000}],
        }
    ]
    assert full_manifest["new_install_prompt_erase"] is False
    assert full_manifest["builds"] == [
        {
            "chipFamily": "ESP32-C3",
            "parts": [{"path": "passport-os-zh-tw-full.bin", "offset": 0}],
        }
    ]
    assert (site / "passport-os-zh-tw-app.bin").read_bytes() == app
    assert (site / "passport-os-zh-tw-full.bin").read_bytes() == full
    sums = (site / "SHA256SUMS.txt").read_text(encoding="utf-8")
    assert f"{hashlib.sha256(app).hexdigest()}  passport-os-zh-tw-app.bin" in sums
    assert f"{hashlib.sha256(full).hexdigest()}  passport-os-zh-tw-full.bin" in sums
    assert (site / "version.txt").read_text(encoding="utf-8") == "v-test-zh-tw\n"

    html = (site / "index.html").read_text(encoding="utf-8")
    for required in (
        'lang="zh-TW"',
        'manifest="manifest-app.json"',
        'manifest="manifest-full.json"',
        "Erase device",
        "未勾選",
        "0x10000",
        "0x0",
        "USB JTAG/serial debug unit",
        "8 MiB 整片備份",
        "esp-web-tools@10.5.2",
    ):
        assert required in html, required
    assert "releases/download" not in html

workflow = (ROOT / ".github/workflows/pages-installer.yml").read_text(encoding="utf-8")
for required in (
    "- main",
    "- zh-tw",
    'tags:\n      - "v*"',
    "workflow_dispatch:",
    "group: pages-installer",
    "cancel-in-progress: false",
    "github.ref == 'refs/heads/zh-tw'",
    "contains(github.ref_name, 'zh-tw')",
    "contents: read",
    "pages: write",
    "id-token: write",
    "tools/prepare_pages_installer.py",
    "upload-pages-artifact@",
    "deploy-pages@",
    "esp_idf_version: v5.5.3",
):
    assert required in workflow, required
assert "contents: write" not in workflow
# Both artifact upload and deployment are gated; main/manual-from-main builds
# for checking but cannot publish over the zh-tw installer.
assert workflow.count("github.ref == 'refs/heads/zh-tw'") == 2
assert "github.ref == 'refs/heads/main'" not in workflow

print("Pages installer: same-origin manifests, ESP32-C3 offsets, erase prompts, SHA-256 PASS")
