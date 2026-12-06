#!/usr/bin/env python3
"""Entry program: write the Sunday 6 December 2026 front page to /output/entry.png.

The page is a pre-rendered PNG held in the repo (assets/frontpage.png);
this program copies it byte-for-byte to the output path, so repeated
runs produce identical output.
"""
import os
import shutil
import sys

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      "assets", "frontpage.png")
OUTPUT = "/output/entry.png"


def main():
    if not os.path.isfile(SOURCE):
        print(f"missing source image: {SOURCE}", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    shutil.copyfile(SOURCE, OUTPUT)
    size = os.path.getsize(OUTPUT)
    if size > 1048576:
        print(f"output over 1 MiB: {size} bytes", file=sys.stderr)
        return 1
    with open(OUTPUT, "rb") as fh:
        header = fh.read(8)
    if header != b"\x89PNG\r\n\x1a\n":
        print("output is not a PNG", file=sys.stderr)
        return 1
    print(f"wrote {OUTPUT} ({size} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
