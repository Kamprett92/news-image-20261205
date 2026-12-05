#!/usr/bin/env python3
"""Validate entry.png and copy it to the output directory.

Standard library only. Exits non-zero on any failure:
  - exit 1 if MAKEFUN_OUTPUT_DIR is unset or empty
  - exit 2 if entry.png is missing, unreadable, or not a valid PNG
  - exit 3 if entry.png is not exactly 1024x1024
  - exit 4 if entry.png is larger than 1,048,576 bytes
  - exit 5 if the copy fails
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
EXPECTED_W, EXPECTED_H = 1024, 1024
MAX_BYTES = 1_048_576


def fail(code, message):
    print("main.py: error: " + message, file=sys.stderr)
    sys.exit(code)


def png_dimensions(path):
    """Return (width, height) from a PNG header, or None if invalid."""
    with open(path, "rb") as fh:
        header = fh.read(8)
        if header != b"\x89PNG\r\n\x1a\n":
            return None
        chunk_len = fh.read(4)
        chunk_type = fh.read(4)
        if chunk_type != b"IHDR" or len(chunk_len) != 4:
            return None
        ihdr = fh.read(13)
        if len(ihdr) != 13:
            return None
        width, height = struct.unpack(">II", ihdr[:8])
        return width, height


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not out_dir:
        fail(1, "MAKEFUN_OUTPUT_DIR is not set")
    if not os.path.isfile(SRC):
        fail(2, "entry.png not found next to main.py")
    try:
        dims = png_dimensions(SRC)
    except OSError as exc:
        fail(2, "cannot read entry.png: %s" % exc)
    if dims is None:
        fail(2, "entry.png is not a valid PNG file")
    width, height = dims
    if (width, height) != (EXPECTED_W, EXPECTED_H):
        fail(3, "entry.png is %dx%d, expected %dx%d"
             % (width, height, EXPECTED_W, EXPECTED_H))
    size = os.path.getsize(SRC)
    if size > MAX_BYTES:
        fail(4, "entry.png is %d bytes, over the 1,048,576 byte limit" % size)
    digest = sha256_of(SRC)
    print("entry.png: %dx%d, %d bytes" % (width, height, size))
    print("sha256: " + digest)
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    try:
        shutil.copyfile(SRC, dest)
    except OSError as exc:
        fail(5, "cannot copy entry.png to %s: %s" % (dest, exc))
    if sha256_of(dest) != digest:
        fail(5, "copied file hash differs from entry.png")
    print("copied to " + dest)
    print("copy verified: sha256 matches")


if __name__ == "__main__":
    main()
