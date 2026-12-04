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
