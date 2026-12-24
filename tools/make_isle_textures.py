#!/usr/bin/env python3
"""T-047: the white veil of the mist: one glyph (U+E000, font last_ember:veil), a white square drawn as a title over the whole screen
(height 256, a title is scaled 4 times: enough for every window up to 1024 gui pixels)."""
import json, os, struct, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "resourcepack/assets/last_ember")
def png(path, w, h, px):
    raw = b"".join(b"\x00" + b"".join(bytes(p) for p in row) for row in px)
    def chunk(t, d): c = struct.pack(">I", len(d)) + t + d; return c + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))
for d in ("textures/font", "font"): os.makedirs(os.path.join(OUT, d), exist_ok=True)
png(os.path.join(OUT, "textures/font/veil.png"), 16, 16, [[(236, 240, 242, 255)] * 16 for _ in range(16)])
json.dump({"providers": [{"type": "bitmap", "file": "last_ember:font/veil.png", "height": 256, "ascent": 130, "chars": ["\ue000"]}]}, open(os.path.join(OUT, "font/veil.json"), "w"), indent=1)
