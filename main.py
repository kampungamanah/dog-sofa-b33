#!/usr/bin/env python3
"""Copy artwork.png to /output and verify PNG dimensions (stdlib only)."""
import os, shutil, struct, sys
from pathlib import Path

def main():
    src = Path(__file__).resolve().parent / "artwork.png"
    data = src.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert data[12:16] == b"IHDR", "missing IHDR"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (1024, 1024), f"expected 1024x1024, got {w}x{h}"
    assert len(data) <= 1024 * 1024, f"too large: {len(data)}"
    out = Path("/output")
    try:
        out.mkdir(parents=True, exist_ok=True)
    except OSError:
        out = Path(__file__).resolve().parent / "output"
        out.mkdir(parents=True, exist_ok=True)
    for name in ("artwork.png", "entry.png"):
        shutil.copyfile(src, out / name)
    print(f"artwork.png {w}x{h} {len(data)} bytes -> {out}/artwork.png")
    return 0

if __name__ == "__main__":
    sys.exit(main())
