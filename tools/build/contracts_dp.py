"""T-037: the datapack part of the three contracts of R1 that the world holds (written by tools/build/r1_contracts.py; only the datapack
from server/build/r1/contracts.json: tools/build/contracts_dp_only.py): function/contract/r1/gen/*, dialog/contracts/ivar.json,
advancement contract/r1_click (hand written). The contracts themselves (board, clues, monsters, ritual, twins, quest items and their
loss) are T-020's tools/gen_contracts.py over the R1 lines of contracts/contracts.txt the step writes.

  sec           every second (contract/second): the decoration entities of the three lairs (a player within 48, the chunk loaded:
                summoned when missing, extra copies trimmed), Ivar and the miller's house (a player within 48 of the house)
  wolf_cured    on_cure of r1_wolf (as the cured wolf): Ivar (villager le.civar le.cured_r1_wolf) at the ritual circle, the house open
  ivar_sec      Ivar stays by the circle while someone is within 16, then he is in the house (generation +1: an Ivar of another
                generation is removed); missing for 2 s -> put again; the bar behind the door goes, the door is open (for good)
  clicked       a click on an interaction le.cr1i: le.civtalk -> dialog contracts/ivar; le.civcache -> the father's hiding place:
                give/loot contract/cure_r1_wolf, once to every participant of r1_wolf (tag le.cp_r1_wolf, got: le.civgot)
  reset         (tests) Ivar gone, the house barred again, the hiding place full again
Scores (le.ct): #ivar 0 none / 1 by the circle / 2 in the house, #ivg Ivar's generation (le.civ on his entities), #ivm seconds missing,
#house 1 = the bar is gone and the door open, #cachen (tests) how many took from the hiding place; le.civwin (player) 1 = Ivar's
window was shown (tests)."""
import json, math, os, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DP = os.path.join(ROOT, "datapack/data/last_ember")
GEN = os.path.join(DP, "function/contract/r1/gen")
DLG = os.path.join(DP, "dialog/contracts")
IVAR = ("Я помню только лес. И мамин голос — где-то очень далеко… Спасибо вам. Отец прятал муку и деньги под половицей у печи — берите, "
        "ему уже не нужно. И вот что ещё. В овраге между лабиринтом и Кругом стоит старая отцова мельница, водяная. Её давно бросили. "
        "Но прошлой весной я видел там свет.")
CACHE_LINE = "Под половицей — отцовский тайник."
ITEMS = {"bone": "minecraft:bone", "bread": "minecraft:bread", "skull_bone": "minecraft:skeleton_skull", "axe": "minecraft:iron_axe", "oar": "minecraft:wooden_shovel"}


def tx(t, color="white", italic=False): return {"text": t, "color": color, "italic": italic}


def J(o): return json.dumps(o, ensure_ascii=False)


def w(name, lines):
    p = os.path.join(GEN, name + ".mcfunction"); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write("\n".join(lines) + "\n")


def quat(axis, deg):
    s, c = math.sin(math.radians(deg) / 2), math.cos(math.radians(deg) / 2)
    return {"x": [s, 0, 0, c], "z": [0, 0, s, c], "y": [0, s, 0, c]}[axis]


def deco_cmd(tag, d):
    it = ITEMS[d["kind"]]
    if d["kind"] in ("bone", "bread", "oar"): rot = quat("x", 90); sc = 0.55 if d["kind"] != "oar" else 0.9
    elif d["kind"] == "axe": rot = quat("z", d.get("roll", -40)); sc = 0.8
    else: rot = [0, 0, 0, 1]; sc = 0.45
    return ("summon minecraft:item_display %.2f %.2f %.2f {Tags:[\"le.cdeco\",\"%s\"],Rotation:[%df,0f],item_display:\"fixed\",item:{id:\"%s\",count:1},"
            "transformation:{translation:[0f,0f,0f],left_rotation:[%.4ff,%.4ff,%.4ff,%.4ff],scale:[%sf,%sf,%sf],right_rotation:[0f,0f,0f,1f]}}"
            % (d["x"], d["y"], d["z"], tag, d.get("yaw", 0), it, rot[0], rot[1], rot[2], rot[3], sc, sc, sc))


def run(meta):
    shutil.rmtree(GEN, ignore_errors=True); os.makedirs(GEN, exist_ok=True); os.makedirs(DLG, exist_ok=True)
    wo = meta["wolf"]; le = meta["leshy"]; wb = meta["womb"]
    sec = ["# generated (tools/build/contracts_dp.py): every second from contract/second"]
    for site, m in (("w", wo), ("l", le), ("b", wb)):
        lst = m.get("deco", [])
        if not lst: continue
        p = m["lair"]
        sec.append("execute positioned %d %d %d if entity @a[distance=..48] if loaded %d %d %d run function last_ember:contract/r1/gen/deco_%s" % (p[0], p[1], p[2], int(lst[0]["x"]), int(lst[0]["y"]), int(lst[0]["z"]), site))
        f = ["# generated: the decoration entities of the lair %s (summoned when missing, extra copies trimmed)" % site]
        for k, d in enumerate(lst):
            tag = "le.cdeco_%s%d" % (site, k)
            f += ["execute store result score #dn le.ct if entity @e[type=minecraft:item_display,tag=%s]" % tag,
                  "execute if score #dn le.ct matches 0 run " + deco_cmd(tag, d),
                  "execute if score #dn le.ct matches 2.. run kill @e[type=minecraft:item_display,tag=%s,limit=1]" % tag]
        w("deco_" + site, f)
    h = wo["house"]; L = wo["L"]; door = wo["door"]; bar = wo["bar"]; c = wo["circle"]; ih = wo["ivar_home"]; ca = wo["cache"]
    hx, hz = (h[0] + h[2]) // 2, (h[1] + h[3]) // 2
    sec.append("execute if score #ivar le.ct matches 1.. run function last_ember:contract/r1/gen/ivar_sec")    # (also with nobody near: he goes home then)
    w("sec", sec)
    # --- the cure: Ivar by the circle, the house open
    w("wolf_cured", ["# generated: on_cure of r1_wolf (as the cured wolf): Ivar by the ritual circle, the house of the miller open for good",
                     "kill @e[type=minecraft:villager,tag=le.cured_r1_wolf,tag=!le.civar]",
                     "scoreboard players set #ivar le.ct 1", "scoreboard players add #ivg le.ct 1", "scoreboard players set #ivm le.ct 0",
                     "scoreboard players set #house le.ct 1",
                     "function last_ember:contract/r1/gen/ivar_put"])
    put = ["# generated: Ivar at his place (#ivar 1 the circle, 2 the house) with the current generation"]
    for st, (x, y, z, yaw) in ((1, (c[0] + 0.5, c[1], c[2] + 0.5, 90)), (2, (ih[0], ih[1], ih[2], 90))):
        put.append("execute if score #ivar le.ct matches %d run summon minecraft:villager %.2f %.2f %.2f {Tags:[\"le.npc\",\"le.noelite\",\"le.cured\",\"le.cured_r1_wolf\",\"le.civar\",\"le.civnew\"],"
                   "NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,CustomNameVisible:1b,Rotation:[%df,0f],CustomName:%s,"
                   "VillagerData:{level:1,profession:\"minecraft:none\",type:\"minecraft:plains\"}}" % (st, x, y, z, yaw, J(tx("Ивар, сын мельника"))))
        put.append("execute if score #ivar le.ct matches %d run summon minecraft:interaction %.2f %.2f %.2f {Tags:[\"le.cr1i\",\"le.civtalk\",\"le.civnew\"],width:0.9f,height:2.0f,response:1b}" % (st, x, y, z))
    put.append("execute if score #ivar le.ct matches 2 run summon minecraft:interaction %.2f %.2f %.2f {Tags:[\"le.cr1i\",\"le.civcache\",\"le.civnew\"],width:0.9f,height:0.3f,response:1b}" % (ca[0] + 0.5, ca[1], ca[2] + 0.5))
    put += ["scoreboard players operation @e[tag=le.civnew] le.civ = #ivg le.ct", "tag @e[tag=le.civnew] remove le.civnew", "scoreboard players set #ivm le.ct 0"]
    w("ivar_put", put)
    pos = {1: (c[0], c[1], c[2]), 2: (int(ih[0]), int(ih[1]), int(ih[2]))}
    w("ivar_sec", ["# generated: every second while Ivar is cured",
                   "execute if score #house le.ct matches 1 if loaded %d %d %d unless block %d %d %d minecraft:air run function last_ember:contract/r1/gen/house_open" % (bar[0], bar[1], bar[2], bar[0], bar[1], bar[2]),
                   "execute as @e[type=minecraft:villager,tag=le.civar] unless score @s le.civ = #ivg le.ct run function last_ember:contract/r1/gone",
                   "execute as @e[type=minecraft:interaction,tag=le.cr1i] unless score @s le.civ = #ivg le.ct run kill @s",
                   "execute if score #ivar le.ct matches 1 positioned %d %d %d unless entity @a[gamemode=!spectator,distance=..16] run return run function last_ember:contract/r1/gen/ivar_move" % pos[1],
                   "execute store result score #iv le.ct if entity @e[type=minecraft:villager,tag=le.civar]",
                   "execute if score #iv le.ct matches 2.. run kill @e[type=minecraft:villager,tag=le.civar,limit=1,sort=random]",
                   "execute if score #iv le.ct matches 1.. run return run scoreboard players set #ivm le.ct 0",
                   "execute if score #ivar le.ct matches 1 unless loaded %d %d %d run return 0" % pos[1],
                   "execute if score #ivar le.ct matches 2 unless loaded %d %d %d run return 0" % pos[2],
                   "scoreboard players add #ivm le.ct 1",
                   "execute if score #ivm le.ct matches 2.. run function last_ember:contract/r1/gen/ivar_again"])
    w("ivar_again", ["# generated: Ivar was missing for 2 s (his chunk loaded): a new one, the next generation",
                     "scoreboard players add #ivg le.ct 1", "function last_ember:contract/r1/gen/ivar_put"])
    w("ivar_move", ["# generated: nobody within 16 of the circle: Ivar goes home (the next generation: the one by the circle goes)",
                    "scoreboard players set #ivar le.ct 2", "scoreboard players add #ivg le.ct 1",
                    "execute as @e[type=minecraft:villager,tag=le.civar] run function last_ember:contract/r1/gone",
                    "kill @e[type=minecraft:interaction,tag=le.cr1i]",
                    "execute if loaded %d %d %d run function last_ember:contract/r1/gen/ivar_put" % pos[2]])
    lower = "minecraft:dark_oak_door[facing=west,half=lower,hinge=left,open=%s,powered=false]"; upper = lower.replace("half=lower", "half=upper")
    w("house_open", ["# generated: the bar behind the door of the miller's house goes, the door is open (for good)",
                     "fill %d %d %d %d %d %d minecraft:air" % (bar[0], bar[1], bar[2], bar[0], bar[1] + 1, bar[2]),
                     "setblock %d %d %d %s" % (door[0], L + 2, door[1], upper % "true"),
                     "setblock %d %d %d %s" % (door[0], L + 1, door[1], lower % "true"),
                     "playsound minecraft:block.wood.break block @a[distance=..24] %d %d %d 1 0.7" % (door[0], L + 1, door[1])])
    w("reset", ["# generated (tests / admin): Ivar gone, the house of the miller barred again, the hiding place full again",
                "execute as @e[type=minecraft:villager,tag=le.civar] run function last_ember:contract/r1/gone", "kill @e[type=minecraft:interaction,tag=le.cr1i]",
                "kill @e[type=minecraft:villager,tag=le.cured_r1_wolf]",
                "scoreboard players set #ivar le.ct 0", "scoreboard players set #house le.ct 0", "scoreboard players set #cachen le.ct 0",
                "tag @a remove le.civgot", "scoreboard players reset @a le.civwin",
                "setblock %d %d %d %s" % (door[0], L + 2, door[1], upper % "false"), "setblock %d %d %d %s" % (door[0], L + 1, door[1], lower % "false"),
                "fill %d %d %d %d %d %d minecraft:spruce_planks" % (bar[0], bar[1], bar[2], bar[0], bar[1] + 1, bar[2])])
    w("clicked", ["# generated: a click on an interaction of the R1 contracts (as the player; #ck from contract/r1/click: 1 Ivar, 2 the hiding place)",
                  "execute if score #ck le.ct matches 1 run function last_ember:contract/r1/gen/ivar_talk",
                  "execute if score #ck le.ct matches 2 run function last_ember:contract/r1/gen/cache"])
    w("ivar_talk", ["# generated: the window of Ivar", "scoreboard players set @s le.civwin 1", "dialog show @s last_ember:contracts/ivar"])
    w("cache", ["# generated: the father's hiding place: once to every participant of r1_wolf, after the curse is lifted",
                "execute unless score #r1_wolf_cu le.ct matches 1 run return 0",
                "execute if entity @s[tag=le.civgot] run return run title @s actionbar %s" % J(tx("Под половицей пусто.", "gray")),
                "execute unless entity @s[tag=le.cp_r1_wolf] run return run title @s actionbar %s" % J(tx("Половица скрипит. Это не твоё.", "gray")),
                "tag @s add le.civgot", "scoreboard players add #cachen le.ct 1",
                "execute at @s run function last_ember:give/loot {table:\"last_ember:contract/cure_r1_wolf\",need:3}",
                "title @s actionbar %s" % J(tx(CACHE_LINE, "gold")),
                "playsound minecraft:block.wood.break player @s ~ ~ ~ 0.8 1.3"])
    json.dump({"type": "minecraft:notice", "title": tx("Ивар", "gold"), "body": [{"type": "minecraft:plain_message", "contents": tx(IVAR), "width": 300}],
               "can_close_with_escape": True, "pause": False, "action": {"label": tx("Закрыть", "gray"), "width": 150}},
              open(os.path.join(DLG, "ivar.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return sorted(os.listdir(GEN))
