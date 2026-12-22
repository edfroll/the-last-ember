#!/usr/bin/env python3
"""T-041: the scans of the natural ground for the frame of Р1 (server/build/r1/nat.bin, base.bin) as they were before the area of Р2 was
generated: the columns of chunks outside the old pregen boxes are marked missing (flag 16), so tools/build/r1.py and the places of Р1 give
byte for byte the same result (r1.py calls a missing column "not our land"). rebuild.sh runs it after each scan.
Usage: python3 tools/build/r1_mask.py <scan.bin>..."""
import os, struct, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scanio import Scan, NONE
OLD = ((-736, -1024, 751, 751), (-1232, -400, -737, 239), (-1504, -1024, -737, -592))      # pregen boxes of T-022..T-040
for path in sys.argv[1:]:
    s = Scan(path); X, Z = np.meshgrid((np.arange(s.w) + s.x0) >> 4, (np.arange(s.h) + s.z0) >> 4); old = np.zeros(X.shape, bool)
    for x1, z1, x2, z2 in OLD: old |= (X >= x1 >> 4) & (X <= x2 >> 4) & (Z >= z1 >> 4) & (Z <= z2 >> 4)
    g, t, w, f = s.ground.copy(), s.top.copy(), s.water.copy(), s.flags.copy(); n = int((~old & ((f & 16) == 0)).sum())
    for a in (g, t, w): a[~old] = NONE
    f[~old] = 16
    with open(path, "wb") as o:
        o.write(b"LETS" + struct.pack("<4i", s.x0, s.z0, s.w, s.h))
        for a in (g, t, w): o.write(a.astype("<i2").tobytes())
        o.write(f.tobytes())
    print(f"r1_mask: {os.path.basename(path)}: {n} columns of the area of Р2 marked missing")
