#!/usr/bin/env python3
"""T-043: the frames of the report (docs/reports/T-043/*.jpg, 1280 wide) from the dev client Cam (server + client running).
  python3 tools/build/black_water_shots.py [--out DIR] [filter ...]
The shining piles, the healed lake, the open grate are staged by the functions of the datapack and put back afterwards. The camera is a
spectator, so #r2_hold keeps the cycles of the place running (the stone, the bushes, the elites stand)."""
import json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import valley_shots as V
from PIL import Image
a = sys.argv[1:]; V.OUT = os.path.join(V.ROOT, "docs/reports/T-043")
if "--out" in a: i = a.index("--out"); V.OUT = a[i + 1]; del a[i:i + 2]
os.makedirs(V.OUT, exist_ok=True); R = V.R; M = json.load(open(os.path.join(V.ROOT, "server/build/r2/black_water.json"))); C = [M["candle"][0] + 0.5, M["candle"][1] + 0.3, M["candle"][2] + 0.5]
S = [   # name, eye, target, time, stage
    ("entrance", (-846.5, 86.6, -144), (-849.5, 87, -158), 5000, None), ("grotto_1", (-847.5, 74.7, -178.5), (-850, 75, -196), 5000, None), ("bonfire_14", (-841.0, 75.0, -183.8), (-846, 74.5, -192), 5000, None),
    ("threshold", (-838.8, 75.2, -198.5), (-838.5, 64, -209), 5000, None), ("rot_hall", (-840.5, 63.7, -212.5), (-852, 65, -226), 5000, None), ("nest", (-829.5, 63.7, -222.5), (-817, 63, -224.5), 5000, None),
    ("third_hall", (-847.5, 63.7, -229.5), (-860, 64, -242), 5000, None), ("sump", (-856.5, 55.2, -246.5), (-840, 54, -258), 5000, None), ("passage_mouth", (-863.0, 55.2, -248.4), (-868, 51.8, -249.3), 5000, None),
    ("lake_from_shore", (-918.5, 54.7, -194.2), C, 5000, None), ("lake_from_fire", (-929.5, 54.7, -190.5), C, 5000, None), ("piles_dark", (-909.5, 55.6, -193.5), (-916.5, 53.5, -213), 5000, None), ("piles_shine", (-909.5, 55.6, -193.5), (-916.5, 53.5, -213), 5000, "glow"),
    ("vaults", (-906.5, 54.7, -194.0), (-915, 63.5, -210), 5000, None), ("vaults_shine", (-906.5, 54.7, -194.0), (-915, 63.5, -210), 5000, "glow"), ("sword_false_bridge", (-894.5, 55.2, -193.5), (-900.3, 56, -211), 5000, None),
    ("island", (-915.5, 55, -221), (-922.5, 59.5, -228), 5000, None), ("stone", (-921.4, 61.2, -225.6), (-923.6, 60, -227.8), 5000, None), ("camp", (-936.5, 54.9, -190.4), (-942, 53.4, -193), 5000, None), ("bonfire_15", (-922.5, 55.4, -194.5), (-931, 53.8, -195), 5000, None),
    ("grate_from_valley", (-920.52, 54.62, -187.2), C, 5000, None), ("dry_stairs", (-931.5, 86.6, -184.0), (-920, 80, -184.5), 5000, None), ("dry_door", (-938.5, 86.5, -170), (-933.5, 86.5, -184), 5000, None), ("note_band", (-15.6, 99.4, -395.8), (-17.45, 98.0, -397.5), 5000, None), ("note_lair", (-158.6, 74.0, -180.5), (-159.45, 73.0, -181.5), 5000, None),        # section 0.3: the pebble of the notes
    ("lake_healed", (-918.5, 54.7, -194.2), C, 5000, "heal")]
def main():
    for c in ("gamerule locator_bar false", "gamerule advance_time false", "weather clear", "difficulty easy", "scoreboard players set #r2_hold le.reg 1", "gamemode spectator Cam2", "tp Cam2 0.5 110 12.5", "data modify storage last_ember:bonfires by.b14.state set value 1", "data modify storage last_ember:bonfires by.b15.state set value 1", "execute as @e[tag=le.bw_el] run function last_ember:black_water/rest", "function last_ember:black_water/gen/grate_close"): R(c)
    R("scoreboard players set #grate le.bw 0")
    for n, c, t, tm, st in S:
        if a and not any(q in n for q in a): continue
        R("time set %d" % tm); V.shoot(n, c, t)
        if st == "glow": R("scoreboard players operation #glow le.bw = #gt le.bw"); R("scoreboard players add #glow le.bw 600"); R("function last_ember:black_water/gen/glow_on"); time.sleep(4)
        if st == "heal": R("function last_ember:black_water/fade"); time.sleep(7)
        V.snap(n)
        if st == "glow": R("scoreboard players set #glow le.bw 0"); time.sleep(1.5)
        if st == "heal": R("function last_ember:black_water/unfade"); time.sleep(3)
    for c in ("scoreboard players set #r2_hold le.reg 0", "gamerule locator_bar true", "time set noon"): R(c)
if __name__ == "__main__": main()
