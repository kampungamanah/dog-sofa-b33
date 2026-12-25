#!/usr/bin/env python3
"""Copy artwork.png to /output and verify PNG dimensions (stdlib only)."""
import hashlib, os, shutil, struct, sys, zlib
from pathlib import Path

def check_chunks(data):
    """Walk every PNG chunk, verifying CRCs; return chunk type list."""
    pos, kinds = 8, []
    while pos < len(data):
        (length,) = struct.unpack(">I", data[pos:pos + 4])
        kind = data[pos + 4:pos + 8]
        body = data[pos + 8:pos + 8 + length]
        (crc,) = struct.unpack(">I", data[pos + 8 + length:pos + 12 + length])
        assert zlib.crc32(kind + body) & 0xFFFFFFFF == crc, f"bad CRC in {kind!r}"
        kinds.append(kind.decode("ascii"))
        pos += 12 + length
        if kind == b"IEND":
            break
    assert pos == len(data), "trailing bytes after IEND"
    assert kinds[0] == "IHDR" and "IDAT" in kinds, f"chunk order {kinds}"
    return kinds

def main():
    src = Path(__file__).resolve().parent / "artwork.png"
    assert src.exists(), f"missing artwork beside main.py: {src}"
    data = src.read_bytes()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert data[12:16] == b"IHDR", "missing IHDR"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (1024, 1024), f"expected 1024x1024, got {w}x{h}"
    assert len(data) <= 1024 * 1024, f"too large: {len(data)}"
    kinds = check_chunks(data)
    digest = hashlib.sha256(data).hexdigest()
    out = Path("/output")
    try:
        out.mkdir(parents=True, exist_ok=True)
    except OSError:
        out = Path(__file__).resolve().parent / "output"
        out.mkdir(parents=True, exist_ok=True)
    for name in ("artwork.png", "entry.png"):
        shutil.copyfile(src, out / name)
        assert hashlib.sha256((out / name).read_bytes()).hexdigest() == digest
    print(f"artwork.png {w}x{h} {len(data)} bytes sha256={digest[:16]} "
          f"chunks={','.join(kinds)} -> {out}/artwork.png")
    return 0

if __name__ == "__main__":
    sys.exit(main())
