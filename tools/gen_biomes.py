#!/usr/bin/env python3
"""T-006: biomes/registry.json -> datapack biome JSONs, resource-pack sound slots, paint spec, fade functions.
Outputs (all generated, do not edit by hand):
  datapack/data/last_ember/worldgen/biome/<id>.json
  datapack/data/last_ember/function/biomes/gen/fade_<chapter>.mcfunction   (the tiles, T-055: see fade_tiles)
  biomes/paint.gen.json                                                    (read by tools/seedmap/BiomePaint.java)
  resourcepack/assets/last_ember/sounds.json  (via tools/gen_sounds.py: music slots + creature + sfx)
Usage: python3 tools/gen_biomes.py
"""
import json, os, shutil, sys, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
reg = json.load(open(os.path.join(ROOT, "biomes/registry.json"), encoding="utf-8"))
OUT = os.path.join(ROOT, "datapack/data/last_ember")
CATS = ["monster", "creature", "ambient", "axolotls", "underground_water_creature", "water_creature", "water_ambient", "misc"]

def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: json.dump(obj, f, indent=2, ensure_ascii=False); f.write("\n")

def spawns(b):
    s = b.get("spawns", {})
    cats = {c: [] for c in CATS}
    if s != "none":
        for c, lst in s.items():
            cats[c] = [{"type": f"minecraft:{t}", "weight": w, "count": n} for t, w, n in lst]
    return {"argument": {"spawn_costs": {}, "spawns_by_category": cats}, "modifier": "overlay"}

def biome(bid, b):
    a = {
        "minecraft:visual/sky_color": b["sky"], "minecraft:visual/fog_color": b["fog"], "minecraft:visual/water_fog_color": b["water_fog"],
        "minecraft:gameplay/natural_mob_spawns": spawns(b),
        "minecraft:audio/background_music": {"default": {"sound": {"sound_id": f"last_ember:music.{b['music']}"}, "min_delay": 6000, "max_delay": 24000}},
    }
    if "fog_start" in b: a["minecraft:visual/fog_start_distance"] = float(b["fog_start"]); a["minecraft:visual/fog_end_distance"] = float(b["fog_end"])
    if "water_fog_end" in b: a["minecraft:visual/water_fog_start_distance"] = float(b.get("water_fog_start", 0)); a["minecraft:visual/water_fog_end_distance"] = float(b["water_fog_end"])      # T-043
    if "light_tint" in b: a["minecraft:visual/block_light_tint"] = b["light_tint"]
    if b.get("particles"):
        a["minecraft:visual/ambient_particles"] = {"argument": [{"particle": {"type": f"minecraft:{p}"}, "probability": pr} for p, pr in b["particles"]], "modifier": "append"}
    if b.get("mood"):
        a["minecraft:audio/ambient_sounds"] = {"mood": {"sound": b["mood"], "tick_delay": 6000, "block_search_extent": 8, "offset": 2.0}}
    if b.get("additions"):                       # T-041: [sound, chance a tick]; our events (registry "sounds") as inline sound events
        snd, ch = b["additions"]
        a.setdefault("minecraft:audio/ambient_sounds", {})["additions"] = {"sound": {"sound_id": snd} if snd.startswith("last_ember:") else snd, "tick_chance": ch}
    if b.get("no_sleep"):
        a["minecraft:gameplay/bed_rule"] = {"can_set_spawn": "never", "can_sleep": "never", "error_message": {"translate": "block.minecraft.bed.no_sleep"}}
        a["minecraft:gameplay/straw_bed_rule"] = {"can_set_spawn": "never", "can_sleep": "never", "destroy_on_leave": True, "error_message": {"translate": "block.minecraft.bed.no_sleep"}}
    if b.get("no_bed"):                          # T-054: only the ordinary bed is refused, the straw bed works (its rule stays the default one)
        a["minecraft:gameplay/bed_rule"] = {"can_set_spawn": "never", "can_sleep": "never", "error_message": {"translate": "block.minecraft.bed.no_sleep"}}
    if b.get("surface_slime"): a["minecraft:gameplay/surface_slime_spawn_chance"] = 0.5
    cold = b.get("temp", 0.6) < 0.15
    return {"attributes": a, "carvers": [], "features": [], "downfall": 0.8, "temperature": b.get("temp", 0.6), "has_precipitation": True,
            "effects": {"grass_color": b["grass"], "foliage_color": b["foliage"], "dry_foliage_color": b["foliage"], "water_color": b["water"]}}

# ------------------------------------------------------------------ the fading of the chapters by tiles (T-006, T-023, T-055)
# fillbiome works only in loaded chunks: a tile (32 x 32, two chunks by two) is applied when its chunks are loaded. Nobody looks through the whole
# list: once a second (biomes/tiles), and only while some tile waits, every player asks for the tiles of the cells of 64 x 64 (le.pcx, le.pcz) round
# his own, NEAR cells each way: 192 blocks, the 12 chunks of the view. A tile in a chunk that something else keeps loaded waits for a player.
# Scores of le.bio: #fade_<name> what the chapter wants (1 faded, 0 not), #bpend_<name> how many of its tiles differ, #bpend how many in all;
# #q_<name>_<x>_<z> what the tile shows (-1 unknown: applied anew), #c_<name>_<x>_<z> how many of a cell differ; #bver_<name> the list of the tiles
CELL, TILE, NEAR = 64, 32, 3
def fade_tiles(steps):
    """{(x, z) of a tile: [(x1, y1, z1, x2, y2, z2, from, to)]}: exactly the cells of 4 x 4 x 4 the rectangles touch, boxes of at most 32768 blocks"""
    out = {}
    for st in steps:
        y1, y2 = (v // 4 * 4 for v in st.get("y", [-64, 319]))
        for r in st["rects"]:
            x1, z1, x2, z2 = (v // 4 * 4 for v in r); x2 += 3; z2 += 3
            for tx in range(x1 // TILE, x2 // TILE + 1):
                for tz in range(z1 // TILE, z2 // TILE + 1):
                    for y in range(y1, y2 + 4, TILE):
                        out.setdefault((tx, tz), []).append((max(x1, tx * TILE), y, max(z1, tz * TILE), min(x2, tx * TILE + TILE - 1), min(y + TILE, y2 + 4) - 1, min(z2, tz * TILE + TILE - 1), st["from"], st["to"]))
    return out

def fade_files(fades):
    """the functions of biomes/gen for {name: steps}: {path without .mcfunction: lines}"""
    F, B = {}, "last_ember:biomes/gen/"; near = {}; w = lambda k, note, L: F.__setitem__(k, ["# generated by tools/gen_biomes.py: " + note] + L); total = "scoreboard players operation #bpend le.bio += #bpend_%s le.bio"
    for name, steps in fades.items():
        T = fade_tiles(steps); G = {}; want = "#fade_%s le.bio" % name; ver = zlib.crc32(repr(sorted(T.items())).encode()) & 0x7fffffff; pend = "#bpend_%s le.bio" % name
        for (x, z), boxes in sorted(T.items()):
            k = "%s_%d_%d" % (name, x, z); g = (x * TILE // CELL, z * TILE // CELL); G.setdefault(g, []).append((x, z, k)); gk = "#c_%s_%d_%d le.bio" % (name, *g)
            w("t/" + k, "the tile %d %d of '%s': faded when %s = 1, else back" % (x * TILE, z * TILE, name, want), [("execute if score %s matches 1 run " if on else "execute unless score %s matches 1 run ") % want + "fillbiome %d %d %d %d %d %d last_ember:%s replace last_ember:%s" % (*b[:6], *((b[7], b[6]) if on else b[6:])) for on in (1, 0) for b in boxes] +
              ["scoreboard players operation #q_%s le.bio = %s" % (k, want), "scoreboard players remove %s 1" % gk, "scoreboard players remove %s 1" % pend, "scoreboard players remove #bpend le.bio 1"])
        for g, L in G.items():
            w("c/%s_%d_%d" % (name, *g), "the tiles of '%s' in the cell %d %d that differ and whose chunks are loaded" % (name, *g), ["execute unless score #q_%s le.bio = %s %s run function %st/%s" % (k, want, " ".join("if loaded %d 0 %d" % (x * TILE + i, z * TILE + j) for i in (0, 16) for j in (0, 16)), B, k) for x, z, k in L])
            for i in range(-NEAR, NEAR + 1):
                for j in range(-NEAR, NEAR + 1): near.setdefault((g[0] + i, g[1] + j), []).append("execute if score #c_%s_%d_%d le.bio matches 1.. run function %sc/%s_%d_%d" % (name, *g, B, name, *g))
        w("count_" + name, "how many tiles of '%s' differ, by cells and in all" % name, ["scoreboard players set %s 0" % pend] + [l for g, L in sorted(G.items()) for gk in ["#c_%s_%d_%d le.bio" % (name, *g)] for l in
          ["scoreboard players set %s 0" % gk] + ["execute unless score #q_%s le.bio = %s run scoreboard players add %s 1" % (k, want, gk) for _, _, k in L] + ["scoreboard players operation %s += %s" % (pend, gk)]] + ["function %stotal" % B])
        w("init_" + name, "(biomes/setup) the tiles start not faded; another list of tiles than the last time: what they show is unknown, unless nothing was ever faded",
          ["execute unless score %s matches 0..1 run scoreboard players set %s 0" % (want, want), "execute unless score #bver_%s le.bio matches %d run function %snew_%s" % (name, ver, B, name), "function %scount_%s" % (B, name)])
        w("new_" + name, "a new list of tiles", ["scoreboard players set #bver_%s le.bio %d" % (name, ver), "scoreboard players set #q le.bio 0", "execute if score %s matches 1 run scoreboard players set #q le.bio -1" % want, "execute if score %s matches 1.. run scoreboard players set #q le.bio -1" % pend] + ["scoreboard players operation #q_%s le.bio = #q le.bio" % k for L in G.values() for _, _, k in L])
        for fn, v, what in (("fade", 1, "the faded versions"), ("unfade", 0, "back to the living versions (tests, admin)")):
            w("%s_%s" % (fn, name), "chapter '%s': %s, %d tiles; `replace` keeps the dithered borders. The tiles near a player at once, the others when a player comes near" % (name, what, len(T)), ["scoreboard players set %s %d" % (want, v), "function %scount_%s" % (B, name), "function last_ember:biomes/tiles"])
        print("fade_%s: %d tiles in %d cells" % (name, len(T), len(G)))
    w("total", "how many tiles differ in all chapters", ["scoreboard players set #bpend le.bio 0"] + ["execute if score #bpend_%s le.bio matches 1.. run " % n + total % n for n in fades]); w("init", "called from biomes/setup", ["function %sinit_%s" % (B, n) for n in fades])
    for (x, z), L in near.items(): w("p/%d_%d" % (x + 8192 // CELL, z + 8192 // CELL), "a player in the cell %d %d (from %d %d): the cells round him" % (x + 8192 // CELL, z + 8192 // CELL, x * CELL, z * CELL), L)
    return F

def write_fades(gdir, fades):
    shutil.rmtree(gdir, ignore_errors=True)
    for k, L in fade_files(fades).items(): p = os.path.join(gdir, k + ".mcfunction"); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write("\n".join(L) + "\n")

def main():
    for bid, b in reg["biomes"].items(): dump(os.path.join(OUT, f"worldgen/biome/{bid}.json"), biome(bid, b))
    write_fades(os.path.join(OUT, "function/biomes/gen"), reg["fade"])
    # paint spec for the offline painter
    layers = []
    for p in reg["paint"]:
        bid = p["id"] if ":" in p["id"] else f"last_ember:{p['id']}"
        layers.append({"biome": bid, "shape": p["shape"], "v": p["v"], "trans": p.get("trans", 0), "y": p.get("y", [-64, 319])})
    dump(os.path.join(ROOT, "biomes/paint.gen.json"), {"seed": 1013, "layers": layers})
    import subprocess; subprocess.run([sys.executable, os.path.join(ROOT, "tools/gen_sounds.py")], check=True)   # sounds.json is written by gen_sounds.py (T-018)
    print(f"{len(reg['biomes'])} biomes, {len(layers)} paint layers, {len(reg['slots'])} sound slots")

if __name__ == "__main__":
    main()
