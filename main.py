#!/usr/bin/env python3
"""Deliver the entry image to the output folder.

The image itself is drawn by render.py (kept in this repository as the
readable source of entry.png); this entrypoint only copies the finished
PNG bytes to the output directory. Standard library only, no network,
no clock, no randomness: every run writes identical bytes.
"""
import os


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "entry.png"), "rb") as f:
        data = f.read()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(data)
    os.chmod(out_path, 0o644)


if __name__ == "__main__":
    main()
