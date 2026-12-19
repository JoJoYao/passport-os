#!/usr/bin/env python3
"""Deterministically gzip the tracked city catalog for firmware embedding.

``main/apps/home/cities.json`` is the source of truth.  The tracked legacy
``cities.json.gz`` next to it is intentionally not read: CMake invokes this
script to create ``cities.json.gz`` in the build directory, so a stale or
unpushable binary in the source tree can never be embedded.
"""

import argparse
import gzip
import io
import json
from pathlib import Path


def catalog_payload(source: Path) -> bytes:
    payload = source.read_bytes()
    # The tracked JSON ends with one newline for POSIX-friendly diffs.  The
    # firmware payload historically omits that newline; preserve those exact
    # decompressed bytes while treating cities.json as the source of truth.
    if payload.endswith(b"\n"):
        payload = payload[:-1]
    json.loads(payload.decode("utf-8"))
    return payload


def deterministic_gzip(payload: bytes) -> bytes:
    compressed = io.BytesIO()
    with gzip.GzipFile(
        filename="", fileobj=compressed, mode="wb", compresslevel=9, mtime=0
    ) as writer:
        writer.write(payload)
    return compressed.getvalue()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()

    compressed = deterministic_gzip(catalog_payload(args.source))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    # Write via a sibling temporary file so an interrupted build cannot leave
    # a truncated gzip at the path consumed by target_add_binary_data.
    temporary = args.output.with_name(args.output.name + ".tmp")
    temporary.write_bytes(compressed)
    temporary.replace(args.output)


if __name__ == "__main__":
    main()
