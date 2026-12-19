#!/usr/bin/env python3
"""Prepare a same-origin GitHub Pages ESP Web Tools installer.

The firmware binaries and manifests are copied/generated into the Pages site
itself.  ESP Web Tools therefore fetches them from the same origin as the
installer page; it does not depend on GitHub Release asset redirects or CORS.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP_SOURCE = "passport-os.bin"
FULL_SOURCE = "FoloToy-AI-Passport-full.bin"
APP_NAME = "passport-os-zh-tw-app.bin"
FULL_NAME = "passport-os-zh-tw-full.bin"
APP_OFFSET = 0x10000
FULL_OFFSET = 0


def project_version() -> str:
    text = (ROOT / "CMakeLists.txt").read_text(encoding="utf-8")
    match = re.search(r'set\(PROJECT_VER\s+"([^"]+)"\)', text)
    if not match:
        raise SystemExit("PROJECT_VER not found in CMakeLists.txt")
    return match.group(1)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def manifest(name: str, version: str, filename: str, offset: int, prompt_erase: bool) -> dict:
    return {
        "$schema": "https://esphome.github.io/esp-web-tools/manifest.schema.json",
        "name": name,
        "version": version,
        # Passport OS does not answer Improv Serial, so ESP Web Tools treats
        # it as a new installation.  For the app-only upgrade this must be
        # true so the user can leave "Erase device" unchecked and keep data.
        # For the full reinstall it is false: erase is the intended result.
        "new_install_prompt_erase": prompt_erase,
        "new_install_improv_wait_time": 0,
        "builds": [
            {
                "chipFamily": "ESP32-C3",
                "parts": [{"path": filename, "offset": offset}],
            }
        ],
    }


def prepare(firmware_dir: Path, output: Path, version: str) -> dict[str, str]:
    sources = {
        APP_NAME: firmware_dir / APP_SOURCE,
        FULL_NAME: firmware_dir / FULL_SOURCE,
    }
    for name, source in sources.items():
        if not source.is_file() or source.stat().st_size == 0:
            raise SystemExit(f"missing or empty firmware image: {source}")

    output.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "web-installer" / "index.html", output / "index.html")

    hashes: dict[str, str] = {}
    for name, source in sources.items():
        target = output / name
        shutil.copyfile(source, target)
        hashes[name] = sha256(target)

    manifests = {
        "manifest-app.json": manifest(
            "Passport OS 繁體中文（安全升級）", version, APP_NAME, APP_OFFSET, True
        ),
        "manifest-full.json": manifest(
            "Passport OS 繁體中文（完整重裝）", version, FULL_NAME, FULL_OFFSET, False
        ),
    }
    for name, data in manifests.items():
        (output / name).write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    (output / "SHA256SUMS.txt").write_text(
        "".join(f"{hashes[name]}  {name}\n" for name in (APP_NAME, FULL_NAME)),
        encoding="utf-8",
    )
    (output / "version.txt").write_text(version + "\n", encoding="utf-8")
    return hashes


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--firmware-dir", type=Path, default=ROOT / "build/verified-firmware")
    parser.add_argument("--output", type=Path, default=ROOT / "_site")
    parser.add_argument("--version", default=None, help="defaults to CMake PROJECT_VER")
    args = parser.parse_args()
    version = args.version or project_version()
    hashes = prepare(args.firmware_dir, args.output, version)
    print(f"Pages installer: version={version} output={args.output}")
    for name, digest in hashes.items():
        print(f"{digest}  {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
