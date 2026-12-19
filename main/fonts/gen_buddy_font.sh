#!/usr/bin/env bash
set -euo pipefail

# Historical entry point. The Taiwan Traditional Chinese subsets are now
# generated together so body, title and pomodoro glyphs stay in sync.
# Usage:
#   main/fonts/gen_buddy_font.sh /path/to/NotoSansCJK-Regular.ttc
if [[ $# -ne 1 ]]; then
  echo "usage: $0 /path/to/NotoSansCJK-Regular.ttc" >&2
  exit 2
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
exec python3 "$ROOT/tools/generate_zh_tw_fonts.py" --font "$1"
