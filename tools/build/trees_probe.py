#!/usr/bin/env python3
"""T-035b: does a place generator's output in git depend on the vanilla trees? Run it with the tree layer of every scan changed.

  python3 tools/build/trees_probe.py <zero|shift> <script.py> [args...]

The vanilla trees (and anything else standing on the ground: the `top` of a column above max(ground, water)) differ between two builds
of the same chunks (features crossing chunk borders, T-025). Here every scan the script reads (scanio.Scan: base.bin, <place>_pre.bin...)
and every cached grid of a `top` (np.load of *_before.npz, *_under.npz...: arrays `top`) gets another layer:
  zero   no trees at all (top = max(ground, water))
  shift  the same layer moved by (+7, +11) cells
The ground and the water stay. Compare the output with a normal run (tools/build/trees_audit.sh does it for every place)."""
import os, runpy, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scanio

MODE = sys.argv[1]
if MODE not in ("zero", "shift"): raise SystemExit(__doc__)

def relayer(top, ground, water):
    base = np.maximum(ground, water)
    extra = np.clip(top - base, 0, None)
    if MODE == "zero": extra = np.zeros_like(extra)
    else: extra = np.roll(extra, (11, 7), axis=(0, 1))
    return (base + extra).astype(top.dtype)

_init = scanio.Scan.__init__
def init(self, path):
    _init(self, path)
    self.top = relayer(self.top, self.ground, self.water)
scanio.Scan.__init__ = init

_load = np.load
def load(f, *a, **k):
    d = _load(f, *a, **k)
    if not hasattr(d, "files") or "top" not in d.files: return d
    out = {n: d[n] for n in d.files}
    g = out.get("before", out.get("ground"))
    if g is not None and "water" in out: out["top"] = relayer(out["top"], g.astype(np.int32), out["water"].astype(np.int32))
    elif g is not None: out["top"] = relayer(out["top"], g.astype(np.int32), np.full_like(g, -32768, np.int32))
    return out
np.load = load

script = sys.argv[2]
sys.argv = [script] + sys.argv[3:]
sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
runpy.run_path(script, run_name="__main__")
