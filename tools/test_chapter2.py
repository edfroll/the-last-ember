#!/usr/bin/env python3
"""T-047 section 9: chapter II in a row on the common world (Harbor, Isle, Chalice, Gate): the mist opens to the bearer of the Drop, the keeper is
beaten by two clients with thrown tridents (no /damage), the Shell is taken by hand and laid by hand; the other three things are given by command;
then the event, the fading of the isle, the open gate, a restart. Cam and Cam2 in the game, nobody in the Refuge. The numbers of the fight are printed.
Usage: python3 tools/test_chapter2.py"""
import importlib.util, math, os, re, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(n):
    sp = importlib.util.spec_from_file_location(n, os.path.join(ROOT, f"tools/{n}.py")); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
I, C = load("test_isle"), load("test_chalice"); R, tc, tv, wait, count, tpp, look, passed, pos, have = I.R, I.tc, I.tv, I.wait, I.count, I.tpp, I.look, I.passed, I.pos, I.have; BOTH = I.BOTH; ok = bad = 0
def chk(n, c, e=""):
    global ok, bad
    if c: ok += 1; print("  ok  ", n, flush=True)
    else: bad += 1; print("  FAIL", n, e, flush=True)
def slots(p): return [i for i in range(36) if passed(f"execute if items entity {p} container.{i} {I.KEY}")]
def mine(p, k):
    """the thing k, which p already carries, into the hand: moved, not given"""
    for i in slots(p):
        if k in R(f"data get entity {p} Inventory[{{Slot:{i}b}}].components"):
            if i:      # swapped with what the hand holds
                R(f"item replace entity {p} container.30 from entity {p} hotbar.0"); R(f"item replace entity {p} hotbar.0 from entity {p} container.{i}"); R(f"item replace entity {p} container.{i} from entity {p} container.30"); R(f"item replace entity {p} container.30 with minecraft:air")
            return True
    return False
def lay(p, k):
    n = C.fill(); r = mine(p, k); C.face(p, k)
    for _ in range(4):
        tc.act(p, "!use")
        if wait(lambda: C.fill() != n, 1.2, 0.1): return r
    return False
def kit(p):
    if have(p, I.KEY) and passed(f"execute if items entity {p} hotbar.0 {I.KEY}"): R(f"item replace entity {p} container.20 from entity {p} hotbar.0")      # the thing he carries goes into the bag
    for s, i in (("head", "helmet"), ("chest", "chestplate"), ("legs", "leggings"), ("feet", "boots")): R(f'item replace entity {p} armor.{s} with minecraft:diamond_{i}[enchantments={{"minecraft:protection":3}}]')
    R(f'item replace entity {p} hotbar.0 with minecraft:trident[enchantments={{"minecraft:loyalty":3,"minecraft:impaling":3}}]')
def fight(p, stop, low):
    """stands away from the keeper, looks at him, throws; when hurt eats a golden apple (its effects by command)"""
    a = 0 if p == "Cam" else math.pi
    while not stop():
        try:
            h = tc.hp(p); low[p] = min(low.get(p, 20), h or 0)
            if (h or 0) <= 8: low[p + "+"] = low.get(p + "+", 0) + 1; R(f"effect give {p} minecraft:regeneration 5 1"); R(f"effect give {p} minecraft:absorption 120 0")
            b = pos(I.B1); q = (I.MID[0] + 6 * math.cos(a), 43, I.MID[2] + 6 * math.sin(a))
            if math.dist(q, b) < 3: a += 1.5; continue
            tpp(p, *q); look(p, b[0], b[1] + 0.9, b[2]); tc.act(p, "!use_on"); time.sleep(0.75); b = pos(I.B1); look(p, b[0], b[1] + 0.9, b[2]); time.sleep(0.15); tc.act(p, "!use_off"); a += 0.35; wait(lambda: have(p, "minecraft:trident") > 0 or stop(), 6, 0.2)
        except Exception: time.sleep(0.2)
    tc.act(p, "!use_off")

def main():
    print("[before] chapter I is over, the mist and the gate are shut"); C.stage(); C.fresh(); C.carrier(None); I.fresh(0); [R(f"effect clear {p}") for p in BOTH]; R("effect give @a minecraft:saturation infinite 0 true"); fl = I.sc("#faded")
    chk("chapter I, nothing lies, the mist is shut, the gods look to the Harbor", (C.ch(), C.fill(), I.sc("#fog"), fl) == (1, 0, 0, 0), (C.ch(), C.fill(), I.sc("#fog"), fl)); tpp("Cam", C.XC, 85, -606.5, 180); chk("the gate is shut", wait(C.shut, 12))
    B = [n for n in (13, 16, 17, 18, 19, 20, 21, 22) if "state" in R(f"data get storage last_ember:bonfires by.b{n}")]; [R(f"data modify storage last_ember:bonfires by.b{n}.state set value 1") for n in B]; print("        fires of Р2:", B)
    print("[the mist]"); I.gills(*BOTH); tpp("Cam", -1316.5, 61.6, -20.5); chk("without the Drop he is put back", wait(lambda: pos("Cam")[0] > -1290, 6)); R('execute as Cam run function last_ember:altar/give_key {id:"drop_source"}'); tpp("Cam", -1316.5, 61.6, -20.5); chk("with the Drop in the bag the mist is open for good", wait(lambda: I.sc("#fog") == 1, 6)); time.sleep(1); chk("he sails on", pos("Cam")[0] < -1300, pos("Cam"))
    print("[the keeper] a real fight: thrown tridents of two clients, diamond armour, water to breathe"); chk("asleep, whole", I.ready()); [kit(p) for p in BOTH]; [R(f"gamemode survival {p}") for p in BOTH]; low = {}; h = []; I.wake(*BOTH); chk("he wakes", I.sc("#st") == 1); half = [0]; t0 = time.time(); over = lambda: I.sc("#st") != 1 or time.time() - t0 > 300
    T = [threading.Thread(target=fight, args=(p, over, low)) for p in BOTH]; [t.start() for t in T]
    while any(t.is_alive() for t in T): v = tc.hp(I.B1); h += [v] if v else []; half[0] |= I.sc("#half"); time.sleep(1)
    print(f"        {time.time() - t0:.0f} s, his true health {[round(v) - 500 for v in h[::6]]}, lowest of the players {low}"); chk("beaten by the clients", I.sc("#st") == 2, (I.sc("#st"), h[-3:])); chk("the half was played", half[0] == 1); chk("both get trophies", wait(lambda: all(I.tro(p) == 2 for p in BOTH), 6), [I.tro(p) for p in BOTH]); chk("the ways are open", all(I.blk(I.M["doors"][k], "minecraft:water") for k in ("n", "n2", "g")))
    print("[the Shell]"); [R(f"item replace entity {p} hotbar.0 with minecraft:air") for p in BOTH]; n = have("Cam2", I.KEY); I.click("Cam2"); chk("taken off the throne by a click", wait(lambda: have("Cam2", I.KEY) == n + 1, 4) and I.sc("#key") == 1); chk("got: 1b", R("data get storage last_ember:keys k.shell_sea_gods.got").strip().endswith("1b"))
    R('execute as Cam run function last_ember:altar/give_key {id:"anchor_drowned"}'); R('execute as Cam2 run function last_ember:altar/give_key {id:"stone_black_water"}'); time.sleep(0.5)
    print("[the Chalice]"); C.at_mid("Cam"); C.at_mid("Cam2", 2); time.sleep(3); [R(f"effect clear {p}") for p in BOTH]; safe = [R(f"effect give {p} minecraft:resistance infinite 4 true") for p in BOTH]
    for i, (p, k) in enumerate((("Cam", "drop_source"), ("Cam2", "shell_sea_gods"), ("Cam", "anchor_drowned"), ("Cam2", "stone_black_water"))): chk(f"{k}: laid by {p}", lay(p, k) and C.fill() == i + 1, C.fill())
    chk("nothing of it left in the bags", not slots("Cam") and not slots("Cam2")); chk("the Shell on the Chalice: st 1", "st: 1" in R("data get storage last_ember:keys k.shell_sea_gods")); chk("the event runs and ends", C.run_event() and C.finish()); time.sleep(3); chk("chapter II is over, the chalice is full", C.ch() == 2 and wait(C.full, 4), C.ch())
    print("[the fading]"); chk("the isle has faded", I.sc("#faded") == 1); out = [n for n in B if not C.lit(n)]; chk("its fire is out, those at the Chalice and the gate burn", 18 in out and not {13, 22} & set(out), out); g = I.M["gods"]; eyes = lambda: [I.blk(v["probe"], v.get("pb", "minecraft:sea_lantern")) for v in g]
    tpp("Cam", -1407, 102, -72); I.pier("Cam2"); chk("both gods look away from the Harbor", wait(lambda: I.sc("#show") == 1, 12) and not any(eyes()), eyes()); chk("the mist stays open without the Drop", (tpp("Cam", -1330.5, 61.8, -20.5), time.sleep(2), pos("Cam")[0] < -1320)[-1], pos("Cam"))
    print("[the gate]"); tpp("Cam", C.XC, 85, -606.5, 180); tpp("Cam2", C.XC + 2, 85, -604.5, 180); chk("open", wait(C.opened, 12)); q = C.walk("Cam", C.XC, 85, -611.5, 180, 4.5); chk("Cam walks through", C.through(q), q)
    print("[restart]"); tv.restart(); C.stage(); chk("chapter II, the four things lie, the mist is open", (C.ch(), C.fill(), I.sc("#fog"), I.sc("#faded")) == (2, 4, 1, 1), (C.ch(), C.fill(), I.sc("#fog"), I.sc("#faded"))); C.at_mid(); chk("the chalice is full", wait(C.full, 10)); tpp("Cam", C.XC, 85, -606.5, 180); chk("the gate is open", wait(C.opened, 12))
    tpp("Cam", -1407, 102, -72); chk("the gods look away", wait(lambda: I.sc("#show") == 1, 12) and not any(eyes()), eyes()); I.gills("Cam"); tpp("Cam", -1436, 41, 60); time.sleep(6); I.in_hall("Cam", 5, 4); time.sleep(6); chk("no keeper, no second Shell, the ways are open", count(I.BOSS) == 0 and count("@e[type=minecraft:item_display,tag=le.isshell]") == 0 and all(I.blk(I.M["doors"][k], "minecraft:water") for k in ("n", "n2", "g")), (count(I.BOSS), count("@e[type=minecraft:item_display,tag=le.isshell]")))
    print("[back]"); C.at_mid(); C.back(); time.sleep(2); I.fresh(); chk("the chapter undone: the gods look to the Harbor, the fires burn", (tpp("Cam", -1407, 102, -72), wait(lambda: I.sc("#show") == 0, 12))[-1] and all(C.lit(n) for n in B)); R("effect clear @a"); [R(f"clear {p}") for p in BOTH]

if __name__ == "__main__":
    t0 = time.time(); main(); R("tick rate 20"); R("time set 6000"); print(f"{ok} ok, {bad} failed, {time.time() - t0:.0f} s"); sys.exit(1 if bad else 0)
