#!/usr/bin/env python3
"""Entrypoint for the news-image-20261204 entry.

Copies poster.png (in this same directory) to /output/entry.png.
Standard library only, no network, deterministic: the bytes written are
exactly the bytes stored in the repository, so two runs are identical.
"""

import hashlib
import os
import sys


def copy_bytes(src, dst):
    digest = hashlib.sha256()
    total = 0
    with open(src, "rb") as fin, open(dst, "wb") as fout:
        while True:
            chunk = fin.read(65536)
            if not chunk:
                break
            digest.update(chunk)
            fout.write(chunk)
            total += len(chunk)
    return total, digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "poster.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    total, sha = copy_bytes(src, dst)
    print(f"wrote {dst} {total} bytes sha256={sha}")


if __name__ == "__main__":
    main()
