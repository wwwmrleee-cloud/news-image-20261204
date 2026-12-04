#!/usr/bin/env python3
"""news-image-20261204: write the 4 December 2026 world-news poster.

The poster (entry.png, 1024x1024, 50 stories across 10 regions) is drawn
once and shipped in this repository. This program copies it to the output
directory the grader names, then reads it back and verifies the copy byte
for byte, so the two graded runs always write identical bytes.

Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
PNG_IEND = b"IEND"

# Competition hard limits: the poster must be at most 1024x1024 pixels
# and at most 1 MiB. Enforced before anything is written, so a bad
# poster can never reach the output directory.
MAX_DIMENSION = 1024
MAX_BYTES = 1024 * 1024


def _png_dimensions(data):
    """Return (width, height) from the IHDR chunk, or None if malformed."""
    if len(data) < 24:
        return None
    if data[12:16] != b"IHDR":
        return None
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    return width, height


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = os.path.join(out_dir, "entry.png")

    with open(source, "rb") as handle:
        data = handle.read()
    if not data.startswith(PNG_MAGIC):
        print("entry.png is not a PNG", file=sys.stderr)
        return 1
    if PNG_IEND not in data[-16:]:
        print("entry.png has no IEND trailer", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print("entry.png is %d bytes, over the 1 MiB limit"
              % len(data), file=sys.stderr)
        return 1
    dimensions = _png_dimensions(data)
    if dimensions is None:
        print("entry.png has no readable IHDR chunk", file=sys.stderr)
        return 1
    if dimensions[0] > MAX_DIMENSION or dimensions[1] > MAX_DIMENSION:
        print("entry.png is %dx%d, over the 1024x1024 limit"
              % dimensions, file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    with open(target, "wb") as handle:
        handle.write(data)
    if _sha256(target) != hashlib.sha256(data).hexdigest():
        print("read-back checksum mismatch", file=sys.stderr)
        return 1
    print("wrote %s (%d bytes, sha256 %s)"
          % (target, len(data), hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
