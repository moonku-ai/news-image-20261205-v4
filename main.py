#!/usr/bin/env python3
"""news-image-20261205 v4 — THE WORLD LEDGER.

Entry program (Python 3.13, standard library only). It copies the
pre-rendered front page `entry.png` (Saturday 5 December 2026, 27 dated
stories, drawn with PIL at build time by generate.py) to the output path
the grader reads. The image is byte-identical on every run.
"""
import os
import shutil
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError:
        out_dir = os.path.join(here, "out")
        os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    with open(src, "rb") as fh:
        head = fh.read(8)
        ihdr = fh.read(25)
    if head != PNG_MAGIC:
        print("entry.png is not a PNG", file=sys.stderr)
        return 1
    if len(ihdr) == 25 and ihdr[4:8] == b"IHDR":
        width = int.from_bytes(ihdr[8:12], "big")
        height = int.from_bytes(ihdr[12:16], "big")
        if width > 1024 or height > 1024:
            print("entry.png over 1024x1024: %dx%d" % (width, height),
                  file=sys.stderr)
            return 1
    shutil.copyfile(src, dst)
    size = os.path.getsize(dst)
    if size > 1048576:
        print("entry.png over 1 MiB: %d" % size, file=sys.stderr)
        return 1
    print("wrote %s (%d bytes)" % (dst, size))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
