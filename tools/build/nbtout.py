#!/usr/bin/env python3
"""T-056: structure templates written without the JVM (blockwriter.sh nbt takes 6 s for each): plain blocks only, no block entities.

  template(path, {(x, y, z): state}, (ox, oy, oz))
26.3: a block state in a template is {id, properties}; the same input gives the same bytes."""
import gzip, os, struct
DATA_VERSION = 0x139f


def _s(s): e = s.encode(); return struct.pack(">H", len(e)) + e
def _head(t, name): return bytes([t]) + _s(name)
def _ints(name, v): return _head(9, name) + b"\x03" + struct.pack(">i%di" % len(v), len(v), *v)
def _state(s):
    n, _, p = s.rstrip("]").partition("["); n = n if ":" in n else "minecraft:" + n; out = _head(8, "id") + _s(n)
    if p: out += _head(10, "properties") + b"".join(_head(8, k) + _s(v) for k, v in (q.split("=") for q in p.split(","))) + b"\0"
    return out + b"\0"


def template(path, cells, at=(0, 0, 0)):
    qs = sorted(cells, key=lambda q: (q[1], q[0], q[2])); size = [max(q[i] for q in qs) - at[i] + 1 for i in range(3)]; pal, blocks = {}, []
    if min(min(q[i] - at[i] for i in range(3)) for q in qs) < 0: raise SystemExit("block below the origin: " + path)
    for q in qs: blocks.append(_ints("pos", [q[i] - at[i] for i in range(3)]) + _head(3, "state") + struct.pack(">i", pal.setdefault(cells[q], len(pal))) + b"\0")
    raw = b"\x0a\0\0" + _ints("size", size) + _head(9, "entities") + b"\0" + struct.pack(">i", 0) + _head(9, "blocks") + b"\x0a" + struct.pack(">i", len(blocks)) + b"".join(blocks)
    raw += _head(9, "palette") + b"\x0a" + struct.pack(">i", len(pal)) + b"".join(_state(s) for s in pal) + _head(3, "DataVersion") + struct.pack(">i", DATA_VERSION) + b"\0"
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, "wb").write(gzip.compress(raw, 9, mtime=0))
