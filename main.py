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

def verify(data):
    """Full structural check; return (width, height, chunk kinds)."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    assert data[12:16] == b"IHDR", "missing IHDR"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (1024, 1024), f"expected 1024x1024, got {w}x{h}"
    bit_depth, color_type, compression, filtering, interlace = data[24:29]
    assert bit_depth == 8, f"expected 8-bit channels, got bit depth {bit_depth}"
    assert color_type in (2, 3, 6), f"expected RGB/palette/RGBA, got color type {color_type}"
    assert compression == 0 and filtering == 0, "non-standard compression/filter method"
    assert interlace in (0, 1), f"bad interlace method {interlace}"
    assert len(data) <= 1024 * 1024, f"too large: {len(data)}"
    return w, h, check_chunks(data)

def self_test(data):
    """Verify the artwork, then prove a corrupted copy is rejected."""
    w, h, kinds = verify(data)
    broken = bytearray(data)
    broken[-20] ^= 0xFF  # flip a byte inside the final chunks
    try:
        verify(bytes(broken))
    except AssertionError as exc:
        print(f"self-test PASS: {w}x{h}, {len(kinds)} chunks, "
              f"corruption correctly rejected ({exc})")
        return 0
    raise AssertionError("self-test FAIL: corrupted PNG was accepted")

def main():
    src = Path(__file__).resolve().parent / "artwork.png"
    assert src.exists(), f"missing artwork beside main.py: {src}"
    data = src.read_bytes()
    if "--self-test" in sys.argv[1:]:
        return self_test(data)
    w, h, kinds = verify(data)
    digest = hashlib.sha256(data).hexdigest()
    # Prefer /output, but fall back beside main.py if it exists yet is
    # unwritable (mkdir alone would not surface that until copy time).
    candidates = [Path("/output"), Path(__file__).resolve().parent / "output"]
    out, last_error = None, None
    for candidate in candidates:
        try:
            candidate.mkdir(parents=True, exist_ok=True)
            for name in ("artwork.png", "entry.png"):
                shutil.copyfile(src, candidate / name)
                copied = hashlib.sha256((candidate / name).read_bytes()).hexdigest()
                assert copied == digest, f"copy mismatch: {candidate / name}"
            out = candidate
            break
        except OSError as exc:
            last_error = exc
    if out is None:
        raise OSError(f"no writable output directory: {last_error}")
    counts = {}
    for kind in kinds:
        counts[kind] = counts.get(kind, 0) + 1
    summary = ",".join(f"{k}x{v}" if v > 1 else k for k, v in counts.items())
    print(f"artwork.png {w}x{h} {len(data)} bytes sha256={digest[:16]} "
          f"chunks={len(kinds)} ({summary}) -> {out}/artwork.png")
    return 0

if __name__ == "__main__":
    sys.exit(main())
