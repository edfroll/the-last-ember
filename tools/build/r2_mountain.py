#!/usr/bin/env python3
"""T-041: the blocks of the footprint of the Ring Mountain before and after the step r2: which columns differ, and are they all trails, pads, slopes or the
niche (ground.npz)?  Usage: python3 tools/build/r2_mountain.py <world before> <world after>      (exit 1: a column out of them differs)"""
import collections, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import world_diff as WD, r2_relief as RL
D = np.load(os.path.join(HERE, "../../server/build/r2/ground.npz")); x0, z0 = int(D["x0"]), int(D["z0"]); FX1, FZ1, FX2, FZ2 = RL.FOOT; FX2 = min(FX2, -700)
rel = "dimensions/minecraft/overworld/region"; out = collections.defaultdict(list); n = 0
for rx in range(FX1 >> 9, (FX2 >> 9) + 1):
    for rz in range(FZ1 >> 9, (FZ2 >> 9) + 1):
        A, B = (WD.region_chunks(os.path.join(w, rel, f"r.{rx}.{rz}.mca")) for w in sys.argv[1:3])
        for ck in sorted(set(A) | set(B)):
            if ck[0] * 16 > FX2 or ck[0] * 16 + 15 < FX1 or ck[1] * 16 > FZ2 or ck[1] * 16 + 15 < FZ1: continue
            sa, sb = ({s.get("Y"): s.get("block_states") or {} for s in q[ck].get("sections", [])} for q in (A, B)); n += 1
            for y in set(sa) | set(sb):
                p, q = sa.get(y, {}), sb.get(y, {})
                if WD.freeze(p) == WD.freeze(q): continue
                p, q = (WD.decode(v, 4096) if v else ["minecraft:air"] * 4096 for v in (p, q))
                for i, (u, v) in enumerate(zip(p, q)):
                    x, z = ck[0] * 16 + i % 16, ck[1] * 16 + (i // 16) % 16
                    if u != v and FX1 <= x <= FX2 and FZ1 <= z <= FZ2: out[x, z].append((y * 16 + i // 256, u, v))
bad = {c: v for c, v in out.items() if not (D["kind"][c[1] - z0, c[0] - x0] or D["touch"][c[1] - z0, c[0] - x0])}
print(f"mountain: {n} chunks of the footprint compared; columns with a different block {len(out)}, blocks {sum(map(len, out.values()))}; out of trails, pads, slopes and the niche: {len(bad)} columns")
cn = collections.Counter((u.split('[')[0], v.split('[')[0]) for vs in bad.values() for _, u, v in vs); print("  kinds:", cn.most_common(8)); print("  e.g.", [(c, v[:2]) for c, v in sorted(bad.items())[:6]])
DECO = ("spruce_fence", "spruce_leaves", "spruce_hanging_sign", "spruce_sign", "spruce_wall")      # signposts by the trails, the canopy of the coast trees at x -1200
hard = [c for c, v in bad.items() if any(u != "minecraft:air" or not any(k in w for k in DECO) for _, u, w in v)]
print(f"  not a signpost or leaves put into the air: {len(hard)} columns"); sys.exit(bool(hard))
