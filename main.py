#!/usr/bin/env python3
"""Entrypoint for make.fun news-image-20261127.

Copies the pre-rendered entry.png (built by build_image.py in this
repository) into the output directory named by MAKEFUN_OUTPUT_DIR
(default /output). Deterministic, no network, stdlib only.
"""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    data = (HERE / "entry.png").read_bytes()
    (out_dir / "entry.png").write_bytes(data)


if __name__ == "__main__":
    main()
