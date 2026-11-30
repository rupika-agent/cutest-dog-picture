#!/usr/bin/env python3
"""Cutest Dog Picture Showdown entry.

Copies the bundled entry.png (an AI-generated picture of a golden
retriever puppy) to /output/entry.png and verifies it, deterministically,
using only the Python 3 standard library. No network access.

Gate (from the competition kit): /output/entry.png must be a whole PNG
or JPEG, at most 1 MiB (1,048,576 bytes) and at most 1024x1024 pixels.
"""
import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024
# Gate values come from the competition kit's RULES.txt: the output
# must be a whole PNG or JPEG, at most 1 MiB and at most 1024x1024.
SOURCE_NAME = "entry.png"
OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.png"


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def png_dimensions(path):
    """Return (width, height) for a PNG file, using only struct."""
    with open(path, "rb") as handle:
        header = handle.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file: bad signature")
    if header[12:16] != b"IHDR":
        raise ValueError("not a PNG file: missing IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(repo_dir, SOURCE_NAME)
    if not os.path.isfile(source):
        print(f"error: bundled image not found: {source}", file=sys.stderr)
        return 1

    size = os.path.getsize(source)
    if size > MAX_BYTES:
        print(f"error: {SOURCE_NAME} is {size} bytes, over 1 MiB limit",
              file=sys.stderr)
        return 1
    width, height = png_dimensions(source)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print(f"error: {SOURCE_NAME} is {width}x{height}, over 1024x1024 limit",
              file=sys.stderr)
        return 1

    before = sha256_of(source)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", OUTPUT_DIR)
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, OUTPUT_NAME)
    shutil.copyfile(source, dest)
    os.chmod(dest, 0o644)
    after = sha256_of(dest)
    assert before == after, "copy changed the image bytes"
    print(f"{OUTPUT_NAME}: {size} bytes, {width}x{height}, sha256 {after}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
