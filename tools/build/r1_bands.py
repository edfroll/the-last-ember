#!/usr/bin/env python3
"""T-036: the places of the band of One-Hand onto the world (tools/build/bands_step.sh, server STOPPED): the three camps, the five
traces, the Mill of One-Hand.
  python3 tools/build/r1_bands.py        -> server/build/r1/bands_terrain_<site>.bin (tools/terrain.sh apply), bands.txt (tools/blockwriter.sh
                                            apply), bands.json, the templates structure/bands/*.nbt, zones (zones/zones.txt), the vault line
                                            r1_mill (treasury/vaults.txt), the datapack (bands_dp.py)
  python3 tools/build/r1_bands.py plan   -> only the plan (docs/reports/T-036/bands_plan.png) and the stop conditions
The band's footpath to camp 3 (T-036b): tools/build/bands_trail.py (its own box camp_3_trail, a part of the place camp_3).
The camps have two states (live «стоянка» / gone «брошен»): templates camp<k>_live|gone over the same cells (air where a state has
nothing); the step writes camp 1 live, 2 and 3 gone (the band starts in camp 1); the containers (the camp's loot barrel or chest) are
not in the templates. The traces and the camp's ruin parts (Л2 walls, Л3 cave) and the signs are written once."""
import json, math, os, re, subprocess, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bands_plan as P
import bands_build as BB
import mill_build as MB
from bands_plan import ix, NONE
from lib import B, h as hsh
from scanio import write_grid

ROOT = P.ROOT; OUT = P.OUT
STR = os.path.join(ROOT, "datapack/data/last_ember/structure/bands")
S_GRASS, S_COARSE, S_ROCK, R_STONE = 2, 3, 10, 0
CAMPS = ("camp_1", "camp_2", "camp_3")
TRACES = ("trace_1", "trace_2", "trace_3", "trace_4", "trace_5")
NOTE_OF = {"trace_1": 1, "trace_2": 2, "trace_3": 3, "trace_5": 4}
C4_TEXT = ("Дорога", "Однорукого.", "Плати", "или виси.")
VANILLA_TREE = re.compile(r"minecraft:(oak|birch|spruce|dark_oak|jungle|acacia|mangrove|cherry|pale_oak|azalea|flowering_azalea)_(log|leaves|wood)$|minecraft:(vine|cocoa|bee_nest)$")
SNOW = re.compile(r"minecraft:(snow|snow_block|powder_snow)$")


_WS = None
def _ws_key():
    """the world before the step = the frame's inputs (as bands_before_<site>.npz): a repeat of the step and the generators of T-035b
    read the cached blocks, not the built world"""
    return P.frame_key()


def world_scan(regex, box, inside=None):
    """blocks matching regex in the box (x1 z1 x2 z2) of the world before the step: scanned once, cached in bands_wscan.json"""
    global _WS
    path = os.path.join(OUT, "bands_wscan.json")
    if _WS is None:
        _WS = json.load(open(path)) if os.path.exists(path) else {}
        if _WS.get("key") != _ws_key(): _WS = {"key": _ws_key()}
    k = "%s|%s" % (regex.pattern, ",".join(map(str, box)))
    if k not in _WS:
        import fens_scan
        old = fens_scan.BAN; fens_scan.BAN = regex
        try: _WS[k] = [list(t) for t in fens_scan.scan(os.path.join(ROOT, "server/world"), box=box, inside=None)]
        finally: fens_scan.BAN = old
        json.dump(_WS, open(path, "w"))
    return [tuple(t) for t in _WS[k] if inside is None or inside(t[0], t[2])]


def facing_to_trail(sp):
    """the open side of the template: towards the nearest trail cell (of the allowed two for its turn)"""
    if sp["facing"]: return sp["facing"]
    tr, _ = P.trails(); cells = np.concatenate(list(tr.values()))
    r = sp["rect"]; cx, cz = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
    k = int(np.argmin(np.hypot(cells[:, 0] - cx, cells[:, 1] - cz))); dx, dz = cells[k, 0] - cx, cells[k, 1] - cz
    if sp["turn"] == 0: return "N" if dz < 0 else "S"
    return "W" if dx < 0 else "E"


def sign_nbt(lines):
    m = ",".join('{"text":"%s","color":"black"}' % t for t in lines)
    return "{is_waxed:1b,front_text:{messages:[%s]},back_text:{messages:[%s]}}" % (m, m)


def frame(sp, fc):
    gr = sp["gr"]; T = sp["T"]
    if sp["tpl"] == "L3":            # the shelter: the floor is L under the whole rect (the back rows are cut into the hill)
        return BB.Frame(tuple(sp["rect"]), fc, lambda x, z: sp["L"])
    return BB.Frame(tuple(sp["rect"]), fc, lambda x, z: int(T[ix(gr, x, z)]))


def site_blocks(sp):
    """the blocks of a site: common (written once), the states of a camp, the points"""
    pal = BB.PALETTES["r1"]; t = sp["tpl"]; fc = facing_to_trail(sp)
    common = frame(sp, fc); out = dict(facing=fc, states={}, common=common)
    if t == "L3":
        top = sp["gr"]["before"]; gr = sp["gr"]
        BB.G_TOP = lambda x, z: int(top[ix(gr, x, z)])
        BB.L3_common(common, pal)
    if t == "L2":
        out.update(BB.L2(common, pal, None, common=True))
    if t in ("L1", "L2", "L3"):
        for state in ("live", "gone"):
            F = frame(sp, fc)
            r = {"L1": BB.L1, "L2": BB.L2, "L3": BB.L3}[t](F, pal, state)
            out["states"][state] = F.v
            if state == "live": out.update({k: v for k, v in r.items() if k not in ("sign",)}); out["sign_at"] = r.get("sign")
        if t == "L3": out["barrel"] = common.at(common.U - 2, 5, 1); out["barrel_facing"] = "up"
        sg = out.get("sign_at") or out.get("sign")
    else:
        r = {"C1": BB.C1, "C3": BB.C3}.get(t)
        if t == "C2": r = BB.C2_common(common, pal)
        elif t == "C4": r = BB.C4(common, pal, sign_nbt(C4_TEXT))
        else: r = r(common, pal)
        out.update(r); sg = r.get("sign")
    if sg is None: sg = (common.U - 6, common.V - 1, "front")
    out["palm"] = BB.sign_stone(common, sg[0], sg[1], sg[2])
    out["palm_dir"] = common.d(sg[2]) if sg[2] != "front" else common.d("front")
    return out


def clear_trees(b, gr, T, box, inside):
    """vanilla trees standing on the written ground (logs, leaves over it) go"""
    n = 0
    for (x, y, z, nm) in world_scan(VANILLA_TREE, box, inside):
        i, j = ix(gr, x, z)
        if not (0 <= i < T.shape[0] and 0 <= j < T.shape[1]): continue
        if y > int(T[i, j]) and b.get(x, y, z) is None: b.set(x, y, z, "minecraft:air"); n += 1
    return n


def clear_plants(b, gr, T, mask):
    for i, j in zip(*np.nonzero(mask)):
        x, z = j + gr["x1"], i + gr["z1"]; t = int(T[i, j]); top = int(gr["top"][i, j])
        for y in range(t + 1, top + 1):
            if b.get(x, y, z) is None: b.set(x, y, z, "minecraft:air")


def write_terrain(gr, T, b, mask, name, style):
    import r1_fens as RF
    Wt = np.full(T.shape, NONE, np.int32)
    now, nw = gr["live"], gr["lwater"]
    cols = {}
    for (x, y, z), s_ in b.v.items(): cols.setdefault((x, z), {})[y] = s_
    touch = np.zeros(T.shape, bool)
    for i, j in zip(*np.nonzero(mask)):
        x, z = j + gr["x1"], i + gr["z1"]
        eg, ew = RF.expected_scan(T, Wt, cols, x, z, i, j)
        if now[i, j] != eg or (nw[i, j] != ew and ew != NONE): touch[i, j] = True
    Hh = np.where(touch, T, NONE).astype(np.int32)
    lo = T.copy()
    for dz, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)): lo = np.minimum(lo, np.roll(np.roll(lo, dz, 0), dx, 1))
    Fl = np.minimum(np.minimum(T, now), lo) - 4
    write_grid(os.path.join(OUT, "bands_terrain_%s.bin" % name), gr["x1"], gr["z1"], Hh, Fl, np.full(T.shape, NONE, np.int32), style.astype(np.uint8),
               np.full(T.shape, R_STONE, np.uint8), np.zeros(T.shape, np.uint8))
    return int(touch.sum())


def steep_style(T, base):
    nb = np.maximum.reduce([np.abs(T - np.roll(T, 1, 0)), np.abs(T - np.roll(T, -1, 0)), np.abs(T - np.roll(T, 1, 1)), np.abs(T - np.roll(T, -1, 1))])
    return np.where(nb >= 2, S_ROCK, base)


def nbt(name, cells, origin):
    os.makedirs(STR, exist_ok=True)
    p = os.path.join(OUT, "tpl_bands_%s.txt" % name)
    with open(p, "w") as f:
        for (x, y, z), s in sorted(cells.items()): f.write("%d %d %d %s\n" % (x, y, z, s))
    r = subprocess.run([os.path.join(ROOT, "tools/blockwriter.sh"), "nbt", p, str(origin[0]), str(origin[1]), str(origin[2]), os.path.join(STR, name + ".nbt")], capture_output=True, text=True)
    if r.returncode or "nbt:" not in r.stdout: raise SystemExit(r.stdout + r.stderr)


def mill_trees(b, m, n_max=8):
    """our trees in the place of the spruces (dark oak, a small crown): on the former spruce trunks, away from the ravine, the mill and
    the path"""
    gr = m["gr"]; T = m["T"]; out = []
    trunks = sorted({(x, z) for (x, y, z, nm) in world_scan(re.compile(r"minecraft:spruce_log$"), P.site_box("mill"), lambda x, z: m["place"][ix(gr, x, z)])})
    for (x, z) in trunks:
        if len(out) >= n_max: break
        if any(abs(x - a) + abs(z - c) < 7 for (a, c) in out): continue
        if any(abs(x - a) <= 3 and abs(z - c) <= 3 for (a, c) in m["floor"]): continue
        mx1, mz1, mx2, mz2 = P.MILL_RECT_B
        if mx1 - 4 <= x <= mx2 + 4 and mz1 - 4 <= z <= mz2 + 4: continue
        if P.CELLAR[0] - 2 <= x <= P.CELLAR[2] + 2 and P.CELLAR[1] - 2 <= z <= P.CELLAR[3] + 2: continue
        g = int(T[ix(gr, x, z)]); h = 5 + int(hsh(x, g, z, 3670) * 3)
        for y in range(g + 1, g + h + 1): b.set(x, y, z, "minecraft:dark_oak_log[axis=y]")
        for a in range(-3, 4):
            for c in range(-3, 4):
                for dy in range(-2, 2):
                    if a * a + c * c + (dy * 1.6) ** 2 > 9.5 or (a == 0 and c == 0 and dy < 1): continue
                    if hsh(x + a, g + h + dy, z + c, 3671) < 0.15: continue
                    q = (x + a, g + h + dy, z + c)
                    if b.get(*q) is None: b.set(*q, "minecraft:dark_oak_leaves[distance=1,persistent=true,waterlogged=false]")
        out.append((x, z))
    return out


def mill_clean(b, m):
    """snow (layers, snow blocks, powder snow) and the vanilla trees of the place + seam; the top of every column gets grass / coarse dirt
    (rock where steep), everything over the ground goes where nothing of ours is"""
    gr = m["gr"]; T = m["T"]; seam = m["seam"]
    inside = lambda x, z: 0 <= ix(gr, x, z)[0] < T.shape[0] and 0 <= ix(gr, x, z)[1] < T.shape[1] and seam[ix(gr, x, z)]
    nt = clear_trees(b, gr, T, P.site_box("mill"), inside)
    ns = 0
    for (x, y, z, nm) in world_scan(SNOW, P.site_box("mill"), inside):
        g = int(T[ix(gr, x, z)]); cur = b.get(x, y, z)
        if cur is not None: continue                        # ours (the passage's air under the snowy slope too) stays
        if y <= g: b.set(x, y, z, ("minecraft:dirt" if y >= g - 3 else "minecraft:stone") if y < g else "minecraft:coarse_dirt")
        else: b.set(x, y, z, "minecraft:air")
        ns += 1
    st = steep_style(T, S_GRASS)
    for i, j in zip(*np.nonzero(seam)):
        x, z = j + gr["x1"], i + gr["z1"]; y = int(T[i, j])
        if b.get(x, y, z) is None:
            b.set(x, y, z, MB.BANK_ROCK.at(x, y, z) if st[i, j] == S_ROCK else ("minecraft:grass_block[snowy=false]" if hsh(x, y, z, 3672) < 0.7 else "minecraft:coarse_dirt"))
        top = max(int(gr["top"][i, j]), int(gr["before"][i, j]) + 1)
        for yy in range(y + 1, min(top, y + 40) + 1):
            if b.get(x, yy, z) is None: b.set(x, yy, z, "minecraft:air")
    return nt, ns


def plan_png(sites, m, path):
    from PIL import Image, ImageDraw
    tiles = []
    for sid in list(CAMPS) + list(TRACES):
        sp = sites[sid]; gr = sp["gr"]; T = sp["T"]; tiles.append((sid, gr, T, sp["rect"], None))
    tiles.append(("mill", m["gr"], m["T"], list(P.MILL_RECT), m))
    S = 3; ims = []
    for (sid, gr, T, rect, mm) in tiles:
        h, w = T.shape; im = Image.new("RGB", (w * S, h * S + 14)); d = ImageDraw.Draw(im)
        lo, hi = int(T.min()), int(T.max()) + 1
        for i in range(h):
            for j in range(w):
                c = int(40 + 200 * (int(T[i, j]) - lo) / max(hi - lo, 1)); col = (c, c, c)
                if T[i, j] != gr["before"][i, j]: col = (c, c, min(255, c + 60))
                x, z = j + gr["x1"], i + gr["z1"]
                if mm is not None and (x, z) in mm["water"]: col = (40, 90, 220)
                elif mm is not None and (x, z) in mm["floor"]: col = (150, 130, 90)
                d.rectangle([j * S, i * S + 14, j * S + S - 1, i * S + S - 1 + 14], fill=col)
        d.rectangle([(rect[0] - gr["x1"]) * S, (rect[1] - gr["z1"]) * S + 14, (rect[2] - gr["x1"] + 1) * S, (rect[3] - gr["z1"] + 1) * S + 14], outline=(255, 60, 60))
        if mm is not None:
            for r_, col in ((P.MILL_RECT_B, (255, 200, 60)), (P.CELLAR, (60, 220, 60)), (P.SECRET, (220, 60, 220))):
                d.rectangle([(r_[0] - gr["x1"]) * S, (r_[1] - gr["z1"]) * S + 14, (r_[2] - gr["x1"] + 1) * S, (r_[3] - gr["z1"] + 1) * S + 14], outline=col)
        d.text((2, 1), sid, fill=(255, 255, 255)); ims.append(im)
    W_ = sum(i.size[0] for i in ims[:5]); H_ = max(i.size[1] for i in ims[:5]) + max(i.size[1] for i in ims[5:])
    out = Image.new("RGB", (max(W_, sum(i.size[0] for i in ims[5:])), H_ + 16), (20, 20, 20)); x = 0
    for i in ims[:5]: out.paste(i, (x, 16)); x += i.size[0]
    x = 0; y = 16 + max(i.size[1] for i in ims[:5])
    for i in ims[5:]: out.paste(i, (x, y)); x += i.size[0]
    ImageDraw.Draw(out).text((4, 2), "T-036 band places: red = the place, blue tint = changed ground; mill: water blue, floor brown, mill yellow, cellar green, secret room violet; north up, 1 block = %d px" % S, fill=(255, 255, 255))
    os.makedirs(os.path.dirname(path), exist_ok=True); out.save(path)


def zone_lines(meta):
    from r1 import replace_lines
    F = P.CELLAR_FEET
    c, s_ = P.CELLAR, P.SECRET; pz = meta["mill"]["passage_z"]; pa = meta["mill"]["passage"]; lx, lz = P.LADDER
    lines = ["mill_cellar     overworld box  %d %d %d %d %d %d   dungeon   # T-036: the Mill of One-Hand, the cellar" % (c[0] - 1, F - 1, c[1] - 1, c[2] + 1, F + 4, c[3] + 1),
             "mill_cellar_2   overworld box  %d %d %d %d %d %d   dungeon   # T-036: the secret room" % (s_[0] - 1, F - 1, s_[1] - 1, s_[2] + 1, F + 4, s_[3] + 1),
             "mill_cellar_3   overworld box  %d %d %d %d %d %d   dungeon   # T-036: the passage from the slot" % (pa[0][0], F - 1, pz - 1, pa[-1][0], pa[0][1] + 2, pz + 1),
             "mill_cellar_4   overworld box  %d %d %d %d %d %d   dungeon   # T-036: the ladder shaft" % (lx - 1, F + 4, lz - 1, lx + 1, P.MILL_PAD - 1, lz + 1)]
    replace_lines(os.path.join(ROOT, "zones/zones.txt"), ["mill_cellar"], lines)
    return lines


def vault_line(meta):
    from r1 import replace_lines
    x, y, z = meta["mill"]["chest"]
    line = "vault r1_mill r1 overworld %d %d %d block=chest[facing=east] build=0   # T-036: the Mill of One-Hand, the secret room behind the grain bin" % (x, y, z)
    replace_lines(os.path.join(ROOT, "treasury/vaults.txt"), ["vault r1_mill "], [line])
    return line


def main(plan_only=False):
    sites = {sid: P.site_plan(sid) for sid in CAMPS + TRACES}
    m = P.mill_plan()
    if m["why"]: raise SystemExit("STOP mill: %s" % "; ".join(m["why"]))
    plan_png(sites, m, os.path.join(ROOT, "docs/reports/T-036/bands_plan.png"))
    summ = {sid: dict(tpl=sp["tpl"], rect=sp["rect"], L=sp["L"], work=sp["work"], moved=sp["moved"], trail=sp["trail_own"], bonfire=sp["bonfire"],
                      place=sp["place"], k=sp["k"], fork_dist=sp["fork_dist"], rise=sp["rise"]) for sid, sp in sites.items()}
    mill_sum = dict(cut=m["cut"], fill=m["fill"], depth=m["depth"], earth=m["earth"], water=len(m["water"]), falls=len(m["falls"]), x_end=m["x_end"])
    if plan_only:
        for sid, s in summ.items(): print(sid, s)
        print("mill", mill_sum); return
    from connect import connect
    b = B("bands"); meta = dict(sites={}, mill={}, plan=summ, mill_plan=mill_sum)
    cols = []
    # the band's footpath to camp 3 first (it lies on the camp's terrain): its columns in the camp's seam are written by its own grid
    import bands_trail as BTR
    tb, tT, tgr, tmask, tcells, tmeta = BTR.build(sites["camp_3"], world_scan, VANILLA_TREE)
    trail_cols = {(int(j + tgr["x1"]), int(i + tgr["z1"])) for i, j in zip(*np.nonzero(tT != tgr["base"]))} | {(x, z) for (x, z, v) in tmeta["surf"]}
    c3 = sites["camp_3"]
    for (x, z) in trail_cols:                       # the camp's terrain takes the footpath's (its clearing over the ground agrees)
        i, j = ix(c3["gr"], x, z)
        if 0 <= i < c3["T"].shape[0] and 0 <= j < c3["T"].shape[1]: c3["T"][i, j] = tT[z - tgr["z1"], x - tgr["x1"]]
    for sid in CAMPS + TRACES:
        sp = sites[sid]; gr = sp["gr"]; T = sp["T"]
        sb = site_blocks(sp)
        F = sb["common"]
        k = CAMPS.index(sid) + 1 if sid in CAMPS else None
        cont = []
        for key in ("barrel", "chest"):
            if key in sb: cont.append((key, tuple(sb[key]), sb.get(key + "_facing", "up")))
        if k:
            cells = set(sb["states"]["live"]) | set(sb["states"]["gone"])
            cells -= {c for (_, c, _) in cont}
            # a state's block wins over the common air on its cell (Л3: the fire in the cut cave); the common block is the other
            # state's default there, and the cell goes out of the common part
            cells -= {c for c, v in F.v.items() if v != "minecraft:air"}     # a solid common block (the sign...) stays common
            under = {c: F.v.pop(c) for c in list(F.v) if c in cells}
            for c in cells:                                        # a state's block in the ground: the other state has ground there
                g_ = int(T[ix(gr, c[0], c[2])])
                if c not in under and c[1] <= g_: under[c] = "minecraft:coarse_dirt" if c[1] == g_ else "minecraft:dirt"
            xs = [c[0] for c in cells]; ys = [c[1] for c in cells]; zs = [c[2] for c in cells]
            origin = (min(xs), min(ys), min(zs))
            for state in ("live", "gone"):
                tpl = {c: sb["states"][state].get(c, under.get(c, "minecraft:air")) for c in cells}
                if not plan_only: nbt("camp%d_%s" % (k, state), tpl, origin)
            init = "live" if k == 1 else "gone"
            tpl_origin = list(origin)
            for c in cells: b.set(*c, sb["states"][init].get(c, under.get(c, "minecraft:air")))
        for c, s_ in F.v.items(): b.set(*c, s_)
        for (key, c, fac) in cont:
            b.set(*c, "minecraft:barrel[facing=up,open=false]" if key == "barrel" else "minecraft:chest[facing=%s,type=single,waterlogged=false]" % fac)
        # the ground of the site and its seam: trees on it go, plants over the changed ground go
        rect = sp["rect"]; mg = sp["margin"]
        box = (rect[0] - mg - 1, rect[1] - mg - 1, rect[2] + mg + 1, rect[3] + mg + 1)
        inside = lambda x, z, r=rect, mg=mg: P.rect_dist(r, np.array(x), np.array(z)) <= mg
        sb_ = B(sid); sb_.v = {c: s for c, s in b.v.items() if box[0] <= c[0] <= box[2] and box[1] <= c[2] <= box[3]}
        ntr = clear_trees(sb_, gr, T, box, lambda x, z, r=rect: P.rect_dist(r, np.array(x), np.array(z)) <= 1)
        clear_plants(sb_, gr, T, sp["seam"] & (T != gr["before"]) | (P.rect_dist(rect, gr["X"], gr["Z"]) <= 0))
        b.v.update(sb_.v)
        style = steep_style(T, S_COARSE)
        tmask_ = sp["seam"] | (P.rect_dist(rect, gr["X"], gr["Z"]) <= 0)
        if sid == "camp_3":
            for (x, z) in trail_cols:
                i, j = ix(gr, x, z)
                if 0 <= i < T.shape[0] and 0 <= j < T.shape[1]: tmask_[i, j] = False
        ncol = write_terrain(gr, T, sb_, tmask_, sid, style)
        cols.append(ncol)
        info = dict(tpl=sp["tpl"], rect=rect, facing=sb["facing"], L=sp["L"], k=k, palm=[list(c) for c in sb["palm"]][:1], palm_cells=[list(c) for c in sb["palm"]], palm_n=len(sb["palm"]),
                    containers=[[key, list(c)] for (key, c, _) in cont], trees=ntr, columns=ncol)
        for key in ("points", "post", "prisoner", "prisoner_yaw", "table", "fire", "lights", "note", "sign_at", "nooses", "bucket", "arrows"):
            if key in sb: info[key] = sb[key]
        if sid in NOTE_OF: info["note_n"] = NOTE_OF[sid]
        if k: info["tpl_origin"] = tpl_origin
        meta["sites"][sid] = info
        json.dump(dict(rect=rect, margin=mg), open(os.path.join(OUT, "%s_place.json" % sid), "w"))
    # the band's footpath to camp 3 (T-036b): its own box, scan and terrain grid; a part of the place camp_3 (its cells in
    # camp_3_place.json: tools/build/r1_check.py places)
    cols.append(write_terrain(tgr, tT, tb, tmask, BTR.NAME, steep_style(tT, S_GRASS)))
    b.v.update(tb.v)
    meta["trail"] = tmeta
    pj = os.path.join(OUT, "camp_3_place.json"); pl_ = json.load(open(pj)); pl_["cells"] = tcells; json.dump(pl_, open(pj, "w"))
    BTR.plan_png(tgr, tT, tmeta, sites["camp_3"], os.path.join(ROOT, "docs/reports/T-036/camp3_trail_plan.png"))
    # the mill
    mb, pts = MB.build(m)
    pts["our_trees"] = mill_trees(mb, m)           # before the cleaning: it clears up to the scanned top (on a repeat: our crowns)
    trees = mill_clean(mb, m)
    pts["trees_removed"], pts["snow"] = trees
    for t_ in ("closed", "open"):
        cells = MB.bin_cells(t_)
        nbt("mill_bin_%s" % t_, cells, (min(c[0] for c in cells), min(c[1] for c in cells), min(c[2] for c in cells)))
    pts["bin_origin"] = [min(c[0] for c in MB.bin_cells("closed")), min(c[1] for c in MB.bin_cells("closed")), min(c[2] for c in MB.bin_cells("closed"))]
    bad = [c for c in mb.v if not m["seam"][ix(m["gr"], c[0], c[2])]]
    if bad: raise SystemExit("mill blocks outside the place + seam: %s" % bad[:5])
    st_ = steep_style(m["T"], S_GRASS)
    cols.append(write_terrain(m["gr"], m["T"], mb, m["seam"], "mill", st_))
    b.v.update(mb.v)
    meta["mill"] = pts
    connect(b)
    n = b.write_placements(os.path.join(OUT, "bands.txt"))
    np.savez_compressed(os.path.join(OUT, "bands_T.npz"), **{sid: sites[sid]["T"] for sid in sites}, mill=m["T"], camp_3_trail=tT, camp_3_trail_o=np.array([tgr["x1"], tgr["z1"]]),
                        **{sid + "_o": np.array([sites[sid]["gr"]["x1"], sites[sid]["gr"]["z1"]]) for sid in sites}, mill_o=np.array([m["gr"]["x1"], m["gr"]["z1"]]))
    meta["zones"] = zone_lines(meta)
    meta["vault"] = vault_line(meta)
    meta.update(terrain_columns=cols, blocks=n)
    import bands_dp
    meta["gen"] = bands_dp.run(meta)
    json.dump(meta, open(os.path.join(OUT, "bands.json"), "w"), ensure_ascii=False, default=lambda o: int(o) if isinstance(o, np.integer) else float(o) if isinstance(o, np.floating) else str(o))
    print("bands: terrain %s columns, %d blocks, mill: water %d, falls %d, cut %d, trees %s, snow %d; footpath to camp 3: %d cells (cut %d, fill %d, trees %d)"
          % (cols, n, len(m["water"]), len(m["falls"]), m["cut"], pts["trees_removed"], pts["snow"], tmeta["length"], tmeta["cut"], tmeta["fill"], tmeta["trees_cut"]))


if __name__ == "__main__":
    main(len(sys.argv) > 1 and sys.argv[1] == "plan")
