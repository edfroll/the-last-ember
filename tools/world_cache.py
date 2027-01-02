#!/usr/bin/env python3
"""World cache: build the test world once per main commit, keep the archive in the repo branch `world-cache`, rebuild only what a task changed.

Two snapshots, both taken by tools/build/rebuild.sh with the server STOPPED (before the first start, so datapack state is pristine):
  gen    the generated natural world (pregen under `tick freeze`) + server/build/r1/nat.bin       key: seed, server jar, worldgen of the datapack, pregen area
  final  the built world before its first start + server/build/r1/*.bin/json/npz (inputs of the place steps), server/build/r2 (base.bin, ground.npz) + `snap/<place>/`:
         the chunks (region, entities, poi) of each place's box as they were just before its step of tools/build/r1_apply.sh
         (taken by tools/terrain.sh when it scans `<place>_pre.bin` with LE_SNAPDIR set)
Branch `world-cache` = one orphan commit (overwritten on every push): manifest.json + gen.tar.gz.NN + final.tar.gz.NN (parts < 95 MB).

  python3 tools/world_cache.py status            what the cache holds, what changed in the world inputs since its commit, the mode to use
  python3 tools/world_cache.py fetch             download the branch into server/cache/ (checks sha256 of every archive)
  python3 tools/world_cache.py restore gen|final put a snapshot into server/world (+ server/build/r1); the server must be stopped
  python3 tools/world_cache.py redo [place…]     restore final, put back the pre-step chunks of each place, re-run its step of r1_apply.sh,
                                                 then the tail (biomepaint, borders, sync). A place new since the cache is just run.
                                                 Without places: the ones `status` names. Places that depend on a named one
                                                 (DEPENDS: fens -> grotto; T-040: every later place whose snapshot box shares a
                                                 chunk with a redone one) are redone too (counted after the restore); snapshots go back latest first, steps
                                                 run in the order of r1_apply.sh.
  python3 tools/world_cache.py save gen|final    (rebuild.sh) pack the current world into server/cache/<name>.tar.gz + manifest
  python3 tools/world_cache.py rekey             (T-043) an archive made with the old composition of the generation key (our biomes in it): put the
                                                 new keys of `gen` and `final` into server/cache/manifest.json, after fetch
  python3 tools/world_cache.py push              upload server/cache/ to the branch: only worlds of origin/main (a commit in it, or one whose
                                                 world inputs equal main's); refuses to overwrite a newer cache; T-035b: refuses when the
                                                 generators of the places over this world (tools/build/places_gen.sh --check) give an output
                                                 other than the committed one (needs the world of `final` in server/: restore final first)
  python3 tools/world_cache.py push --bundle DIR the same checks and the same commit, but no git push (a session that cannot push):
                                                 DIR/world-cache.bundle.NN (git bundle of branch world-cache, parts < 95 MB) + the commit and
                                                 the lease (world-cache on origin now) to push it from elsewhere with --force-with-lease
Modes `status` prints: final (nothing in the world inputs changed: use the archive as is), redo <places> (only these places changed),
gen (the frame, Refuge, tools or biomes changed: rebuild.sh --cache = everything after pregen), scratch (seed/jar/worldgen/pregen changed)."""
import hashlib, json, os, re, shutil, struct, subprocess, sys, tarfile, time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRV = os.path.join(ROOT, "server"); WORLD = os.path.join(SRV, "world"); CACHE = os.path.join(SRV, "cache"); R1 = os.path.join(SRV, "build/r1")
R2 = os.path.join(SRV, "build/r2"); R2_FRAME = ("base.bin", "ground.npz", "r2.json", "r2.txt")   # T-041: what the archive keeps of the frame of R2
R3 = os.path.join(SRV, "build/r3"); R3_KEEP = ("base.bin", "ground.npz", "r3.json", "r3.txt")   # T-054: the same for the frame of R3 (+ what its places keep, see r2_keep)
BRANCH = "world-cache"; PART = 95 * 1024 * 1024
DIMS = ("region", "entities", "poi")
OW = "dimensions/minecraft/overworld"
# what makes the world before its first start (everything else -- datapack functions, resource pack, tests, docs -- acts at runtime)
WORLD_INPUTS = ("tools/build/", "tools/seedmap/", "tools/sculpt_specs/", "tools/terrain.sh", "tools/blockwriter.sh", "tools/biomepaint.sh",
                "tools/borders.sh", "tools/sculpt.sh", "tools/env.sh", "tools/gen_biomes.py", "tools/gen_bonfires.py", "tools/gen_gates.py",
                "biomes/", "bonfires/bonfires.txt", "gates/gates.txt", "datapack/data/minecraft/worldgen/", "datapack/data/last_ember/worldgen/")
NOT_WORLD = re.compile(r"tools/build/(.*_(routes|shots|walk)\.(py|sh)|r1_(check|render|routes|shots|walk|perf|gates_test|bonfires_test)\.(py|sh)|walkcheck\.py|routes\.py|watch_view\.py|places_gen\.sh|treasury_dp(_only)?\.py|(valley|black_water)_dp\.py|wayside_(dp|check|fight)\.py|landmarks_dp(_only)?\.py|(bands|path_traps)_dp(_only)?\.py|harbor_dp\.py|hunt_(plan|check|dp)\.py|(carrack|climb|ebb|tide|valley|ice|thorns|tunnel|isle)_check\.py|(climb|ebb|eyrie|thorns)_dp\.py|passes_nav\.py|thorns_fight\.py|r2_(walk_all|check|routes|shots|walk|perf|scan|test|load|mountain|gates_test)\.(py|sh))$")      # T-038: places_gen.sh only runs the generators; T-040: treasury_dp.py writes only functions (no block of it); T-050: harbor_dp.py and hunt_* too; T-052: wayside_dp.py, wayside_check.py
NOT_WORLD = re.compile(NOT_WORLD.pattern + r"|tools/build/r3_(check|perf|test)\.py$")      # T-054
NOT_WORLD = re.compile(NOT_WORLD.pattern + r"|tools/build/(post|wall)_(dp|check|routes|shots|walk)\.(py|sh)$")      # T-056
NOT_WORLD = re.compile(NOT_WORLD.pattern + r"|tools/build/(silence_(dp|check|routes|shots|walk)\.(py|sh)|cold_dp\.py)$")      # T-057
# T-053: these texts are known to give the world of the archive block for block (the names of the snapshots written in full, `redo` compared with
# the archive; gen_bonfires.py writes only functions and zones): the git hash of the file; any later edit counts again
SAME = {"tools/build/isle_step.sh": "937832e446f87989db6478177bc5e55b82c3cc1e", "tools/build/tunnel_step.sh": "b86837ad98041228a119258352cd0eaebbfd32f3",
        "tools/gen_bonfires.py": "034226bec5ea7d45b5ef6f694b759c96d8269c74",
        "isle": "9383f1a52e21890aa5c56e79a67fa27768f76e16", "tunnel": "044f786fd71cb92d0457088cfceef9060d29f3c8"}          # (the last two: the sections of the places)
# T-055: only numbers of fights, functions and the tiles of the fading (runtime): `redo ebb tide carrack ice isle thorns` + the tail = the archive, 0 blocks and biome cells
SAME.update({"tools/gen_biomes.py": "1b4c154c27152fab8830c68577249e0e973791a0",
             "tools/build/carrack_dp.py": "e7cee80473698498ed3f56444ac463b885b56557",
             "tools/build/isle_dp.py": "f2ae27d11130c3210b8e5f5015f9c0cc857eff11",
             "tools/build/thorns_dragon.py": "2512deb332d3b289a3a7eaae352e9ebcb875301a",
             "tools/build/tide_dp.py": "4c77f502aacb024adfc541f7b86485bcabc8fd9b"})          # (the last one after the answers of HQ of 28.12: `redo tide` = the archive, 0)
# a place whose step writes into the box of a later place's step: redoing it redoes the later one too (T-034: the channel of the Grotto
# cuts the edge of the bowl of the Fens)
DEPENDS = {"fens": ["grotto", "contracts"], "heather": ["contracts"]}   # T-037: the pool of the womb is in the Fens, the burrow in Heather
GEN_INPUTS = ("datapack/data/minecraft/worldgen/", "datapack/data/last_ember/worldgen/", "tools/build/pregen.py")
OUR_BIOMES = "datapack/data/last_ember/worldgen/biome/"


def r2_keep():
    """T-042: + of its places: the first scans of their ground (<box>_before.npz) and their json"""
    if not os.path.isdir(R2): return []
    return [f for f in R2_FRAME if os.path.exists(os.path.join(R2, f))] + sorted(f for f in os.listdir(R2) if f not in R2_FRAME and f.endswith(("_before.npz", ".json")))


def r3_keep():
    """T-054: the frame of R3 and, later, the first scans and the json of its places"""
    if not os.path.isdir(R3): return []
    return [f for f in R3_KEEP if os.path.exists(os.path.join(R3, f))] + sorted(f for f in os.listdir(R3) if f not in R3_KEEP and f != "diff.json" and f.endswith(("_before.npz", ".json")))


def sh(*a, **kw):
    return subprocess.run(a, cwd=ROOT, check=kw.pop("check", True), capture_output=True, text=True, **kw).stdout.strip()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()


def gen_key(ref=None, legacy=False):
    """hash of what the generated natural world depends on (working tree, so an uncommitted change counts; ref: the files of that commit).
    T-043: without our biomes (last_ember/worldgen/biome/): no chunk is generated with them, they are painted afterwards (tools/biomepaint.sh);
    legacy = the key of the archives made before that, with them (only for `rekey`)"""
    def names(top):
        if ref: return sh("git", "ls-tree", "-r", "--name-only", ref, "--", top.rstrip("/")).splitlines()
        p = os.path.join(ROOT, top)
        return [top] if os.path.isfile(p) else sorted(os.path.relpath(os.path.join(d, f), ROOT) for d, _, fs in os.walk(p) for f in fs)
    def data(f):
        if ref: return subprocess.run(["git", "show", "%s:%s" % (ref, f)], cwd=ROOT, capture_output=True, check=True).stdout
        return open(os.path.join(ROOT, f), "rb").read()
    h = hashlib.sha1()
    h.update(open(os.path.join(SRV, "server.properties")).read().split("level-seed=")[1].split("\n")[0].encode())
    h.update(sha256(os.path.join(SRV, "server-26.3.jar")).encode())
    h.update("".join(l for l in data("tools/build/rebuild.sh").decode().splitlines(keepends=True) if "pregen.py" in l and not l.startswith("#")).encode())
    for top in GEN_INPUTS:
        for f in names(top):
            if f.startswith(OUR_BIOMES) and not legacy: continue
            h.update(f.encode()); h.update(data(f))
    return h.hexdigest()


def rekey():
    """T-043: the keys of a manifest made with the old composition of gen_key -> the new one, for `gen` and for `final`; only when the stored
    key is really the old key of the commit the snapshot was made from. Harmless to repeat."""
    m = load_manifest()
    for name, field in (("gen", "key"), ("final", "gen_key")):
        if name not in m: continue
        c = m[name]["commit"]; new = gen_key(c)
        if m[name].get(field) == new: print("%s: the key is already the new one (%s)" % (name, new[:10])); continue
        if m[name].get(field) != gen_key(c, legacy=True): sys.exit("%s: the stored key %s is neither the old nor the new key of %s" % (name, m[name].get(field), c[:10]))
        print("%s: %s -> %s" % (name, m[name][field][:10], new[:10])); m[name][field] = new
    json.dump(m, open(manifest_path(), "w"), indent=1)


# ---------------------------------------------------------------- chunk snapshots (anvil files: 4 KiB sectors, header of 1024 offsets)
def _read_header(data):
    return [struct.unpack_from(">I", data, i * 4)[0] for i in range(1024)] if len(data) >= 8192 else [0] * 1024


def chunks_of_box(x1, z1, x2, z2):
    return [(cx, cz) for cx in range(x1 >> 4, (x2 >> 4) + 1) for cz in range(z1 >> 4, (z2 >> 4) + 1)]


def snap_save(world, box, out):
    """copy the raw stored chunks (compressed as they are) of the box into out/<dim>/<cx>_<cz>.bin (+ .mcc for external chunks)"""
    os.makedirs(out, exist_ok=True)
    json.dump({"box": box}, open(os.path.join(out, "box.json"), "w"))
    n = 0
    for dim in DIMS:
        os.makedirs(os.path.join(out, dim), exist_ok=True)
        cache = {}
        for cx, cz in chunks_of_box(*box):
            rf = os.path.join(world, OW, dim, "r.%d.%d.mca" % (cx >> 5, cz >> 5))
            if rf not in cache: cache[rf] = open(rf, "rb").read() if os.path.exists(rf) else b""
            data = cache[rf]; hdr = _read_header(data); off = hdr[(cx & 31) + (cz & 31) * 32]
            if not off: continue
            sec = off >> 8; length = struct.unpack_from(">I", data, sec * 4096)[0]
            open(os.path.join(out, dim, "%d_%d.bin" % (cx, cz)), "wb").write(data[sec * 4096: sec * 4096 + 4 + length])
            if data[sec * 4096 + 4] & 128:   # oversized chunk kept in c.<x>.<z>.mcc next to the region file
                shutil.copy(os.path.join(os.path.dirname(rf), "c.%d.%d.mcc" % (cx, cz)), os.path.join(out, dim, "%d_%d.mcc" % (cx, cz)))
            n += 1
    return n


def snap_restore(world, snap):
    """put the snapshot's chunks back (appended to the region file, header pointed at them); chunks of the box missing in the snapshot
    are removed. Stale sectors stay in the file as free space (the game compacts nothing, it just reuses)."""
    box = json.load(open(os.path.join(snap, "box.json")))["box"]; n = 0
    for dim in DIMS:
        byreg = {}
        for cx, cz in chunks_of_box(*box): byreg.setdefault((cx >> 5, cz >> 5), []).append((cx, cz))
        for (rx, rz), cks in byreg.items():
            rf = os.path.join(world, OW, dim, "r.%d.%d.mca" % (rx, rz))
            data = bytearray(open(rf, "rb").read()) if os.path.exists(rf) else bytearray()
            if len(data) < 8192: data = bytearray(8192)
            changed = False
            for cx, cz in cks:
                i = (cx & 31) + (cz & 31) * 32
                src = os.path.join(snap, dim, "%d_%d.bin" % (cx, cz))
                mcc = os.path.join(os.path.dirname(rf), "c.%d.%d.mcc" % (cx, cz))
                if os.path.exists(mcc): os.remove(mcc)
                if not os.path.exists(src):
                    if struct.unpack_from(">I", data, i * 4)[0]: struct.pack_into(">I", data, i * 4, 0); changed = True
                    continue
                blob = open(src, "rb").read()
                if os.path.exists(src[:-4] + ".mcc"): shutil.copy(src[:-4] + ".mcc", mcc)
                if len(data) % 4096: data.extend(b"\0" * (4096 - len(data) % 4096))
                sec = len(data) // 4096; cnt = (len(blob) + 4095) // 4096
                data.extend(blob); data.extend(b"\0" * (cnt * 4096 - len(blob)))
                struct.pack_into(">I", data, i * 4, (sec << 8) | cnt)
                struct.pack_into(">I", data, 4096 + i * 4, int(time.time()))
                changed = True; n += 1
            if changed:
                os.makedirs(os.path.dirname(rf), exist_ok=True); open(rf, "wb").write(bytes(data))
    return n


# ---------------------------------------------------------------- r1_apply.sh sections
def place_text(lines):
    """a section's text with the step scripts it calls (tools/build/<x>_step.sh) inlined: their edits count as the section's"""
    out = []
    for l in lines:
        out.append(l)
        m = re.match(r"\s*(tools/build/\w+\.sh)\b", l)
        if m and os.path.exists(os.path.join(ROOT, m.group(1))): out.append(open(os.path.join(ROOT, m.group(1))).read())
    return "".join(out)


def aliases(lines):
    """other names a place goes by: `r1_check.py places cemetery+lodge` (T-035: every name after `places`, `a b` or `a+b`), the
    `<name>_pre.bin` scans of its step and the step script's own name (tools/build/<name>_step.sh)"""
    t = place_text(lines); out = []
    for m in re.finditer(r"r1_check\.py places ([\w+ ]+)", t): out += [w for w in re.split(r"[+ ]", m.group(1).strip()) if w]
    out += re.findall(r"/(\w+)_pre\.bin", t)
    out += re.findall(r"tools/build/(\w+)_step\.sh", "".join(lines))
    return list(dict.fromkeys(out))


def snaps(lines):
    """the snapshot names of a section: every `<name>_pre.bin` its step scans (T-035: one step, two boxes far apart)"""
    return list(dict.fromkeys(re.findall(r"/(\w+)_pre\.bin", place_text(lines))))


def sec_hash(lines): return hashlib.sha1(place_text(lines).encode()).hexdigest()


def apply_sections(text=None):
    """{'frame': lines, '<place>': lines, 'tail': lines} of tools/build/r1_apply.sh: a place's section starts at its `# T-0NN:` comment,
    it is named by the `<place>_pre.bin` it scans; the tail starts at tools/biomepaint.sh"""
    own = text is None
    if own: text = open(os.path.join(ROOT, "tools/build/r1_apply.sh")).read()
    secs = {}; cur = "head"; buf = []
    def close():
        if not buf: return
        name = cur
        if cur == "place":
            st = re.search(r"^\s*tools/build/(\w+)_step\.sh\b", "".join(buf), re.M)     # T-035: a step script names its section
            m = re.search(r"/(\w+)_pre\.bin", place_text(buf)); name = st.group(1) if st else (m.group(1) if m else "place%d" % len(secs))
        secs[name] = list(buf)
    for line in text.splitlines(keepends=True):
        if re.match(r"# T-0\d\d", line) and cur in ("frame", "place"):
            close(); cur = "place"; buf.clear()
        elif line.startswith("tools/biomepaint.sh") and cur != "tail":
            close(); cur = "tail"; buf.clear()
        elif cur == "head" and line.startswith("python3 tools/build/r1.py"):
            close(); cur = "frame"; buf.clear()
        buf.append(line)
    close()
    if own and os.path.exists(os.path.join(ROOT, "tools/build/r2_apply.sh")):      # T-041: the frame of R2 = one section between the places of R1 and the tail
        tail = secs.pop("tail", None); secs["r2"] = ["tools/build/r2_apply.sh\n"]
        secs.update(r2_places())                                                    # T-042: the places of R2 after its frame
        if os.path.exists(os.path.join(ROOT, "tools/build/r3_apply.sh")): secs["r3"] = ["tools/build/r3_apply.sh\n"]; secs.update(r2_places("r3_places.sh"))      # T-054: the frame of R3, then its places
        if tail is not None: secs["tail"] = tail
    return secs


def r2_places(script="r2_places.sh"):
    """T-042: the places of R2: the sections of tools/build/r2_places.sh (same rules as r1_apply.sh: a section starts at its `# T-0NN:`
    comment and is named by the tools/build/<place>_step.sh it calls; everything from tools/biomepaint.sh on is the tail of that script,
    the same as r1_apply.sh's)"""
    f = os.path.join(ROOT, "tools/build", script)
    if not os.path.exists(f): return {}
    secs = {}; buf = []
    def close():
        m = re.search(r"^\s*tools/build/(\w+)_step\.sh\b", "".join(buf), re.M)
        if m: secs[m.group(1)] = list(buf)
    for line in open(f).read().splitlines(keepends=True):
        if line.startswith("tools/biomepaint.sh"): break
        if re.match(r"# T-0\d\d:", line): close(); buf = []
        buf.append(line)
    close()
    return secs


def run_lines(lines, log):
    script = "set -euo pipefail\ncd %s\n%s" % (ROOT, "".join(l for l in lines if not l.startswith(("set -", "cd "))))
    with open(log, "a") as f:
        r = subprocess.run(["bash", "-c", script], cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    if r.returncode: sys.exit("step failed (exit %d), see %s" % (r.returncode, log))


# ---------------------------------------------------------------- archives
def manifest_path(): return os.path.join(CACHE, "manifest.json")


def load_manifest(path=None):
    p = path or manifest_path()
    return json.load(open(p)) if os.path.exists(p) else {}


def save(name):
    os.makedirs(CACHE, exist_ok=True)
    if subprocess.run(["pgrep", "-f", "server-26.3.jar"], capture_output=True).returncode == 0: sys.exit("stop the server first")
    out = os.path.join(CACHE, name + ".tar.gz"); tmp = out + ".tmp"
    with tarfile.open(tmp, "w:gz", compresslevel=1) as t:
        for top in ("level.dat", "data", "players", "dimensions"):
            p = os.path.join(WORLD, top)
            if os.path.exists(p): t.add(p, arcname="world/" + top)
        if name == "gen":
            t.add(os.path.join(R1, "nat.bin"), arcname="r1/nat.bin")
        else:
            for f in sorted(os.listdir(R1)):
                if f.endswith((".bin", ".json", ".npz", ".txt")): t.add(os.path.join(R1, f), arcname="r1/" + f)
            for f in r2_keep(): t.add(os.path.join(R2, f), arcname="r2/" + f)
            for f in r3_keep(): t.add(os.path.join(R3, f), arcname="r3/" + f)
            snaps = os.path.join(CACHE, "snap")
            if os.path.isdir(snaps): t.add(snaps, arcname="snap")
    os.replace(tmp, out)
    m = load_manifest()
    head = sh("git", "rev-parse", "HEAD"); dirty = bool(sh("git", "status", "--porcelain", "--", *WORLD_INPUTS, "tools/build/r1_apply.sh"))
    m[name] = {"commit": head, "dirty": dirty, "made": time.strftime("%Y-%m-%d %H:%M:%S"), "sha256": sha256(out), "size": os.path.getsize(out)}
    if name == "gen": m["gen"]["key"] = gen_key()
    else:
        m["final"]["gen_key"] = gen_key(); m["final"]["sections"] = {k: sec_hash(v) for k, v in apply_sections().items()}
        m["final"]["r1_hash"] = r1_hash()
    json.dump(m, open(manifest_path(), "w"), indent=1)
    print("saved %s: %.1f MB, commit %s%s" % (out, os.path.getsize(out) / 1e6, head[:10], " (uncommitted world inputs!)" if dirty else ""))


def restore(name):
    if subprocess.run(["pgrep", "-f", "server-26.3.jar"], capture_output=True).returncode == 0: sys.exit("stop the server first")
    m = load_manifest(); arc = os.path.join(CACHE, name + ".tar.gz")
    if name not in m or not os.path.exists(arc): sys.exit("no %s snapshot in server/cache: python3 tools/world_cache.py fetch" % name)
    if sha256(arc) != m[name]["sha256"]: sys.exit("%s: sha256 does not match the manifest" % arc)
    for top in ("level.dat", "level.dat_old", "data", "players", "dimensions", "session.lock"):
        p = os.path.join(WORLD, top)
        if os.path.isdir(p): shutil.rmtree(p)
        elif os.path.exists(p): os.remove(p)
    if name == "final": shutil.rmtree(os.path.join(CACHE, "snap"), ignore_errors=True); shutil.rmtree(R2, ignore_errors=True); shutil.rmtree(R3, ignore_errors=True)
    os.makedirs(R1, exist_ok=True)
    with tarfile.open(arc) as t:
        for mem in t.getmembers():
            if mem.name.startswith("world/"): mem.name = mem.name[6:]; t.extract(mem, WORLD, filter="data")
            elif mem.name.startswith("r1/"): mem.name = mem.name[3:]; t.extract(mem, R1, filter="data")
            elif mem.name.startswith("r2/"): mem.name = mem.name[3:]; os.makedirs(R2, exist_ok=True); t.extract(mem, R2, filter="data")
            elif mem.name.startswith("r3/"): mem.name = mem.name[3:]; os.makedirs(R3, exist_ok=True); t.extract(mem, R3, filter="data")
            elif mem.name.startswith("snap"): t.extract(mem, CACHE, filter="data")
    os.makedirs(os.path.join(WORLD, "datapacks"), exist_ok=True)   # the datapack of this checkout (offline tools read its biomes)
    subprocess.run(["rsync", "-a", "--delete", os.path.join(ROOT, "datapack") + "/", os.path.join(WORLD, "datapacks/last_ember") + "/"], check=True)
    print("restored %s (commit %s, made %s)" % (name, m[name]["commit"][:10], m[name]["made"]))


def fetch():
    os.makedirs(CACHE, exist_ok=True)
    r = subprocess.run(["git", "fetch", "--depth", "1", "origin", "+refs/heads/%s:refs/remotes/origin/%s" % (BRANCH, BRANCH)], cwd=ROOT, capture_output=True, text=True)
    if r.returncode: sys.exit("no branch %s on origin yet (%s)" % (BRANCH, r.stderr.strip()[-200:]))
    ref = "origin/" + BRANCH
    m = json.loads(sh("git", "show", ref + ":manifest.json"))
    for name in ("gen", "final"):
        if name not in m: continue
        out = os.path.join(CACHE, name + ".tar.gz")
        if os.path.exists(out) and sha256(out) == m[name]["sha256"]: continue
        with open(out + ".tmp", "wb") as f:
            for part in m[name]["parts"]:
                f.write(subprocess.run(["git", "show", "%s:%s" % (ref, part)], cwd=ROOT, capture_output=True, check=True).stdout)
        if sha256(out + ".tmp") != m[name]["sha256"]: sys.exit("%s: sha256 mismatch after download" % name)
        os.replace(out + ".tmp", out)
    json.dump(m, open(manifest_path(), "w"), indent=1)
    print("fetched: " + ", ".join("%s %s (%.0f MB)" % (n, m[n]["commit"][:10], m[n]["size"] / 1e6) for n in ("gen", "final") if n in m))


def r1_hash():
    """the inputs of the place generators that are kept with the world (server/build/r1: scans, caches, json)"""
    h = hashlib.sha256()
    for f in sorted(os.listdir(R1)):
        if f.endswith((".bin", ".json", ".npz", ".txt")): h.update(f.encode()); h.update(open(os.path.join(R1, f), "rb").read())
    for f in r2_keep(): h.update(("r2/" + f).encode()); h.update(open(os.path.join(R2, f), "rb").read())
    for f in r3_keep(): h.update(("r3/" + f).encode()); h.update(open(os.path.join(R3, f), "rb").read())
    return h.hexdigest()


def gen_check(m):
    """T-035b: the output of the generators that depends on the world (functions, templates, zones of the places) is committed only
    together with the archive of that world: the generators of the frame and the places run over this world (python only, nothing is
    written into it) and their output must be the committed one"""
    if sh("git", "status", "--porcelain", "--untracked-files=all"):
        sys.exit("the working tree is not clean: the check compares the generators' output with the commit (git status)")
    if m["final"].get("r1_hash") and r1_hash() != m["final"]["r1_hash"]:
        sys.exit("server/build/r1 is not the one of the final snapshot: python3 tools/world_cache.py restore final, then push")
    print("checking the output of the place generators against the commit (tools/build/places_gen.sh --check, ~15 min)...")
    r = subprocess.run([os.path.join(ROOT, "tools/build/places_gen.sh"), "--check"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        sys.exit("NOT PUSHED: the output of the generators over this world is not the committed one (rule T-035b: commit the output of "
                 "this world, then save and push; log server/debug/places_gen.log):\n" + r.stdout[-2500:])
    print(r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "places_gen: OK")


def push(bundle=None):
    m = load_manifest()
    for name in ("gen", "final"):
        if name not in m: sys.exit("nothing to push: no %s snapshot (tools/build/rebuild.sh makes both)" % name)
        if m[name].get("dirty"): sys.exit("%s was built with uncommitted world inputs: commit, rebuild, push" % name)
    gen_check(m)
    sh("git", "fetch", "origin", "main")
    main = sh("git", "rev-parse", "origin/main")
    for name in ("gen", "final"):   # a world of a branch whose world inputs are those of main counts as main's (recorded as main's commit)
        c = m[name]["commit"]
        if subprocess.run(["git", "merge-base", "--is-ancestor", c, "origin/main"], cwd=ROOT).returncode == 0: continue
        if subprocess.run(["git", "diff", "--quiet", c, main, "--", *WORLD_INPUTS, "tools/build/r1_apply.sh"], cwd=ROOT).returncode == 0:
            m[name]["commit"] = main; continue
        sys.exit("%s was built from %s: not in origin/main and its world inputs differ from main's" % (name, c[:10]))
    commit = m["final"]["commit"]
    old = subprocess.run(["git", "ls-remote", "origin", "refs/heads/" + BRANCH], cwd=ROOT, capture_output=True, text=True).stdout.split()
    lease = old[0] if old else ""
    if lease:
        sh("git", "fetch", "--depth", "1", "origin", "+refs/heads/%s:refs/remotes/origin/%s" % (BRANCH, BRANCH))
        prev = json.loads(sh("git", "show", "origin/%s:manifest.json" % BRANCH))["final"]["commit"]
        if prev != commit and subprocess.run(["git", "merge-base", "--is-ancestor", prev, commit], cwd=ROOT).returncode:
            sys.exit("the cache on origin (%s) is not older than this world (%s): not overwriting" % (prev[:10], commit[:10]))
    entries = []
    for name in ("gen", "final"):
        arc = os.path.join(CACHE, name + ".tar.gz"); parts = []
        with open(arc, "rb") as f:
            k = 0
            while True:
                b = f.read(PART)
                if not b: break
                pname = "%s.tar.gz.%02d" % (name, k); k += 1
                blob = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=ROOT, input=b, capture_output=True, check=True).stdout.decode().strip()
                entries.append("100644 blob %s\t%s" % (blob, pname)); parts.append(pname)
        m[name]["parts"] = parts
    mj = json.dumps(m, indent=1).encode()
    mb = subprocess.run(["git", "hash-object", "-w", "--stdin"], cwd=ROOT, input=mj, capture_output=True, check=True).stdout.decode().strip()
    entries.append("100644 blob %s\tmanifest.json" % mb)
    tree = subprocess.run(["git", "mktree"], cwd=ROOT, input="\n".join(entries) + "\n", capture_output=True, text=True, check=True).stdout.strip()
    msg = "world cache for main %s (gen %s)" % (commit[:10], m["gen"]["commit"][:10])
    c = subprocess.run(["git", "commit-tree", tree, "-m", msg], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    if bundle: return push_bundle(m, c, lease, msg, bundle)
    args = ["git", "push", "--force-with-lease=refs/heads/%s:%s" % (BRANCH, lease), "origin", "%s:refs/heads/%s" % (c, BRANCH)]
    for attempt in range(4):
        r = subprocess.run(args, cwd=ROOT, capture_output=True, text=True)
        if r.returncode == 0: break
        if "stale info" in r.stderr or "rejected" in r.stderr: sys.exit("push rejected (someone updated the cache): " + r.stderr[-300:])
        time.sleep(2 ** (attempt + 1))
    else: sys.exit("push failed: " + r.stderr[-300:])
    json.dump(m, open(manifest_path(), "w"), indent=1)
    print("pushed %s: %s" % (BRANCH, msg))


def push_bundle(m, c, lease, msg, out):
    """the commit push() would upload, as a git bundle of refs/heads/world-cache cut into parts < 95 MB (for a session without push rights)"""
    out = os.path.abspath(out); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.startswith("world-cache.bundle"): os.remove(os.path.join(out, f))
    full = os.path.join(out, "world-cache.bundle")
    sh("git", "update-ref", "refs/heads/" + BRANCH, c)   # a local branch only to name the ref inside the bundle
    sh("git", "bundle", "create", full, "refs/heads/" + BRANCH)
    sh("git", "bundle", "verify", full)
    digest = sha256(full); parts = []
    with open(full, "rb") as f:
        k = 0
        while True:
            b = f.read(PART)
            if not b: break
            pname = "world-cache.bundle.%02d" % k; k += 1
            open(os.path.join(out, pname), "wb").write(b); parts.append(pname)
    os.remove(full)
    json.dump(m, open(manifest_path(), "w"), indent=1)
    lease_txt = lease or "(none: the branch is not on origin yet)"
    info = ("commit %s\nlease %s\nsha256 %s\nparts %s\nmessage %s\n" % (c, lease_txt, digest, " ".join(parts), msg))
    open(os.path.join(out, "world-cache.txt"), "w").write(info)
    print("bundle of %s in %s:" % (BRANCH, out))
    for p in parts: print("  %s  %.1f MB" % (p, os.path.getsize(os.path.join(out, p)) / 1e6))
    print(info.rstrip())
    print("push from a clone with rights:\n  cat world-cache.bundle.?? > world-cache.bundle   # sha256 above\n"
          "  git fetch world-cache.bundle %s:%s-new\n"
          "  git push --force-with-lease=refs/heads/%s:%s origin %s-new:refs/heads/%s\n"
          "  python3 tools/world_cache.py fetch && python3 tools/world_cache.py status"
          % (BRANCH, BRANCH, BRANCH, lease, BRANCH, BRANCH))


# ---------------------------------------------------------------- what to rebuild
def plan(m=None):
    """(mode, places, changed files)"""
    m = m or load_manifest()
    if "final" not in m: return "scratch", [], ["no cache (fetch first)"]
    base = m["final"]["commit"]
    if subprocess.run(["git", "cat-file", "-e", base + "^{commit}"], cwd=ROOT).returncode:
        sh("git", "fetch", "origin", "main", check=False)
    if gen_key() != m["final"].get("gen_key"):
        return ("gen" if "gen" in m and gen_key() == m["gen"].get("key") else "scratch"), [], ["generation inputs (seed, jar, worldgen, pregen)"]
    changed = [f for f in sh("git", "diff", "--name-only", base, "--", *WORLD_INPUTS, "tools/build/r1_apply.sh").splitlines()]
    changed += [l.split(None, 1)[1] for l in sh("git", "status", "--porcelain", "--", *WORLD_INPUTS, "tools/build/r1_apply.sh").splitlines() if l.strip()]   # (sh strips the first line's leading space)
    changed = sorted(set(f for f in changed if not NOT_WORLD.search(f) and not (f in SAME and os.path.isfile(os.path.join(ROOT, f)) and sh("git", "hash-object", f) == SAME[f])))
    secs = apply_sections(); old = m["final"].get("sections", {})
    places = [k for k in secs if k not in ("head", "frame", "tail")]
    redo = set(k for k in places if sec_hash(secs[k]) not in (old.get(k), SAME.get(k)))
    if any(old.get(k) != sec_hash(secs[k]) for k in ("frame", "tail") if k in secs):
        return "gen", [], changed + ["r1_apply.sh: frame/tail lines"]
    rest = []
    for f in changed:
        if f in ("tools/build/r1_apply.sh", "tools/build/r2_places.sh", "tools/build/r3_places.sh"): continue
        b = os.path.basename(f)
        owner = [p for p in places if any(b.startswith(("r1_%s." % n, "r2_%s." % n, "%s_" % n, "%s." % n)) for n in [p] + aliases(secs[p]))]
        own = [p for p in owner if p not in ("r2", "r3")] or owner      # T-042: r2_<place>.py is the place's, not the frame's
        if owner: redo.update(own)
        else: rest.append(f)
    if rest: return "gen", [], rest
    if redo: return "redo", with_deps(redo, places, secs), changed
    return "final", [], changed


def status():
    m = load_manifest()
    for n in ("gen", "final"):
        if n in m: print("%-5s commit %s  made %s  %.0f MB%s" % (n, m[n]["commit"][:10], m[n]["made"], m[n]["size"] / 1e6, "  (dirty)" if m[n].get("dirty") else ""))
    mode, places, changed = plan(m)
    print("changed world inputs since the cache: %s" % (", ".join(changed) if changed else "none"))
    print("mode: %s%s" % (mode, (" " + " ".join(places)) if places else ""))
    print({"final": "  -> python3 tools/world_cache.py restore final && tools/build/rebuild.sh --start-only   (nothing to rebuild)",
           "redo": "  -> python3 tools/world_cache.py redo " + " ".join(places) + "   (redo itself adds the neighbours it would hurt)",
           "gen": "  -> tools/build/rebuild.sh --cache   (everything after the generation of chunks)",
           "scratch": "  -> tools/build/rebuild.sh            (from scratch)"}[mode])


def archive_boxes():
    """T-052: {snapshot: box} out of final.tar.gz itself, for a clone where nothing was restored yet (kept in server/cache/boxes.json by the archive's sha256)"""
    sha = load_manifest().get("final", {}).get("sha256"); arc = os.path.join(CACHE, "final.tar.gz"); f = os.path.join(CACHE, "boxes.json")
    if not sha or not os.path.exists(arc): return {}
    if os.path.exists(f):
        b = json.load(open(f))
        if b["sha256"] == sha: return b["boxes"]
    boxes = {}
    with tarfile.open(arc) as t:
        for mem in t:
            q = re.fullmatch(r"snap/([^/]+)/box\.json", mem.name)
            if q: boxes[q.group(1)] = json.load(t.extractfile(mem))["box"]
    json.dump({"sha256": sha, "boxes": boxes}, open(f, "w")); return boxes


def snap_chunks(secs, p):
    """the chunks a redo of place p puts back: those of the boxes of its snapshots (server/cache/snap/<name>/box.json, or the archive's)"""
    out = set()
    for sn in snaps(secs[p]) or [p]:
        f = os.path.join(CACHE, "snap", sn, "box.json")
        box = json.load(open(f))["box"] if os.path.exists(f) else archive_boxes().get(sn)
        if box: out.update(chunks_of_box(*box))
    return out


def with_deps(names, order, secs=None):
    """the places and those that depend on them, in the order of r1_apply.sh: DEPENDS, and (T-040) every later place whose snapshot
    box shares a chunk with the snapshot box of a place redone -- putting a snapshot back reverts whole chunks, a later step's blocks
    in them too (`redo castle` took back the footpath of camp 3 of the bands, T-036b, at x 320..362)"""
    if secs is None: secs = apply_sections()
    ch = {p: snap_chunks(secs, p) for p in order if p in secs}
    todo = set(names)
    for i, p in enumerate(order):
        if p not in todo: continue
        todo.update(d for d in DEPENDS.get(p, []) if d in order)
        if p == "r2": todo.update(q for q in r2_places() if q in order)      # T-042: the snapshot of the frame covers every place of R2
        if p == "r3": todo.update(q for q in r2_places("r3_places.sh") if q in order)      # T-054: the same for R3
        todo.update(q for q in order[i + 1:] if ch.get(p) and ch[p] & ch.get(q, set()))
    return [p for p in order if p in todo]


def redo(places):
    if not places:
        mode, places, _ = plan()
        if mode != "redo": sys.exit("status says %s, not redo" % mode)
    secs = apply_sections(); order = [k for k in secs if k not in ("head", "frame", "tail")]
    bad = [p for p in places if p not in secs]
    if bad: sys.exit("no section %s in tools/build/r1_apply.sh (have: %s)" % (" ".join(bad), ", ".join(order)))
    log = os.path.join(SRV, "debug/world_cache_redo.log"); os.makedirs(os.path.dirname(log), exist_ok=True)
    open(log, "w").close()
    t0 = time.time(); restore("final")        # before with_deps: the neighbours are counted by the snapshots just unpacked (T-052: in a clean clone there were none, `redo ebb` lost blocks of tide)
    named = set(places); places = with_deps(places, order, secs); more = [p for p in places if p not in named]
    print("redo: %s%s" % (" ".join(places), "  (neighbours added: %s)" % " ".join(more) if more else ""))
    os.environ["LE_SNAPDIR"] = os.path.join(CACHE, "snap")
    # the snapshots go back latest first: where boxes overlap (fens and grotto) the chunks end as they were before the earliest step
    for p in reversed(places):
        for sn in snaps(secs[p]) or [p]:
            snap = os.path.join(CACHE, "snap", sn)
            if os.path.isdir(snap): print("  %s: %d chunks put back (%s)" % (p, snap_restore(WORLD, snap), sn))
            else: print("  %s: new since the cache, its box (%s) is untouched in the archive" % (p, sn))
    for p in places:
        print("  %s: step" % p); run_lines(secs[p], log)
    print("  tail (biomes, borders, sync)"); run_lines(secs["tail"], log)
    print("redo done in %d s (log %s); now: tools/build/rebuild.sh --start-only" % (time.time() - t0, log))


def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return
    cmd = a[0]
    if cmd == "status": status()
    elif cmd == "fetch": fetch()
    elif cmd == "restore": restore(a[1])
    elif cmd == "save": save(a[1])
    elif cmd == "push":
        if a[1:2] == ["--bundle"] and len(a) == 3: push(bundle=a[2])
        elif len(a) == 1: push()
        else: sys.exit("usage: world_cache.py push [--bundle DIR]")
    elif cmd == "redo": redo(a[1:])
    elif cmd == "snap": print("snap %s: %d chunks" % (a[6], snap_save(a[1], [int(v) for v in a[2:6]], a[6])))
    elif cmd == "unsnap": print("unsnap: %d chunks" % snap_restore(a[1], a[2]))
    elif cmd == "sections": print({k: len(v) for k, v in apply_sections().items()})
    elif cmd == "key": print(gen_key())
    elif cmd == "rekey": rekey()
    else: print(__doc__); sys.exit(1)


if __name__ == "__main__":
    main()
