#!/usr/bin/env python3
"""T-050: the datapack part of the three contracts of R2 (the world is not changed). Numbers: hunt_plan.py. Written by this script (do not
edit the output by hand):
  the r2_ lines of contracts/contracts.txt (then tools/gen_contracts.py writes the engine of the contracts);
  function/contract/k/{harbor_ghoul,cave_centipede,lake_maiden}/*   the monsters;
  function/contract/r2/*   setup (load), sec (every second: props of the trails, the brood, Liv, the third vial), click;
  dialog/contracts/liv*.json, advancement/contract/{r2_click,r2_struck,ghoul_hit}.json, advancement/lab/box_hit.json, tags/item/hand_light.json, predicate/contract/lit8.json.
  python3 tools/build/hunt_dp.py

Scores. le.hun, fake players: the state of the one monster of each contract (x100 = hundredths of a block, times in ticks).
  ghoul    #g_x #g_y #g_z where it is while the datapack moves it, #g_dx #g_dz #g_dy where it swims, #g_s? #g_e? start and end of an arc, #g_t
           its length, #g_hh its height, #g_leap until the next leap, #g_loss health lost since the last dive (x10), #g_lit 1 = lit (a lamp or
           the lighthouse), #g_far ticks nobody was in reach on the boards, #g_farh hurt meanwhile, #g_hide 1 = nobody can be reached, #g_dawn
  scolopendra  #c_first until the first surfacing may come, #c_cool after burrowing, #c_sil ticks of silence, #c_n players heard now, #c_has 1 =
           there is a point to go to, #c_amb what is left of the ambush after a surfacing, #c_deaf 1 = hurt now by one it had not heard then,
           #c_up what is left above the ground, #c_slam until the next slam, #c_rum until the next rumble at rest
  maiden   #m_lit 1 = in light, #m_vis ticks she stays seen, #m_vial gametime the vial works to, #m_ret ticks of the retreat, #m_dawn
le.hus / le.hut on the monster: its state and the ticks in it. ghoul: 1 in the water, 2 before a leap, 3 leap, 4 on the boards (vanilla AI), 5 leap
into the water, 6 under water to another point. scolopendra: 0 under the ground till the fight (le.ls 0), 1 circling, 2 hunting, 3 the rumble before
she comes up, 4 surfacing, 5 reared up (the ambush), 6 above, 7 slam, 8 burrowing. maiden: 1 toward somebody, 2 back to the water.
Players: le.huh ticks the scolopendra still hears him, le.hua..d the statistics of walking, sprinting, jumps, falling. le.liv the generation of Liv's
entities, le.livwin her last window (tests). le.ct: #liv 0 / 1 on the shore / 2 in the valley, #livg, #livm; #lit_r2_maiden for the ritual."""
import json, math, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hunt_plan import *
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DP = os.path.join(ROOT, "datapack/data/last_ember"); FN = os.path.join(DP, "function/contract")
PL = "gamemode=!spectator,gamemode=!creative"
MAIDEN_HP = 300          # her true health (T-055): the contract line `health=`, the floor of the ritual a tenth of it
out = {}
def n(v): return ("%.2f" % v).rstrip("0").rstrip(".") if isinstance(v, float) else str(v)
def P(p): return " ".join(n(v) for v in p)
def J(o): return json.dumps(o, ensure_ascii=False)
def tx(t, color="white", **k): return dict({"text": t, "color": color, "italic": False}, **k)
def fn(name, text, note):
    """%G% / %C% / %M% the folder of a kind, %PL% a living player, %T% the r2 folder; `#x` of our objective: le.hun is written as `#x@`"""
    t = text.strip("\n").replace("%%", "%").replace("%G%", "last_ember:contract/k/harbor_ghoul").replace("%C%", "last_ember:contract/k/cave_centipede").replace("%M%", "last_ember:contract/k/lake_maiden").replace("%T%", "last_ember:contract/r2").replace("%PL%", PL)
    if name.endswith("/summon"): t += "\nscoreboard players set #lab le.l 1"       # T-053: lab/tick lives only while there is a body
    t = re.sub(r"(#[A-Za-z0-9_]+)@(?=\s|$)", r"\1 le.hun", t)
    out[name] = "# generated (tools/build/hunt_dp.py): %s\n%s\n" % (note, t)
def box(x1, y1, z1, x2, y2, z2): return "x=%d,y=%d,z=%d,dx=%d,dy=%d,dz=%d" % (x1, y1, z1, x2 - x1, y2 - y1, z2 - z1)
def snd(ev, vol=1.8, pitch=1, at="~ ~ ~"): return "playsound last_ember:creature.%s hostile @a[distance=..64] %s %s %s" % (ev, at, vol, pitch)
SKIN = lambda a, feet=True: ('equipment:{head:{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"last_ember:lab/%s"}},' + ",".join('%s:{id:"minecraft:stick",count:1,components:{"minecraft:equippable":{slot:"%s",asset_id:"last_ember:%%s"}}}' % (s, s) for s in (("chest", "legs", "feet") if feet else ("chest", "legs"))) + '},drop_chances:{head:0.0f,chest:0.0f,legs:0.0f,feet:0.0f,mainhand:0.0f,offhand:0.0f}') % ((a[0],) + (a[1],) * (3 if feet else 2))
SPAWN = '''$data modify storage last_ember:contracts sp set value {id:"$(id)",n:$(n),hp:$(hp),max:$(max),hpm:$(hpm),dmg:$(dmg),arm:$(arm)}
function %s/summon with storage last_ember:contracts sp
execute as @e[tag=le.cnewm] run function last_ember:contract/k/new with storage last_ember:contracts sp
'''
TAGS = '"le.lab","le.lab_body","le.noelite","le.keep","le.eq_done","le.rolled","le.lnew","le.hunt","le.contract","le.cmain","le.ct_$(id)","le.cnewm"'
DROWNED = '$summon minecraft:drowned ~ ~ ~ {Tags:[%s,%%s],Silent:1b,NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,CanPickUpLoot:0b,IsBaby:0b,CanBreakDoors:0b,Health:$(max)f,CustomName:{text:"%%s",color:"dark_red"},attributes:[{id:"minecraft:max_health",base:$(max)},{id:"minecraft:scale",base:%%s},{id:"minecraft:attack_damage",base:$(dmg)},{id:"minecraft:armor",base:$(arm)},{id:"minecraft:movement_speed",base:%%s},{id:"minecraft:follow_range",base:32},{id:"minecraft:knockback_resistance",base:%%s},{id:"minecraft:spawn_reinforcements",base:0}],%%s}' % TAGS
STRIKE = "tag @s add le.lme\n%s\ntag @s remove le.lme"

# ================================================================== shared
fn("m/more", '''
$scoreboard players set #p@ $(p)
scoreboard players operation #x@ = #d le.ct
scoreboard players operation #x@ *= #p@
scoreboard players operation #x@ /= #100@
scoreboard players operation #h le.ct -= #x@
execute if score #h le.ct matches ..9 run scoreboard players set #h le.ct 10
execute store result entity @s Health float 0.1 run scoreboard players get #h le.ct
scoreboard players operation @s le.chp = #h le.ct
''', "as a monster hurt this tick (#d = the loss x10): p % more of it")
fn("m/near", '''
scoreboard players set #tries@ 40
$data modify storage last_ember:contracts br set value {id:"$(id)",kind:"$(kind)"}
return run execute at @s run function last_ember:contract/m/near_try
''', "guard_at=near: as/at a player (macro id, kind): one of the brood in a free cell 7..12 from him, out of his sight (#wet le.ct 1 = in water too)")
fn("m/near_try", '''
execute if score #tries@ matches ..0 run return 0
scoreboard players remove #tries@ 1
execute store result storage last_ember:contracts br.a int 1 run random value 75..285
execute store result storage last_ember:contracts br.d double 0.1 run random value 72..118
execute if function last_ember:contract/m/near_dir run return 1
return run function last_ember:contract/m/near_try
''', "one more try: a random direction more than 75 degrees off his look")
out["m/near_try"] = out["m/near_try"].replace("execute if function last_ember:contract/m/near_dir run return 1", "scoreboard players set #near@ 0\nfunction last_ember:contract/m/near_dir with storage last_ember:contracts br\nexecute if score #near@ matches 1 run return 1").replace("#near@", "#near le.hun")
fn("m/near_dir", "$execute rotated ~$(a) 0 positioned ^ ^ ^$(d) align xyz positioned ~0.5 ~ ~0.5 run function last_ember:contract/m/near_col", "a column: from two over his feet to three under them")
fn("m/near_col", "\n".join('execute if score #near@ matches 0 positioned ~ ~%s ~ if function last_ember:contract/m/near_ok run function last_ember:contract/m/near_put with storage last_ember:contracts br' % (d if d else "") for d in (0, 1, -1, 2, -2, -3)), "the heights of a column")
fn("m/near_ok", '''
execute if score #wet le.ct matches 1 if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:near_water run return 1
execute unless block ~ ~ ~ #last_ember:blink_pass run return 0
execute unless block ~ ~1 ~ #last_ember:blink_pass run return 0
execute if block ~ ~-1 ~ #last_ember:blink_pass run return 0
execute if block ~ ~-1 ~ #last_ember:near_wet run return 0
return 1
''', "1 = something can stand here (or swim, #wet)")
fn("m/near_put", '''
scoreboard players set #near@ 1
$function last_ember:contract/k/$(kind)/brood {id:"$(id)"}
''', "it is here")

# ================================================================== 1. the ghoul of the Harbor
g = GHOUL; ax1, az1, ax2, az2 = g["area"]; LU, DE, LA = int(g["ylurk"] * 100), int(g["ydeep"] * 100), int(g["ylane"] * 100)
midx, midz = g["lair"][0] + 0.5, g["lair"][2] + 0.5
fn("k/harbor_ghoul/spawn", SPAWN % "%G%" + '''
execute as @e[type=minecraft:drowned,tag=le.hghoul] run function %G%/fresh''', "the ghoul in its lair (macro, gen/spawn_<id>)")
fn("k/harbor_ghoul/summon", DROWNED % ('"le.hghoul","le.hhead","le.hbs"', "Трупоед", 1.25, 0.27, 0.8, SKIN(("ghoul_head", "hunt_ghoul"))), "the body: a real drowned (a zombie would turn into one under water)")
fn("k/harbor_ghoul/fresh", '''
scoreboard players set @s le.hus 0
scoreboard players set @s le.hut 0
scoreboard players set #g_loss@ 0
scoreboard players set #g_lit@ 0
scoreboard players set #g_miss@ 0
scoreboard players set #g_hid@ 0
scoreboard players set #g_far@ 0
scoreboard players set #g_farh@ 0
scoreboard players set #g_dawn@ 0
scoreboard players set #g_leap@ 60
execute in minecraft:overworld run tp @s %s
''' % P([midx, g["ydeep"], midz]), "a new one: deep in the middle of its water")
fn("k/harbor_ghoul/warn", '''
execute if score #warn le.ct matches 15 run %s
execute if score #warn le.ct matches 11 run %s
execute if score #warn le.ct matches 7 run %s
execute if score #warn le.ct matches 3 run %s
execute if score #warn le.ct matches 1..14 run playsound minecraft:entity.generic.splash hostile @a[distance=..48] ~ ~2 ~ 1.4 0.6
execute if score #warn le.ct matches 1.. run particle minecraft:bubble_pop ~ 63.05 ~ 2.5 0.05 2.5 0.02 24 force @a[distance=..64]
execute if score #warn le.ct matches 1..7 run particle minecraft:splash ~ 63.1 ~ 1.5 0.1 1.5 0.1 30 force @a[distance=..64]
''' % (snd("alghoul.calm_growl", 3.2, 0.7), snd("alghoul.breath", 3.2, 0.7), snd("alghoul.agressive_snarl", 3.2, 0.7), snd("alghoul.appear", 3.4, 0.8)), "the warning, every second at its lair (#warn le.ct = the seconds left): splashes and growls under the boards")
fn("r2/tick", '''
execute if score @s le.ls matches 3 run return run function last_ember:lab/dying
scoreboard players operation #t10 le.ct = #gt le.l
scoreboard players operation #t10 le.ct %= #10 le.ct
execute if entity @s[tag=le.hghoul] run return run function last_ember:contract/gen/mt_r2_ghoul
execute if entity @s[tag=le.hmaid] run return run function last_ember:contract/gen/mt_r2_maiden
function last_ember:contract/gen/mt_r2_centipede
''', "as the monster of a contract of R2, every second tick (#t2 le.ct = 0; lab/tick, contract/m/tick): all steps and clocks count two (the NBT and the commands of a monster are the load of the server; the clients draw the way between)")
fn("r2/odd", '''
execute if score @s le.ls matches 3 run return run function last_ember:lab/dying
execute if entity @s[tag=le.hghoul] run return run function %G%/odd
execute if score @s le.ls matches 2 run function %C%/odd
''', "the ticks between (#t2 1), only for the scolopendra and a drowned with the tag le.hodd: the leaps, the death, the scolopendra above the ground")
fn("k/harbor_ghoul/odd", '''
execute unless score @s le.hus matches 3 unless score @s le.hus matches 5 run return 0
scoreboard players add @s le.hut 1
scoreboard players operation #g_now@ = @s le.hus
function %G%/fly
''', "the ticks between: in the air")
fn("r2/struck", "advancement revoke @s only last_ember:contract/r2_struck\nscoreboard players set #hunt_hit@ 3", "as a player who hurt a drowned or a silverfish: the monsters look at their health")
fn("r2/rest", '''
scoreboard players remove @s le.lcd 2
execute if score #hunt_hit@ matches 1.. run scoreboard players remove #hunt_hit@ 1
execute if score @s le.lfl matches 1.. run function last_ember:contract/r2/flash
''', "the clocks of a sample of the laboratory (lab/body), for the monsters of R2")
fn("r2/flash", '''
execute if score @s le.lfl matches 2.. run scoreboard players remove @s le.lfl 1
function last_ember:lab/flash_tick
''', "the red flash of a blow, two ticks of it")
fn("r2/rest10", '''
execute if score @s le.lpc matches 1.. run scoreboard players remove @s le.lpc 10
scoreboard players remove @s le.lid 10
execute if score @s le.lid matches ..0 run function last_ember:lab/idle
''', "the slow clocks, every ten ticks")
fn("r2/gap", '''
execute unless score @s le.hug matches 0.. run scoreboard players operation @s le.hug = #gt le.l
scoreboard players operation #gap@ = #gt le.l
scoreboard players operation #gap@ -= @s le.hug
scoreboard players operation @s le.hug = #gt le.l
execute if score #gap@ matches 100.. run return 1
return 0
''', "as a monster of R2: 1 = it did not live for 5 s (all of them were gone at once, dead or by a door, and its chunk with them): it goes home whole, as when they walk away")
fn("k/harbor_ghoul/still", "function %G%/appear", "le.ls 1")
fn("k/harbor_ghoul/pre", '''
scoreboard players add @s le.hut 2
execute if score #g_leap@ matches 1.. run scoreboard players remove #g_leap@ 2
execute if score @s le.hus matches 1 run return run function %G%/lurk
execute if score @s le.hus matches 4 run return run function %G%/board
execute if score @s le.hus matches 6 run return run function %G%/under
execute if score @s le.hus matches 2 run return run function %G%/telegraph
# 3 and 5: in the air, tick by tick (contract/r2/odd has the others)
scoreboard players remove @s le.hut 1
scoreboard players operation #g_now@ = @s le.hus
function %G%/fly
''', "every second tick (contract/r2/tick), as it at itself: its own movement")
fn("k/harbor_ghoul/hurt", '''
scoreboard players operation #g_loss@ += #d le.ct
scoreboard players set #g_farh@ 1
execute if score #g_lit@ matches 1 run function last_ember:contract/m/more {p:25}
''', "it was hurt: 30 health since the last dive make it dive; in light it is hurt more")
fn("k/harbor_ghoul/appear", '''
scoreboard players add @s le.hut 2
execute if score @s le.hut matches 2 run function %%G%%/deep
execute positioned ~ 63 ~ run particle minecraft:bubble_pop ~ ~0.05 ~ 0.7 0.05 0.7 0.02 4 force @a[distance=..48]
execute if score @s le.hut matches 10 positioned ~ 63 ~ run %s
execute if score @s le.hut matches 22..40 run scoreboard players add #g_y@ %d
execute if score @s le.hut matches 22..40 run function %%G%%/put
execute if score @s le.hut matches 40 positioned ~ 63 ~ run function %%G%%/splash
execute if score @s le.hut matches 42.. run %s
execute if score @s le.hut matches 42.. run function %%G%%/awake
return 1
''' % (snd("alghoul.breath", 2, 0.8), (LU - DE) // 10, snd("alghoul.appear", 2.2, 0.8)), "le.ls 1: it comes up from the deep")
fn("k/harbor_ghoul/awake", '''
scoreboard players set @s le.ls 2
scoreboard players set @s le.lt 0
data merge entity @s {Invulnerable:0b}
execute store result score @s le.lhp run data get entity @s Health
function %G%/to_water
''', "it lives")
fn("k/harbor_ghoul/deep", '''
scoreboard players set #g_x@ %d
scoreboard players set #g_z@ %d
scoreboard players set #g_y@ %d
function %%G%%/put
''' % (round(midx * 100), round(midz * 100), DE), "down in the middle")
fn("k/harbor_ghoul/pos", "\n".join("execute store result score #g_%s@ run data get entity @s Pos[%d] 100" % (a, i) for i, a in enumerate("xyz")), "#g_x #g_y #g_z from where it is")
fn("k/harbor_ghoul/put", "\n".join("execute store result storage last_ember:hunt g.%s double 0.01 run scoreboard players get #g_%s@" % (a, a) for a in "xyz") + "\nfunction %G%/put_m with storage last_ember:hunt g", "to #g_x #g_y #g_z")
fn("k/harbor_ghoul/put_m", "$tp @s $(x) $(y) $(z)", "macro x y z")
fn("k/harbor_ghoul/splash", '''
particle minecraft:splash ~ ~0.1 ~ 0.8 0.2 0.8 0.2 60 force @a[distance=..48]
particle minecraft:bubble_pop ~ ~0.1 ~ 0.9 0.1 0.9 0.05 20 force @a[distance=..48]
playsound minecraft:entity.generic.splash hostile @a[distance=..40] ~ ~ ~ 1.6 0.6
''', "at the surface")
fn("k/harbor_ghoul/to_water", '''
data merge entity @s {NoAI:1b,Motion:[0.0d,0.0d,0.0d]}
scoreboard players set @s le.hus 1
scoreboard players set @s le.hut 0
scoreboard players set #g_hide@ 0
function %G%/pos
scoreboard players operation #g_dx@ = #g_x@
scoreboard players operation #g_dz@ = #g_z@
scoreboard players set #g_dy@ ''' + str(LU) + '''
execute if score #g_leap@ matches ..20 run scoreboard players set #g_leap@ 20
''', "it is in the water: the head over it, looking for somebody to leap at")
fn("k/harbor_ghoul/lurk", '''
execute if score #t10 le.ct matches 0 run function %%G%%/choose
execute if score #t10 le.ct matches 4 positioned ~ 63 ~ run particle minecraft:bubble_pop ~ ~0.05 ~ 0.6 0.05 0.6 0.02 3 force @a[distance=..40]
function %%G%%/swim
execute if entity @a[tag=le.htg] facing entity @p[tag=le.htg] feet run rotate @s ~ 0
execute if score @s le.lcd matches ..0 if entity @a[%%PL%%,distance=..2.7] run function %%G%%/bite
execute if score #g_loss@ matches 300.. if score #g_lit@ matches 0 run return run function %%G%%/travel
execute if score #g_leap@ matches ..0 if score #g_hide@ matches 0 if score #g_near@ matches 1 run function %%G%%/leap_ready
''', "le.hus 1: every tick in the water")
fn("k/harbor_ghoul/bite", STRIKE % "execute as @a[%PL%,distance=..2.7,sort=nearest,limit=1] at @s run function last_ember:contract/m/strike" + '''
scoreboard players set @s le.lcd 30
%s''' % snd("alghoul.attack"), "somebody is in the water beside it")
def stations(pts): return "\n".join("execute positioned %s ~ %s if entity @s[distance=%s] run return run function %%G%%/st_%d" % (n(x + 0.5), n(z + 0.5), b, k) for b in ("4..6.5", "6.5..8.3", "2.6..4") for k, (x, z) in pts)
ST = list(enumerate(g["stations"])); rows = sorted({z for x, z in g["stations"]}); mid = sum(rows) / 2 + 0.5
for r_, nm in zip(rows, "ns"): fn("k/harbor_ghoul/stations_" + nm, stations([(k, s) for k, s in ST if s[1] == r_]) + "\nreturn 0", "as/at its prey: the point of the %s row 4..8 from him" % ("northern" if nm == "n" else "southern"))
for k, (x, z) in ST: fn("k/harbor_ghoul/st_%d" % k, "scoreboard players set #g_dx@ %d\nscoreboard players set #g_dz@ %d\nscoreboard players set #g_st@ 1\nreturn 1" % (x * 100 + 50, z * 100 + 50), "station %d" % k)
WATERBOX = [(ax1, az1, ax2, az2 + 2)] + [tuple(l) for l in g["lanes"]]
fn("k/harbor_ghoul/choose", '''
tag @a remove le.htg
tag @p[%%PL%%,distance=..40] add le.htg
scoreboard players set #g_st@ 0
function %%G%%/pos
execute if score #g_hid@ matches 1.. run scoreboard players remove #g_hid@ 10
execute if score #g_hid@ matches 1.. run return run function %%G%%/hide
execute if score #g_z@ matches ..%d as @a[tag=le.htg] at @s run function %%G%%/stations_n
execute if score #g_st@ matches 0 as @a[tag=le.htg] at @s run function %%G%%/stations_s
execute if score #g_st@ matches 0 as @a[tag=le.htg] at @s run function %%G%%/stations_n
execute as @a[tag=le.htg] at @s if block ~ ~ ~ minecraft:water if function %%G%%/in_bay run function %%G%%/chase
execute if score #g_st@ matches 0 run return run function %%G%%/hide
scoreboard players set #g_hide@ 0
execute unless score #g_st@ matches 2 run scoreboard players set #g_dy@ %d
# the other row while it is beside the house on piles: not through the house - down and up there
execute if score #g_x@ matches %d.. run function %%G%%/row
''' % (round(mid * 100), LU, (ax2 + 1) * 100 + 20), "every 10 ticks: the nearest player and the water point he can be leapt at from; none: down it goes")
fn("k/harbor_ghoul/row", '''
scoreboard players operation #x@ = #g_dz@
scoreboard players operation #x@ -= #g_z@
execute if score #x@ matches -400..400 run return 0
execute if score #g_lit@ matches 0 run return run function %G%/travel_to
function %G%/travel_to
''', "beside the house on piles: is the point in the other row")
out["k/harbor_ghoul/row"] = out["k/harbor_ghoul/row"].replace("execute if score #g_lit le.hun matches 0 run return run function last_ember:contract/k/harbor_ghoul/travel_to\n", "")
fn("k/harbor_ghoul/in_bay", "\n".join("execute if entity @s[%s] run return 1" % box(x1, 57, z1, x2, 63, z2) for x1, z1, x2, z2 in WATERBOX) + "\nreturn 0", "as a player: 1 = in its water")
fn("k/harbor_ghoul/chase", '''
scoreboard players set #g_st@ 2
execute store result score #g_dx@ run data get entity @s Pos[0] 100
execute store result score #g_dz@ run data get entity @s Pos[2] 100
execute store result score #g_dy@ run data get entity @s Pos[1] 100
scoreboard players remove #g_dy@ 60
execute if score #g_dy@ matches %d.. run scoreboard players set #g_dy@ %d
execute if score #g_dy@ matches ..%d run scoreboard players set #g_dy@ %d
''' % (LU, LU, DE, DE), "as its prey who swims in its water: after him")
fn("k/harbor_ghoul/hide", '''
scoreboard players set #g_hide@ 1
scoreboard players set #g_near@ 0
execute if score #g_x@ matches %d.. run scoreboard players operation #g_dz@ = #g_z@
execute if score #g_x@ matches ..%d run scoreboard players set #g_dz@ %d
scoreboard players set #g_dx@ %d
scoreboard players set #g_dy@ %d
execute if score #g_x@ matches %d.. run scoreboard players set #g_dy@ %d
''' % ((ax2 + 1) * 100, (ax2 + 1) * 100 - 1, round(midz * 100), round(midx * 100), DE, (ax2 + 1) * 100, LA), "nobody it could reach: to the deep in the middle, where no arrow comes")
fn("k/harbor_ghoul/swim", '''
scoreboard players operation #x@ = #g_dx@
scoreboard players operation #x@ -= #g_x@
scoreboard players operation #z@ = #g_dz@
scoreboard players operation #z@ -= #g_z@
scoreboard players operation #y@ = #g_dy@
scoreboard players operation #y@ -= #g_y@
scoreboard players set #g_near@ 0
execute if score #x@ matches -60..60 if score #z@ matches -60..60 if score #y@ matches -40..40 run scoreboard players set #g_near@ 1
execute if score #x@ matches 0 if score #z@ matches 0 if score #y@ matches 0 run return 0
# along z first (free water west of the house), then along x
execute unless score #z@ matches -40..40 run scoreboard players set #x@ 0
execute if score #x@ matches 56.. run scoreboard players set #x@ 56
execute if score #x@ matches ..-56 run scoreboard players set #x@ -56
execute if score #z@ matches 56.. run scoreboard players set #z@ 56
execute if score #z@ matches ..-56 run scoreboard players set #z@ -56
execute if score #y@ matches 28.. run scoreboard players set #y@ 28
execute if score #y@ matches ..-28 run scoreboard players set #y@ -28
scoreboard players operation #g_x@ += #x@
scoreboard players operation #g_y@ += #y@
scoreboard players operation #g_z@ += #z@
function %G%/put
''', "one step toward #g_dx #g_dy #g_dz (0.28 a tick); #g_near 1 = there")
# ---- the leap
fn("k/harbor_ghoul/miss", '''
scoreboard players set #g_leap@ 20
scoreboard players add #g_miss@ 1
execute if score #g_miss@ matches 3.. run scoreboard players set #g_hid@ 200
execute if score #g_miss@ matches 3.. run scoreboard players set #g_miss@ 0
''', "there is no board to land on near him (a roof, a pile): after the third look it does not wait there as a target, 10 s in the deep")
fn("k/harbor_ghoul/leap_ready", '''
scoreboard players set #g_land@ 0
execute as @a[tag=le.htg] at @s run function %G%/land
execute if score #g_land@ matches 0 run return run function %G%/miss
scoreboard players set @s le.hus 2
scoreboard players set @s le.hut 0
''' + "execute positioned ~ 63 ~ run " + snd("alghoul.agressive_snarl", 2.4, 0.8) + "\nexecute positioned ~ 63 ~ run function %G%/splash", "it can: a second of warning first")
fn("k/harbor_ghoul/telegraph", '''
execute positioned ~ 63 ~ run particle minecraft:bubble_column_up ~ ~-0.3 ~ 0.7 0.3 0.7 0.1 10 force @a[distance=..48]
execute positioned ~ 63 ~ run particle minecraft:splash ~ ~0.1 ~ 0.9 0.1 0.9 0.1 14 force @a[distance=..48]
execute if entity @a[tag=le.htg] facing entity @p[tag=le.htg] feet run rotate @s ~ 0
execute if score @s le.hut matches 20.. run function %G%/leap
''', "le.hus 2: the water boils where it will leap from")
fn("k/harbor_ghoul/leap", '''
scoreboard players set #g_land@ 0
function %G%/pos
execute as @a[tag=le.htg] at @s run function %G%/land
execute if score #g_land@ matches 0 run return run function %G%/no_leap
scoreboard players set #g_leap@ 120
scoreboard players set #g_miss@ 0
scoreboard players set #g_t@ 14
scoreboard players set #g_hh@ 240
scoreboard players set @s le.hus 3
tag @s add le.hodd
function %G%/arc
''' + snd("alghoul.attack", 2.4, 0.8) + "\n" + snd("alghoul.attack_swoosh", 1.6, 0.8) + "\nexecute positioned ~ 63 ~ run function %G%/splash", "off it goes")
fn("k/harbor_ghoul/no_leap", '''
scoreboard players set #g_leap@ 40
execute if score @s le.hus matches 2 run function %G%/to_water
''', "he got away from where it could land")
fn("k/harbor_ghoul/arc", '''
data merge entity @s {NoAI:1b,Motion:[0.0d,0.0d,0.0d]}
scoreboard players set @s le.hut 0
scoreboard players set #g_hit@ 0
scoreboard players operation #g_sx@ = #g_x@
scoreboard players operation #g_sy@ = #g_y@
scoreboard players operation #g_sz@ = #g_z@
''', "the start of an arc from where it is to #g_e?, #g_t ticks, #g_hh high")
fn("k/harbor_ghoul/fly", "\n".join('''scoreboard players operation #g_%s@ = #g_e%s@
scoreboard players operation #g_%s@ -= #g_s%s@
scoreboard players operation #g_%s@ *= @s le.hut
scoreboard players operation #g_%s@ /= #g_t@
scoreboard players operation #g_%s@ += #g_s%s@''' % ((a,) * 8) for a in "xyz") + '''
scoreboard players operation #y@ = #g_t@
scoreboard players operation #y@ -= @s le.hut
scoreboard players operation #y@ *= @s le.hut
scoreboard players operation #y@ *= #4@
scoreboard players operation #y@ *= #g_hh@
scoreboard players operation #y@ /= #g_t@
scoreboard players operation #y@ /= #g_t@
scoreboard players operation #g_y@ += #y@
function %G%/put
particle minecraft:falling_water ~ ~1 ~ 0.4 0.8 0.4 0 4
execute if score #g_now@ matches 3 if score #g_hit@ matches 0 at @s positioned ~ ~1 ~ if entity @a[%PL%,distance=..1.9] at @s run function %G%/leap_hit
execute if score @s le.hut >= #g_t@ at @s run function %G%/landed
''', "le.hus 3 and 5: along the arc")
fn("k/harbor_ghoul/leap_hit", '''
scoreboard players set #g_hit@ 1
''' + STRIKE % "execute positioned ~ ~1 ~ as @a[%PL%,distance=..1.9] at @s run function last_ember:contract/m/strike", "it hits whom it flies into, once a leap")
fn("k/harbor_ghoul/landed", '''
tag @s remove le.hodd
execute if score #g_now@ matches 5 positioned ~ 63 ~ run function %G%/splash
execute if score #g_now@ matches 5 run return run function %G%/travel
scoreboard players set @s le.hus 4
scoreboard players set @s le.hut 0
scoreboard players set #g_far@ 0
scoreboard players set #g_farh@ 0
data merge entity @s {NoAI:0b,Motion:[0.0d,0.0d,0.0d]}
particle minecraft:splash ~ ~0.2 ~ 0.7 0.1 0.7 0.1 30
''' + snd("alghoul.bodyfall", 1.4, 0.8), "the end of the arc: on the boards, or under water")
fn("k/harbor_ghoul/land", '''
execute if function %%G%%/land_ok run return run function %%G%%/land_set
execute positioned ~1 ~ ~ if function %%G%%/land_ok run return run function %%G%%/land_set
execute positioned ~-1 ~ ~ if function %%G%%/land_ok run return run function %%G%%/land_set
execute positioned ~ ~ ~1 if function %%G%%/land_ok run return run function %%G%%/land_set
execute positioned ~ ~ ~-1 if function %%G%%/land_ok run return run function %%G%%/land_set
return 0
''' % (), "as/at its prey: where it can land, at him or beside him (#g_land, #g_e?)")
fn("k/harbor_ghoul/land_ok", '''
execute if entity @e[type=minecraft:drowned,tag=le.hghoul,distance=10.5..] unless entity @e[type=minecraft:drowned,tag=le.hghoul,distance=..10.5] run return 0
execute positioned %s unless entity @s[distance=..29] run return 0
execute if block ~ ~-0.6 ~ #last_ember:blink_pass run return 0
execute if block ~ ~-0.6 ~ #last_ember:near_wet run return 0
execute unless block ~ ~0.1 ~ #last_ember:blink_pass run return 0
execute unless block ~ ~1.1 ~ #last_ember:blink_pass run return 0
execute unless block ~ ~2.1 ~ #last_ember:blink_pass run return 0
return 1
''' % P(g["lair"]), "1 = ground under it, room for its height, not beyond its leash")
fn("k/harbor_ghoul/land_set", '''
scoreboard players set #g_land@ 1
summon minecraft:marker ~ ~ ~ {Tags:["le.hlm"]}
''' + "\n".join("execute store result score #g_e%s@ run data get entity @e[type=minecraft:marker,tag=le.hlm,limit=1] Pos[%d] 100" % (a, i) for i, a in enumerate("xyz")) + '''
kill @e[type=minecraft:marker,tag=le.hlm]
return 1
''', "the end of the leap is here")
# ---- on the boards
fn("k/harbor_ghoul/board", '''
scoreboard players operation #t4 le.l = #gt le.l
scoreboard players operation #t4 le.l %= #4 le.l
execute if score #t4 le.l matches 0..1 run function last_ember:lab/move
execute if score @s le.lst matches 90.. run function %G%/step
execute if score @s le.lcd matches ..0 if entity @a[%PL%,distance=..2.8] run function %G%/swing
execute if block ~ ~0.4 ~ minecraft:water run return run function %G%/fell
execute if score #t10 le.ct matches 0 run function %G%/board10
''', "le.hus 4: on the boards the vanilla AI of a drowned leads it")
fn("k/harbor_ghoul/step", "scoreboard players remove @s le.lst 90\n" + snd("alghoul.footsteps", 0.9), "a step")
fn("k/harbor_ghoul/swing", "scoreboard players set @s le.lcd 24\n" + snd("alghoul.attack") + "\n" + snd("alghoul.attack_swoosh", 1), "it strikes")
fn("k/harbor_ghoul/fell", '''
execute if score #g_lit@ matches 1 run return run function %G%/to_water
function %G%/travel
''', "it got into the water by itself: as after a dive (lit: it only swims there)")
fn("k/harbor_ghoul/light", '''
scoreboard players set #g_lit@ 0
execute if score #lit le.hb matches 1 run scoreboard players set #g_lit@ 1
execute if score @s le.hus matches 4 if predicate last_ember:contract/lit8 run scoreboard players set #g_lit@ 1
''', "#g_lit: the lighthouse burns, or it stands in the light of a lamp (block light 8 and more; at night)")
fn("k/harbor_ghoul/board10", '''
function %G%/light
execute if score #g_lit@ matches 1 run attribute @s minecraft:movement_speed modifier add last_ember:hunt_lit -0.3 add_multiplied_total
execute if score #g_lit@ matches 0 run attribute @s minecraft:movement_speed modifier remove last_ember:hunt_lit
execute if score #g_lit@ matches 1 run particle minecraft:smoke ~ ~1.6 ~ 0.4 0.6 0.4 0.01 6
scoreboard players set #g_wet@ 0
execute if function %G%/near_water run scoreboard players set #g_wet@ 1
execute if score #g_wet@ matches 0 run attribute @s minecraft:movement_speed modifier add last_ember:hunt_dry -0.4 add_multiplied_total
execute if score #g_wet@ matches 1 run attribute @s minecraft:movement_speed modifier remove last_ember:hunt_dry
particle minecraft:falling_water ~ ~1.2 ~ 0.4 0.6 0.4 0 3
execute if score #g_lit@ matches 0 if score @s le.hut matches 200.. run return run function %G%/dive
execute if score #g_lit@ matches 0 if score #g_loss@ matches 300.. run return run function %G%/dive
execute if entity @a[%PL%,distance=..3.4] run scoreboard players set #g_farh@ 0
execute if entity @a[%PL%,distance=..3.4] run return run scoreboard players set #g_far@ 0
scoreboard players add #g_far@ 10
execute if score #g_far@ matches 100.. run function %G%/far
''', "every 10 ticks on the boards: light, water, when to dive")
fn("k/harbor_ghoul/far", '''
scoreboard players set #g_far@ 60
tag @a remove le.htg
tag @p[%PL%,distance=..24] add le.htg
execute if score #g_leap@ matches ..0 unless entity @a[tag=le.htg,distance=..3.4] run function %G%/leap
execute if score @s le.hus matches 3 run return 0
# hurt from where it can neither walk nor leap: it does not stand there as a target, light or not
execute if score #g_farh@ matches 1 run function %G%/dive
''', "nobody in reach for 5 s: it leaps from the boards too")
W3 = [(3, 0), (-3, 0), (0, 3), (0, -3), (2, 2), (-2, 2), (2, -2), (-2, -2), (2, 0), (-2, 0), (0, 2), (0, -2), (1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)]
fn("k/harbor_ghoul/near_water", "\n".join("execute positioned ~%s 62 ~%s if block ~ ~ ~ minecraft:water if block ~ ~1 ~ #last_ember:blink_pass run return 1" % (x or "", z or "") for x, z in W3) + "\nreturn 0", "1 = open water within 3 (not the water under a floor)")
fn("k/harbor_ghoul/dive", '''
scoreboard players set #g_st@ 0
function %%G%%/pos
function %%G%%/dive_to
attribute @s minecraft:movement_speed modifier remove last_ember:hunt_lit
attribute @s minecraft:movement_speed modifier remove last_ember:hunt_dry
scoreboard players operation #g_ex@ = #g_dx@
scoreboard players operation #g_ez@ = #g_dz@
scoreboard players set #g_ey@ %d
scoreboard players set #g_hh@ 160
scoreboard players set @s le.hus 5
tag @s add le.hodd
function %%G%%/arc
execute positioned %s ~ %s run rotate @s facing ~ ~ ~
''' % (LU - 60, "~", "~") + snd("alghoul.short_taunt", 2, 0.9), "off the boards into the nearest water of its own")
out["k/harbor_ghoul/dive"] = out["k/harbor_ghoul/dive"].replace("execute positioned ~ ~ ~ run rotate @s facing ~ ~ ~\n", "")
fn("k/harbor_ghoul/dive_to", "\n".join("execute if score #g_st@ matches 0 positioned %s ~ %s if entity @s[distance=..%s] run return run function %%G%%/dive_%d" % (n(x + 0.5), n(z + 0.5), r_, k) for r_ in (4, 7, 10, 14, 80) for k, (x, z) in ST), "the nearest of its points")
for k, (x, z) in ST:
    fn("k/harbor_ghoul/dive_%d" % k, "function %%G%%/st_%d\nexecute positioned %s ~ %s store result score #g_t@ run execute if entity @s[distance=..5] run return run function %%G%%/dive_t {t:10}\nexecute positioned %s ~ %s if entity @s[distance=..9] run return run function %%G%%/dive_t {t:13}\nfunction %%G%%/dive_t {t:18}" % (k, n(x + 0.5), n(z + 0.5), n(x + 0.5), n(z + 0.5)), "there; the length of the arc by the distance")
    out["k/harbor_ghoul/dive_%d" % k] = out["k/harbor_ghoul/dive_%d" % k].replace(" store result score #g_t le.hun run execute if entity", " if entity")
fn("k/harbor_ghoul/dive_t", "$scoreboard players set #g_t@ $(t)", "macro")
# ---- under water to another point
fn("k/harbor_ghoul/travel_to", '''
scoreboard players operation #g_rx@ = #g_dx@
scoreboard players operation #g_rz@ = #g_dz@
scoreboard players set #g_rk@ 1
function %G%/travel_go
''', "under water to #g_dx #g_dz")
fn("k/harbor_ghoul/travel", '''
scoreboard players set #g_rk@ 0
function %G%/travel_go
''', "under water to another point (chosen when it comes up)")
fn("k/harbor_ghoul/travel_go", '''
data merge entity @s {NoAI:1b,Motion:[0.0d,0.0d,0.0d]}
attribute @s minecraft:movement_speed modifier remove last_ember:hunt_lit
attribute @s minecraft:movement_speed modifier remove last_ember:hunt_dry
scoreboard players set #g_loss@ 0
scoreboard players set @s le.hus 6
scoreboard players set @s le.hut 0
function %G%/pos
''' + "execute positioned ~ 63 ~ run " + "playsound minecraft:entity.generic.splash hostile @a[distance=..32] ~ ~ ~ 1 0.5", "under water")
fn("k/harbor_ghoul/under", '''
execute if score @s le.hut matches 1..12 run scoreboard players remove #g_y@ 56
execute if score @s le.hut matches 1..12 if score #g_x@ matches %d.. if score #g_y@ matches ..%d run scoreboard players set #g_y@ %d
execute if score @s le.hut matches 1..12 if score #g_y@ matches ..%d run scoreboard players set #g_y@ %d
execute if score @s le.hut matches 1..12 run function %%G%%/put
execute if score @s le.hut matches 30 run function %%G%%/elsewhere
execute if score @s le.hut matches 32..59 positioned ~ 63 ~ run particle minecraft:bubble_pop ~ ~0.05 ~ 0.6 0.05 0.6 0.02 3 force @a[distance=..40]
execute if score #g_dawn@ matches 1.. run return 0
execute if score @s le.hut matches 46..60 run scoreboard players add #g_y@ 50
execute if score #g_y@ matches %d.. run scoreboard players set #g_y@ %d
execute if score @s le.hut matches 46..60 run function %%G%%/put
execute if score @s le.hut matches 60 positioned ~ 63 ~ run function %%G%%/splash
execute if score @s le.hut matches 60.. run function %%G%%/to_water
''' % ((ax2 + 1) * 100, LA, LA, DE, DE, LU, LU), "le.hus 6: 3 s under water")
rise = g["rise"]
fn("k/harbor_ghoul/elsewhere", "execute if score #g_rk@ matches 0 run function %G%/rise_pick\nscoreboard players operation #g_x@ = #g_rx@\nscoreboard players operation #g_z@ = #g_rz@\n" +
   "scoreboard players set #g_y@ %d\nexecute if score #g_x@ matches %d.. run scoreboard players set #g_y@ %d\nfunction %%G%%/put" % (DE, (ax2 + 1) * 100, LA), "down there, under the other point")
fn("k/harbor_ghoul/rise_pick", "execute store result score #r@ run random value 0..%d\nscoreboard players set #g_ok@ 0\nscoreboard players set #i@ 0\nfunction %%G%%/rise_next" % (len(rise) - 1), "one of the points it comes up at, not nearer than 6 to anybody")
fn("k/harbor_ghoul/rise_next", "\n".join("execute if score #r@ matches %d positioned %s 63 %s unless entity @a[gamemode=!spectator,distance=..6.6] run function %%G%%/rise_%d" % (k, n(x + 0.5), n(z + 0.5), k) for k, (x, z) in enumerate(rise)) + '''
execute if score #g_ok@ matches 1 run return 1
scoreboard players add #i@ 1
scoreboard players add #r@ 1
execute if score #r@ matches %d.. run scoreboard players set #r@ 0
execute if score #i@ matches ..%d run return run function %%G%%/rise_next
function %%G%%/rise_2
''' % (len(rise), len(rise) - 1), "the next one")
for k, (x, z) in enumerate(rise): fn("k/harbor_ghoul/rise_%d" % k, "scoreboard players set #g_ok@ 1\nscoreboard players set #g_rx@ %d\nscoreboard players set #g_rz@ %d" % (x * 100 + 50, z * 100 + 50), "point %d" % k)
# ---- the rest
fn("k/harbor_ghoul/tick10", '''
function last_ember:contract/m/tick10
execute if score @s le.ls matches 2 unless score @s le.hus matches 4 run function %G%/light
''', "every 10 ticks")
fn("k/harbor_ghoul/half", '''
%s
$execute at @a[%%PL%%,distance=..32,sort=nearest,limit=1] run function %%G%%/half_two {id:"$(id)"}
''' % snd("alghoul.short_taunt", 2.4, 0.7), "half of its health: two of the drowned come up, once")
fn("k/harbor_ghoul/half_two", "\n".join('''scoreboard players set #near@ 0
scoreboard players set #wet le.ct 0
execute as @p run function last_ember:contract/m/near {id:"%s",kind:"harbor_ghoul_w"}
$execute if score #near@ matches 0 positioned %s 61 %s run function last_ember:contract/k/harbor_ghoul_w/brood {id:"$(id)"}''' % ("@ID@", n(x + 0.5), n(z + 0.5)) for x, z in (rise[0], rise[1])), "at the nearest player: beside him on the boards, or in the water of its lair")
out["k/harbor_ghoul/half_two"] = out["k/harbor_ghoul/half_two"].replace("execute as @p run function last_ember:contract/m/near {id:\"@ID@\"", "$execute as @p run function last_ember:contract/m/near {id:\"$(id)\"")
BR = 'Tags:["le.brood","le.brood_$(id)","le.noelite","le.rolled","le.eq_done","le.hbs","le.hunt"%s],CustomName:{text:"Утопленник"},CanPickUpLoot:0b,IsBaby:0b,' + SKIN(("drowner_head", "lab_drowner"))
fn("k/harbor_ghoul/brood", '$summon minecraft:husk ~ ~ ~ {' + BR % "" + '}\nparticle minecraft:splash ~ ~0.6 ~ 0.4 0.6 0.4 0.1 30\n' + snd("drowner.dialog_growl", 1.4), "one of those who come for the reader (macro id): a husk (a drowned does not leave the water by day), in the skin of the drowned")
fn("k/harbor_ghoul_w/brood", '$summon minecraft:drowned ~ ~ ~ {' + BR % ',"le.hbrw"' + '}\nparticle minecraft:splash ~ ~0.6 ~ 0.5 0.6 0.5 0.1 40\n' + snd("drowner.uw_dive_short", 1.6), "one of the two at half health (macro id): a drowned, no trident")
fn("k/harbor_ghoul/dawn", '''
scoreboard players add #g_dawn@ 1
execute if score @s le.hus matches 4 run function %G%/dive
execute if score @s le.hus matches 1..2 run function %G%/travel
execute if score @s le.hus matches 6 if score @s le.hut matches 20.. run scoreboard players set #g_dawn@ 9
execute if score @s le.ls matches 1 run scoreboard players set #g_dawn@ 9
execute if score #g_dawn@ matches ..8 run return 0
execute as @e[type=minecraft:drowned,tag=le.hbrw] run function last_ember:contract/m/vanish
return 1
''', "by day, every second: into the water and down; 1 = out of sight")
fn("k/harbor_ghoul/idle", "execute if score #r le.l matches 0 run %s\nexecute if score #r le.l matches 1 run %s\nexecute if score #r le.l matches 2 run %s" % (snd("alghoul.calm_growl", 1.8, 0.9), snd("alghoul.breath", 1.8, 0.9), snd("alghoul.agressive_snarl", 1.8, 0.9)), "a sound now and then (lab/idle)")
fn("k/harbor_ghoul/dying", '''
execute if score @s le.lt matches 1 run %s
execute if score @s le.lt matches 1 run attribute @s minecraft:movement_speed modifier remove last_ember:hunt_lit
execute if score @s le.lt matches ..40 if block ~ ~-0.4 ~ #last_ember:blink_pass run tp @s ~ ~-0.4 ~
execute if score @s le.lt matches 12 run function last_ember:lab/lie
execute if score @s le.lt matches 12 run %s
execute if score @s le.lt matches 12 run particle minecraft:item{item:"minecraft:rotten_flesh"} ~ ~0.3 ~ 0.5 0.1 0.5 0.08 14
execute if score @s le.lt matches 30..69 if block ~ ~0.2 ~ minecraft:water run tp @s ~ ~-0.06 ~
execute if score @s le.lt matches 30..69 unless block ~ ~0.2 ~ minecraft:water run tp @s ~ ~-0.025 ~
execute if score @s le.lt matches 70.. run function last_ember:lab/remove
''' % (snd("alghoul.death", 2.2, 0.8), snd("alghoul.bodyfall", 1.4, 0.8)), "le.ls 3 (lab/dying)")
fn("k/harbor_ghoul/hit", '''
advancement revoke @s only last_ember:contract/ghoul_hit
''' + snd("drowner.mv_flesh", 1, 1, "~ ~1 ~") + '''
function last_ember:wound/rot
''', "advancement reward: a player hurt by the ghoul: the rotten wound")
fn("k/harbor_ghoul/pain", snd("alghoul.pain", 1.8, 0.9), "lab/pain")

# ================================================================== 2. the scolopendra of the caves
c = CENT; (X1, Y1, Z1, X2, Y2, Z2), IN_ = c["arena"], c["inset"]; FL = c["feet"]; UN = FL - 1.5
cx, cz = (X1 + X2 + 1) / 2, (Z1 + Z2 + 1) / 2
HEAR = box(X1 - 3, Y1 - 2, Z1 - 3, X2 + 3, Y2 + 2, Z2 + 3)
LIM = [(X1 + IN_) * 100 + 50, (X2 - IN_ + 1) * 100 - 50, (Z1 + IN_) * 100 + 50, (Z2 - IN_ + 1) * 100 - 50]
HERE = "@e[type=minecraft:marker,tag=le.hcp,limit=1]"
src = [l for l in open(os.path.join(DP, "function/lab/fish/spawn.mcfunction"), encoding="utf-8").read().split("\n") if l.startswith("summon ")][0]
body = re.sub(r'^summon minecraft:silverfish ~ ~-1\.5 ~ \{Tags:\[[^\]]*\]', '$summon minecraft:silverfish ~ ~-1.5 ~ {Tags:[%s,"le.cent","le.hcent"],CustomName:{text:"Пещерная сколопендра",color:"dark_red"}' % TAGS, src)
body = body.replace("Health:570f", "Health:$(max)f").replace('{id:"minecraft:max_health",base:570}', '{id:"minecraft:max_health",base:$(max)},{id:"minecraft:armor",base:$(arm)}').replace('{id:"minecraft:attack_damage",base:5}', '{id:"minecraft:attack_damage",base:0}').replace('{id:"minecraft:knockback_resistance",base:0.6}', '{id:"minecraft:knockback_resistance",base:1}')
assert "$(max)f" in body and "$(arm)" in body and "le.hcent" in body
fn("k/cave_centipede/spawn", "function %C%/wipe\n" + SPAWN % "%C%" + '''
execute as @e[type=minecraft:silverfish,tag=le.hcent,tag=!le.cbuilt] at @s run function last_ember:lab/cent/build
scoreboard players set #c_box@ 0
execute as @e[type=minecraft:silverfish,tag=le.hcent] at @s run function %C%/own_boxes
execute as @e[type=minecraft:silverfish,tag=le.hcent] run scoreboard players set @s le.hus 9''', "the scolopendra under its hall (macro, gen/spawn_<id>)")
fn("k/cave_centipede/summon", body, "the body: the sample of T-018 (its head, claws, feelers), under the floor")
fn("k/cave_centipede/body", """
scoreboard players operation #id le.l = @s le.lnk
tag @s add le.cme
execute as @e[type=minecraft:marker,tag=le.cmark] if score @s le.lnk = #id le.l at @s unless entity @e[type=minecraft:silverfish,tag=le.cme,distance=..0.25] run function last_ember:lab/cent/rec
tag @s remove le.cme
scoreboard players operation #t3 le.l = #gt le.l
scoreboard players operation #t3 le.l %= #3 le.l
execute if score #t3 le.l matches 0 if score @s le.lsp matches 2.. run function last_ember:lab/cent/step
execute if score @s le.lan matches 1.. run return run function last_ember:lab/cent/snap_tick
execute unless score @s le.hus matches 6 run return 0
scoreboard players operation #t5 le.l = #gt le.l
scoreboard players operation #t5 le.l %= #10 le.ct
execute if score #t5 le.l matches 0 run function last_ember:lab/gen/cent_ant_l
execute if score #t5 le.l matches 4 run function last_ember:lab/gen/cent_ant_r
execute if score #t5 le.l matches 6 run function last_ember:lab/gen/cent_claw_chew""", "lab/cent/tick of the sample with half of its small life: a feeler every 10 ticks instead of 4, the claws every 10 instead of 5, only above the ground (every merge of a display is dear)")
fn("k/cave_centipede/own_boxes", """
scoreboard players operation #id le.l = @s le.lnk
execute as @e[type=minecraft:interaction,tag=le.cbox] if score @s le.lnk = #id le.l run tag @s add le.hbox
execute as @e[type=minecraft:interaction,tag=le.hbox] run tag @s add le.hbody
execute as @e[type=minecraft:item_display,tag=le.cseg] if score @s le.lnk = #id le.l run tag @s add le.hbody
execute as @e[type=minecraft:marker,tag=le.cmark] if score @s le.lnk = #id le.l run tag @s add le.hbody""", "le.hbody = every part of its body that is no passenger (wipe); its hit boxes are asked only after a punch (lab/cent/boxes); those of the samples every tick, as before (lab/tick)")
# ---- the hit boxes of the body on end: they stand where its belly and its head are seen (one box over the other from the floor to the head)
# and go back to the segments with it; moved and sized only when it rears and when it comes down (#c_box 1 = up), never every tick
SEG = [(1.35, 0.75), (1.35, 0.75), (1.3, 0.72), (1.26, 0.7)]                      # width, height of cb0..cb3 (lab/gen/cent_build)
UPB = [(2.2, -1.2, 2.0, 2.0), (1.1, -1.2, 2.0, 1.15), (0, -1.25, 2.0, 1.15), (0, -2.7, 1.7, 1.1)]     # up, forward, width, height
LIE = ((0, 0.4, 8), (1, -0.7, 0), (2, -1.8, 0), (3, -2.9, 0))                     # segment, forward, pitch: the front of the body thrown on the floor
fn("k/cave_centipede/boxes_up", "scoreboard players set #c_box@ 1\n" + "\n".join("execute at @s rotated ~ 0 positioned ^ ^%s ^%s as @e[type=minecraft:interaction,tag=le.hbox,tag=le.cb%d] run function %%C%%/box_up_%d" % (n(u), n(f), k, k) for k, (u, f, w, h) in enumerate(UPB)), "as it on end: the boxes of its first four segments stand where they and the head are seen")
for k, (u, f, w, h) in enumerate(UPB): fn("k/cave_centipede/box_up_%d" % k, "tp @s ~ ~ ~\ndata merge entity @s {width:%sf,height:%sf}" % (w, h), "as the box %d, at its place" % k)
fn("k/cave_centipede/boxes_back", "scoreboard players set #c_box@ 0\n" + "\n".join("data merge entity @e[type=minecraft:interaction,tag=le.hbox,tag=le.cb%d,limit=1] {width:%sf,height:%sf}" % (k, w, h) for k, (w, h) in enumerate(SEG)), "it is not on end any more: the boxes have the size of their segments again")
fn("k/cave_centipede/lie", "scoreboard players operation #id le.l = @s le.lnk\n" + "\n".join("execute at @s rotated ~ 0 positioned ^ ^ ^%s as @e[type=minecraft:item_display,tag=le.cs%d] if score @s le.lnk = #id le.l run tp @s ~ ~ ~ ~ %d\nexecute at @s rotated ~ 0 positioned ^ ^ ^%s run tp @e[type=minecraft:interaction,tag=le.hbox,tag=le.cb%d,limit=1] ~ ~ ~" % (n(z), k, p, n(z), k) for k, z, p in LIE) + "\nexecute if score #c_box@ matches 1 run function %C%/boxes_back", "the front of its body lies on the floor before it, its boxes too")
fn("k/cave_centipede/wipe", "kill @e[tag=le.hbody]\nkill @e[type=minecraft:marker,tag=le.hcp]\nscoreboard players set #c_orp@ 0", "no part of a body without its carrier (before a new one comes, at contract/reset, r2/sec); the samples of the lab have no tag le.hbody")
ALL4 = " ".join("if loaded %d %d %d" % (x, FL, z) for x in (X1, X2) for z in (Z1, Z2))
fn("k/cave_centipede/orphan", """
execute as @e[type=minecraft:silverfish,tag=le.hcent,limit=1] run return run function %C%/strange
execute unless entity @e[tag=le.hbody,limit=1] run return run scoreboard players set #c_orp@ 0
scoreboard players add #c_orp@ 1
execute if score #c_orp@ matches 5.. run function %C%/wipe""", "every second while its hall is loaded (r2/sec): a body without its carrier (peaceful took it) for 5 s: gone")
fn("k/cave_centipede/strange", """
scoreboard players set #c_orp@ 0
scoreboard players operation #id le.l = @s le.lnk
execute as @e[tag=le.hbody] unless score @s le.lnk = #id le.l run kill @s""", "as the carrier, every second: parts of an older body (their chunk was loaded after contract/reset) go")
fn("k/cave_centipede/still", "execute if score @s le.ls matches 1 run scoreboard players set @s le.ls 0\nfunction %C%/asleep", "le.ls 0 = under the ground until the fight: 1, nothing else happens")
fn("k/cave_centipede/pre", '''
function %C%/hear
scoreboard players add @s le.hut 2
execute if score #c_first@ matches 1.. run scoreboard players remove #c_first@ 2
execute if score #c_cool@ matches 1.. run scoreboard players remove #c_cool@ 2
execute if score #c_amb@ matches 1.. run scoreboard players remove #c_amb@ 2
execute if score #c_up@ matches 1.. run scoreboard players remove #c_up@ 2
execute if score @s le.hus matches 6 run return run function %C%/above
execute if score @s le.hus matches 1..2 run return run function %C%/under
execute if score @s le.hus matches 5 run return run function %C%/reared
execute if score @s le.hus matches 3 run return run function %C%/rumble
execute if score @s le.hus matches 4 run return run function %C%/surfacing
execute if score @s le.hus matches 7 run return run function %C%/slam
execute if score @s le.hus matches 8 run return run function %C%/burrowing
''', "every second tick (contract/r2/tick), as it at itself: all it does")
fn("k/cave_centipede/hurt", '''
execute if score #c_deaf@ matches 1 if score #c_amb@ matches 1.. run function %C%/ambushed
scoreboard players set #c_deaf@ 0
''', "it lost health")
fn("k/cave_centipede/hitby", '''
execute unless entity @s[tag=le.hhs] run scoreboard players set #c_deaf@ 1
execute if entity @s[%s] run scoreboard players set @s le.huh 60
''' % HEAR, "as a player who hurt it: it hears him for 3 s; #c_deaf 1 = it had not heard him when it came up")
fn("k/cave_centipede/ambushed", '''
function last_ember:contract/m/more {p:75}
particle minecraft:electric_spark ~ ~1.6 ~ 0.5 0.8 0.5 0.4 16
particle minecraft:enchanted_hit ~ ~1.6 ~ 0.5 0.8 0.5 0.3 16
''' + snd("scolopendromorph.combat_paralysed", 1.6), "the ambush: a blow of one it had not heard counts 1.75 times")
# ---- hearing
fn("k/cave_centipede/hear", '''
tag @a[tag=le.hhd] remove le.hhd
execute as @a[%%PL%%,distance=..32] run function %%C%%/ear
execute store result score #c_n@ if entity @a[tag=le.hhd]
execute if score #c_n@ matches 0 run return run scoreboard players add #c_sil@ 2
scoreboard players set #c_sil@ 0
execute unless score #t10 le.ct matches 1..5 unless score #t10 le.ct matches 8 run function %%C%%/mark
''' % (), "who is heard now (tag le.hhd)")
fn("k/cave_centipede/mark", '''
scoreboard players set #c_has@ 1
execute if score #gt le.l matches -2147483648.. as @a[tag=le.hhd,sort=nearest,limit=1] at @s run tp %s ~ %s ~
execute as %s at @s unless entity @s[x=%s,z=%s,y=0,dy=250,dx=%s,dz=%s] run function %%C%%/clamp
''' % (HERE, n(UN), HERE, n(LIM[0] / 100), n(LIM[2] / 100), n((LIM[1] - LIM[0]) / 100 - 1), n((LIM[3] - LIM[2]) / 100 - 1)), "the point it goes to = the nearest it hears (twice in ten ticks)")
out["k/cave_centipede/mark"] = out["k/cave_centipede/mark"].replace("execute if score #gt le.l matches -2147483648.. as", "execute as")
fn("k/cave_centipede/ear", '''
execute if score @s le.huh matches 1.. run scoreboard players remove @s le.huh 2
scoreboard players set #x@ 0
execute if score @s le.hua matches 1.. run scoreboard players set #x@ 1
execute if score @s le.hub matches 1.. run scoreboard players set #x@ 1
execute if score @s le.huc matches 1.. run scoreboard players set #x@ 1
execute if score @s le.hud matches 1.. run scoreboard players set #x@ 1
execute if score #x@ matches 1 run function %%C%%/noise
execute if score @s le.huh matches 1.. if entity @s[%s] run tag @s add le.hhd
''' % HEAR, "as a player: did he walk, sprint, jump or fall (the statistics; crouching has its own) - heard for 10 ticks from now")
fn("k/cave_centipede/noise", '''
scoreboard players set @s le.hua 0
scoreboard players set @s le.hub 0
scoreboard players set @s le.huc 0
scoreboard players set @s le.hud 0
execute unless score @s le.huh matches 10.. run scoreboard players set @s le.huh 10
''', "he made a noise")
fn("k/cave_centipede/clamp", '''
execute if entity @s[x=%s,y=0,z=%s,dx=30,dy=250,dz=100] run tp @s %s ~ ~
execute if entity @s[x=%s,y=0,z=%s,dx=30,dy=250,dz=100] run tp @s %s ~ ~
execute at @s if entity @s[x=%s,y=0,z=%s,dx=100,dy=250,dz=30] run tp @s ~ ~ %s
execute at @s if entity @s[x=%s,y=0,z=%s,dx=100,dy=250,dz=30] run tp @s ~ ~ %s
''' % tuple(n(v) for v in (LIM[0]/100-31, LIM[2]/100-50, LIM[0]/100, LIM[1]/100, LIM[2]/100-50, LIM[1]/100, LIM[0]/100-50, LIM[2]/100-31, LIM[2]/100, LIM[0]/100-50, LIM[3]/100, LIM[3]/100)), "as the point: it stays inside the hall, two from its walls")
fn("k/cave_centipede/asleep", '''
execute unless score @s le.hus matches 0 run function %%C%%/bed
execute unless entity @a[%%PL%%,distance=..24] run return 1
scoreboard players remove #c_rum@ 2
execute if score #c_rum@ matches ..0 if entity @a[%%PL%%,distance=..16] run function %%C%%/sleep_rumble
execute as @a[%%PL%%,distance=..32] run function %%C%%/ear
execute if entity @a[tag=le.hhd] run function %%C%%/start
tag @a[tag=le.hhd] remove le.hhd
return 1
''' % (), "le.ls 0: under the ground until somebody is heard in its hall")
fn("k/cave_centipede/coil", '''
scoreboard players operation #id le.l = @s le.lnk
execute if score #c_box@ matches 1 run function %C%/boxes_back
execute at @s as @e[type=minecraft:item_display,tag=le.cseg] if score @s le.lnk = #id le.l run tp @s ~ ~ ~ 0 0
execute at @s as @e[type=minecraft:interaction,tag=le.cbox] if score @s le.lnk = #id le.l run tp @s ~ ~ ~
execute at @s as @e[type=minecraft:marker,tag=le.cmark] if score @s le.lnk = #id le.l run tp @s ~ ~ ~
execute as @e[type=minecraft:marker,tag=le.cmark] if score @s le.lnk = #id le.l run data modify entity @s data.h set value []
''', "under the ground its body lies in one point under its head: it comes out of the hole after it")
fn("k/cave_centipede/bed", '''
scoreboard players set @s le.hus 0
scoreboard players set @s le.hut 0
data merge entity @s {NoAI:1b,Invulnerable:1b}
effect give @s minecraft:invisibility infinite 0 true
execute in minecraft:overworld run tp @s %s
function last_ember:lab/gen/cent_rear_back
function %%C%%/coil
function last_ember:lab/cent/step
kill @e[type=minecraft:marker,tag=le.hcp]
execute at @s run summon minecraft:marker ~ ~ ~ {Tags:["le.hcp"]}
execute store result score #c_rum@ run random value 80..140
scoreboard players set #c_amb@ 0
scoreboard players set #c_cool@ 0
scoreboard players set #c_has@ 0
scoreboard players set #c_sil@ 0
scoreboard players set #c_up@ 0
scoreboard players set #c_deaf@ 0
tag @a remove le.hhs
''' % P([c["lair"][0] + 0.5, UN, c["lair"][2] + 0.5]), "(new, or back in its lair) under the floor, whole, all its parts with it")
fn("k/cave_centipede/sleep_rumble", '''
execute store result score #c_rum@ run random value 80..140
execute positioned ~ %d ~ run function %%C%%/quiver
''' % FL + "execute positioned ~ %d ~ run " % FL + snd("scolopendromorph.combat_underground_mouvement", 1.4, 0.8), "it stirs: the direction can be heard")
fn("k/cave_centipede/quiver", '''
particle minecraft:block{block_state:"minecraft:gravel"} ~ ~0.05 ~ 1.4 0.02 1.4 0.05 14
execute as @a[%PL%,distance=..16] at @s run particle minecraft:block{block_state:"minecraft:gravel"} ~ ~0.05 ~ 1 0.02 1 0.03 6 normal @s
''', "small stones tremble")
fn("k/cave_centipede/start", '''
scoreboard players set @s le.ls 2
scoreboard players set @s le.lt 0
scoreboard players set @s le.hus 2
scoreboard players set @s le.hut 0
scoreboard players set #c_first@ 200
scoreboard players set #c_sil@ 0
execute store result score @s le.lhp run data get entity @s Health
''' + "execute positioned ~ %d ~ run " % FL + snd("scolopendromorph.combat_eruption_additional", 2, 0.6), "somebody walks over it: the fight; ten seconds of rumble before it comes up")
# ---- under the ground
fn("k/cave_centipede/under", '''
scoreboard players operation #x@ = @s le.hut
scoreboard players operation #x@ %%= #20@
execute if score #x@ matches 0 positioned ~ %d ~ run function %%C%%/under_sound
execute if score #c_has@ matches 0 run function %%C%%/circle
execute if score #c_has@ matches 1 run scoreboard players set @s le.hus 2
execute if entity %s run function %%C%%/arrived
execute if score @s le.hus matches 3 run return 0
execute unless entity %s if score #c_has@ matches 1 if score #r2_centipede_hf le.ct matches 0 facing entity %s feet run tp @s ^ ^ ^0.5 ~ 0
execute unless entity %s if score #c_has@ matches 1 if score #r2_centipede_hf le.ct matches 1 facing entity %s feet run tp @s ^ ^ ^0.58 ~ 0
execute unless entity %s if score #c_has@ matches 0 facing entity %s feet run tp @s ^ ^ ^0.32 ~ 0
execute at @s run function %%C%%/strip
''' % (FL, HERE.replace("limit=1", "distance=..0.5"), HERE.replace("limit=1", "distance=..0.3"), HERE, HERE.replace("limit=1", "distance=..0.3"), HERE, HERE.replace("limit=1", "distance=..0.3"), HERE), "le.hus 1 and 2: under the floor to where it heard something last (5 blocks a second, 5.8 from half health), or in circles")
fn("k/cave_centipede/under_sound", "execute if score #c_first@ matches 121.. run %s\nexecute if score #c_first@ matches 61..120 run %s\nexecute if score #c_first@ matches 1..60 run %s\nexecute if score #c_first@ matches 0 run %s\nexecute if score #c_first@ matches 1.. run function %%C%%/quiver" %
   (snd("scolopendromorph.combat_underground_mouvement", 1.0, 0.7), snd("scolopendromorph.combat_underground_mouvement", 1.5, 0.85), snd("scolopendromorph.combat_underground_mouvement", 2.2, 1.0), snd("scolopendromorph.combat_underground_mouvement", 1.5, 1)), "the rumble under the floor, growing before the first surfacing")
fn("k/cave_centipede/strip", '''
execute positioned ~ %d ~ run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~0.05 ~ 0.35 0.03 0.35 0.08 7 force @a[distance=..32]
execute if score #x@ matches 0..1 positioned ~ %d ~ run particle minecraft:dust_plume ~ ~0.1 ~ 0.3 0.05 0.3 0.01 3 force @a[distance=..32]
''' % (FL, FL), "the strip of crumbs that runs over the floor")
CIRC = [(cx + 4.2 * math.cos(math.radians(a)), cz + 4.2 * math.sin(math.radians(a))) for a in range(0, 360, 60)]
fn("k/cave_centipede/circle", '''
scoreboard players set @s le.hus 1
execute unless entity %s run return 0
scoreboard players add #c_ci@ 1
execute if score #c_ci@ matches 6.. run scoreboard players set #c_ci@ 0
''' % HERE.replace("limit=1", "distance=..0.5") + "\n".join("execute if score #c_ci@ matches %d run tp %s %s %s %s" % (i, HERE, n(round(x, 2)), n(UN), n(round(z, 2))) for i, (x, z) in enumerate(CIRC)), "everybody is quiet: round and round under the hall")
fn("k/cave_centipede/arrived", '''
execute if score #c_has@ matches 0 run return 0
execute if score #c_first@ matches 1.. run return 0
execute if score #c_cool@ matches 1.. run return 0
scoreboard players set @s le.hus 3
scoreboard players set @s le.hut 0
''' + "execute positioned ~ %d ~ run " % FL + snd("scolopendromorph.movement_pre_emerge", 2.2, 1), "at the point: a second of rumble on the spot")
fn("k/cave_centipede/rumble", '''
execute positioned ~ %d ~ run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~0.1 ~ 0.9 0.1 0.9 0.2 14 force @a[distance=..32]
execute positioned ~ %d ~ run particle minecraft:dust_plume ~ ~0.1 ~ 0.8 0.05 0.8 0.03 4 force @a[distance=..32]
execute if score @s le.hut matches 20.. run function %%C%%/surface
''' % (FL, FL), "le.hus 3: under one's feet")
fn("k/cave_centipede/surface", '''
scoreboard players set @s le.hus 4
scoreboard players set @s le.hut 0
scoreboard players set #c_has@ 0
scoreboard players set #c_sil@ 0
scoreboard players set #c_amb@ 84
function %%C%%/coil
tag @a remove le.hhs
tag @a[tag=le.hhd] add le.hhs
execute store result score #c_up@ run random value 200..280
execute if score #r2_centipede_hf le.ct matches 1 store result score #c_up@ run random value 160..200
scoreboard players set #c_slam@ 100
execute positioned ~ %d ~ run function last_ember:lab/s/fish_emerge
execute positioned ~ %d ~ run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~0.3 ~ 1.2 0.5 1.2 0.3 90 force @a[distance=..32]
execute positioned ~ %d ~ run particle minecraft:block{block_state:"minecraft:gravel"} ~ ~0.6 ~ 0.5 0.9 0.5 0.4 40 force @a[distance=..32]
tag @s add le.lme
execute positioned ~ %d ~ as @a[%%PL%%,distance=..3] at @s run function %%C%%/blast
tag @s remove le.lme
''' % (FL, FL, FL, FL), "up it comes: 8 and the quake to everybody within 3; whom it does not hear now can ambush it (le.hhs = heard)")
fn("k/cave_centipede/blast", '''
tag @s add le.noven
function last_ember:contract/m/strike
tag @s remove le.noven
effect give @s minecraft:slow_falling 3 0 true
function last_ember:wound/quake
''', "as a player where it came up")
fn("k/cave_centipede/surfacing", '''
tp @s ~ ~0.375 ~
execute at @s run function %C%/body
execute if score @s le.hut matches 4.. run function %C%/rear_up
''', "le.hus 4: out of the floor")
belly = 'data modify entity @s item.components."minecraft:item_model" set value "last_ember:lab/cent_seg_belly"'
fn("k/cave_centipede/rear_up", '''
scoreboard players set @s le.hus 5
scoreboard players set @s le.hut 0
execute store result entity @s Pos[1] double 1 run scoreboard players get #floor@
data merge entity @s {Invulnerable:0b}
execute if entity @a[tag=le.hhd] run rotate @s facing entity @p[tag=le.hhd] feet
rotate @s ~ 0
function last_ember:lab/turn
scoreboard players operation #id le.l = @s le.lnk
function last_ember:lab/gen/cent_rear_up
execute at @s run function last_ember:lab/cent/rear_body_up
function %C%/boxes_up
''' + "\n".join("execute as @e[type=minecraft:item_display,tag=le.cs%d] if score @s le.lnk = #id le.l run %s" % (k, belly) for k in range(3)) + '''
function last_ember:lab/s/fish_taunt
''', "reared up, the pale belly open: the four seconds of the ambush")
out["k/cave_centipede/rear_up"] = out["k/cave_centipede/rear_up"].replace("rotate @s ~ 0\n", "execute rotated as @s run rotate @s ~ 0\n", 1)
fn("k/cave_centipede/reared", '''
scoreboard players operation #x@ = @s le.hut
scoreboard players operation #x@ %= #3 le.l
execute rotated as @s rotated ~ 0 if score #x@ matches 0 positioned ^ ^1.6 ^-0.5 run particle minecraft:electric_spark ~ ~ ~ 0.35 0.6 0.35 0.15 3
execute rotated as @s rotated ~ 0 if score #x@ matches 1 positioned ^ ^1.6 ^-0.5 run particle minecraft:wax_on ~ ~ ~ 0.35 0.6 0.35 1 2
execute if score @s le.hut matches 40 if entity @a[tag=le.hhd,distance=..3.4] run function %C%/snatch
execute if score @s le.hut matches 50 run function last_ember:lab/gen/cent_rear_up
execute if score @s le.hut matches 72 run function %C%/slam_hit
execute if score @s le.hut matches 80.. run function %C%/down
''', "le.hus 5")
fn("k/cave_centipede/snatch", '''
rotate @s facing entity @p[tag=le.hhd] feet
execute rotated as @s run rotate @s ~ 0
function last_ember:lab/turn
function last_ember:lab/gen/cent_rear_slam
function last_ember:lab/s/fish_swing
''' + STRIKE % "execute as @a[tag=le.hhd,distance=..3.4,sort=nearest,limit=1] at @s run function last_ember:contract/m/strike", "the head darts down at the nearest one it hears")
fn("k/cave_centipede/slam_hit", '''
scoreboard players operation #id le.l = @s le.lnk
execute if entity @a[tag=le.hhd,distance=..8] run rotate @s facing entity @p[tag=le.hhd] feet
execute rotated as @s run rotate @s ~ 0
function last_ember:lab/turn
function last_ember:lab/gen/cent_rear_slam
function %C%/lie
function last_ember:lab/cent/step
function last_ember:lab/s/fish_emerge
playsound last_ember:creature.scolopendromorph.combat_hit hostile @a[distance=..48] ~ ~ ~ 1.8 0.8
execute at @s rotated ~ 0 positioned ^ ^ ^1.8 run particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~0.2 ~ 1.0 0.3 1.0 0.25 50
tag @s add le.lme
execute at @s rotated ~ 0 positioned ^ ^ ^2.2 as @a[tag=le.hhd,distance=..2.6] at @s run function %C%/slammed
tag @s remove le.lme
''', "the body comes down on whom it hears")
fn("k/cave_centipede/slammed", '''
tag @s add le.noven
function last_ember:contract/m/strike
tag @s remove le.noven
''', "as a player under the body: no venom")
fn("k/cave_centipede/down", '''
scoreboard players set @s le.hus 6
scoreboard players set @s le.hut 0
execute if score #c_box@ matches 1 run function %C%/boxes_back
scoreboard players operation #id le.l = @s le.lnk
function last_ember:lab/gen/cent_rear_back
execute as @e[type=minecraft:marker,tag=le.cmark] if score @s le.lnk = #id le.l run function last_ember:lab/cent/replace
execute store result score #c_slam@ run random value 110..170
''', "on all its legs again")
fn("k/cave_centipede/above", '''
execute if score #c_up@ matches ..0 run return run function %%C%%/burrow
execute if score #c_sil@ matches 160.. run return run function %%C%%/burrow
scoreboard players set @s le.lsp 0
execute if score #c_n@ matches 0 run function %%C%%/listen
execute if score #c_n@ matches 1.. run function %%C%%/chase
function last_ember:lab/turn
execute at @s run function %%C%%/body
execute if score @s le.lst matches 60.. run function last_ember:lab/fish/step
''' % (), "le.hus 6: above the ground")
fn("k/cave_centipede/listen", '''
scoreboard players operation #x@ = @s le.hut
scoreboard players operation #x@ %= #30@
execute if score #x@ matches 0 store result score #r@ run random value 0..3
execute if score #x@ matches 0 if score #r@ matches 0 run rotate @s ~35 0
execute if score #x@ matches 0 if score #r@ matches 1 run rotate @s ~-35 0
execute if score #x@ matches 0 if score #r@ matches 2 run rotate @s ~18 0
execute if score #x@ matches 0 if score #r@ matches 3 run rotate @s ~-18 0
execute if score #x@ matches 14 run ''' + snd("scolopendromorph.combat_folded", 1.4, 1.2), "nobody is heard: the head turns, the claws click")
out["k/cave_centipede/listen"] = re.sub(r"run rotate @s ~(-?\d+) 0", r"rotated as @s run rotate @s ~\1 0", out["k/cave_centipede/listen"])
fn("k/cave_centipede/stride", '''
execute unless entity @a[tag=le.hhd,distance=..1.9] unless entity %s facing entity %s feet positioned ^ ^ ^0.17 run function %%C%%/go
''' % (HERE.replace("limit=1", "distance=..1.8"), HERE), "a step of the chase (every tick: its body follows its path point by point)")
fn("k/cave_centipede/go", "tp @s ~ %d ~\nscoreboard players set @s le.lsp 17\nscoreboard players add @s le.lst 17" % FL, "there it goes: 0.17 a tick (le.lsp, le.lst as lab/move counts them)")
fn("k/cave_centipede/odd", '''
execute if score @s le.hus matches 4 run return run function %C%/surfacing
execute if score @s le.hus matches 8 run return run function %C%/burrowing
execute unless score @s le.hus matches 6 run return 0
execute unless score #c_n@ matches 1.. run return 0
function %C%/stride
scoreboard players operation #t3 le.l = #gt le.l
scoreboard players operation #t3 le.l %= #3 le.l
execute unless score @s le.lan matches 1.. unless score #t3 le.l matches 0 run return 0
execute at @s run function %C%/body
''', "the ticks between: what it does at the full pace")
fn("k/cave_centipede/chase", '''
scoreboard players remove #c_slam@ 2
rotate @s facing entity @p[tag=le.hhd] feet
execute rotated as @s run rotate @s ~ 0
execute if score #c_slam@ matches ..0 if entity @a[tag=le.hhd,distance=2.5..5] run return run function %%C%%/slam_start
execute if score @s le.lcd matches 19..20 if entity @a[tag=le.hhd,distance=..3.2] run function %%C%%/bite
execute if score @s le.lcd matches ..0 if entity @a[tag=le.hhd,distance=..2.8] run function last_ember:lab/fish/swing
function %%C%%/stride
''' % (), "after the nearest one it hears: the claws (venom), the body")
fn("k/cave_centipede/bite", STRIKE % "execute as @a[tag=le.hhd,distance=..3.2,sort=nearest,limit=1] at @s run function last_ember:contract/m/strike", "the claws close")
fn("k/cave_centipede/slam_start", '''
scoreboard players set @s le.hus 7
scoreboard players set @s le.hut 0
scoreboard players operation #id le.l = @s le.lnk
function last_ember:lab/turn
function last_ember:lab/gen/cent_rear_up
execute at @s run function last_ember:lab/cent/rear_body_up
function %C%/boxes_up
function last_ember:lab/s/fish_taunt
''', "it rears up for a blow of the whole body")
fn("k/cave_centipede/slam", '''
execute if score @s le.hut matches 20 run function %C%/slam_hit
execute if score @s le.hut matches 33.. run function %C%/down
''', "le.hus 7")
fn("k/cave_centipede/burrow", '''
scoreboard players set @s le.hus 8
scoreboard players set @s le.hut 0
scoreboard players set #c_amb@ 0
data merge entity @s {Invulnerable:1b}
function last_ember:lab/s/fish_dig
''', "back into the floor")
fn("k/cave_centipede/burrowing", '''
tp @s ~ ~-0.125 ~
execute at @s run function %C%/body
particle minecraft:block{block_state:"minecraft:coarse_dirt"} ~ ~0.3 ~ 0.6 0.1 0.6 0.05 6
execute if score @s le.hut matches 12.. run function %C%/burrowed
''', "le.hus 8")
fn("k/cave_centipede/burrowed", '''
scoreboard players set @s le.hus 2
scoreboard players set @s le.hut 0
scoreboard players set #c_cool@ 100
scoreboard players set #c_has@ 0
tag @a remove le.hhs
tp @s ~ 60.5 ~
function %C%/coil
''', "under for 5 s at least")
fn("k/cave_centipede/tick10", "function last_ember:contract/m/tick10", "every 10 ticks")
fn("k/cave_centipede/half", "function last_ember:lab/s/fish_taunt\n" + snd("scolopendromorph.combat_eruption_big", 2, 0.8), "half of its health: faster, shorter above the ground (#r2_centipede_hf)")
fn("k/cave_centipede/idle", "execute if score @s le.hus matches 6 run function last_ember:lab/fish/idle", "lab/idle")
fn("k/cave_centipede/dying", '''
execute if score @s le.lt matches 1 run function last_ember:lab/gen/cent_rear_back
execute if score @s le.lt matches 1 run kill @e[type=minecraft:marker,tag=le.hcp]
execute if score @s le.lt matches 1 if score #c_box@ matches 1 run function %C%/lie
function last_ember:lab/fish/dying
''', "le.ls 3 (lab/dying)")
fn("k/cave_centipede/gone", "function %C%/wipe\nfunction last_ember:lab/cent/kill_body", "contract/m/vanish: its body goes with it")

# ================================================================== 3. the maiden of the Black Lake
m = MAIDEN; mx1, mz1, mx2, mz2 = m["lake"]; sx1, sz1, sx2, sz2 = m["shore"]; ci = m["circle"]
UP, DN = 5130, 5030
fn("k/lake_maiden/spawn", SPAWN % "%M%" + '''
execute as @e[type=minecraft:drowned,tag=le.hmaid] run function %M%/fresh''', "the maiden in the lake (macro, gen/spawn_<id>)")
fn("k/lake_maiden/summon", DROWNED % ('"le.hmaid","le.hhead"', "Дева", 1.05, 0.2, 1, SKIN(("maiden_gown", "hunt_maiden"), False)), "the body: a real drowned without a weapon")
fn("k/lake_maiden/fresh", '''
scoreboard players set @s le.hus 1
scoreboard players set @s le.hut 0
scoreboard players set #m_vis@ 0
scoreboard players set #m_vial@ 0
scoreboard players set #m_ret@ 0
scoreboard players set #m_dawn@ 0
scoreboard players set #m_lit@ 0
scoreboard players set #lit_r2_maiden le.ct 0
execute store result entity @s Pos[1] double 0.01 run scoreboard players get #deepm@
''', "a new one, under water")
CRY = "playsound last_ember:sfx.mind.cry hostile @a[distance=..64] ~ ~ ~ %s %s"
fn("k/lake_maiden/warn", "\n".join("execute if score #warn le.ct matches %d run %s" % (t, CRY % (v, p)) for t, v, p in ((20, 2.6, 0.6), (15, 3, 0.55), (10, 3.2, 0.6), (5, 3.4, 0.55))) + "\n" +
   "\n".join("execute if score #warn le.ct matches %d run %s" % (t, snd("water_hag.vo_mumble_high", v, p)) for t, v, p in ((18, 2.4, 0.75), (12, 2.8, 0.7), (7, 3.2, 0.75), (2, 3.4, 0.7))) +
   "\nexecute if score #warn le.ct matches 1.. run particle minecraft:cloud ~ 53.3 ~ 5 0.2 3 0.005 14 force @a[distance=..64]", "the song out of the fog, every second (#warn le.ct = the seconds left)")
fn("k/lake_maiden/still", "function %M%/appear", "le.ls 1")
fn("k/lake_maiden/pre", '''
scoreboard players add @s le.hut 2
function %M%/light
execute if score #m_vis@ matches 0 if entity @s[tag=le.hvis] run function %M%/hide
execute if score #m_vis@ matches 1.. if entity @s[tag=!le.hvis] run function %M%/show
execute if score #m_vis@ matches 0 run function %M%/dark
execute if score #m_vis@ matches 1.. run function %M%/seen
execute at @s run function %M%/level
''', "every second tick (contract/r2/tick), as she at herself: all she does")
fn("k/lake_maiden/hurt", "execute if score #m_vial@ > #gt le.l run function %M%/holy_hurt", "she lost health")
fn("k/lake_maiden/holy_hurt", '''
function last_ember:contract/m/more {p:50}
execute if score #r2_maiden_rs le.ct matches 1.. if score #h le.ct matches ..%d run scoreboard players set #h le.ct %d
execute store result entity @s Health float 0.1 run scoreboard players get #h le.ct
scoreboard players operation @s le.chp = #h le.ct
''' % ((5000 + MAIDEN_HP,) * 2), "the holy vial works: hurt 1.5 times (never below the floor of the ritual)")
fn("k/lake_maiden/light", '''
tag @a[tag=le.hlh] remove le.hlh
execute as @a[%%PL%%,distance=..6] if function %%M%%/holds run tag @s add le.hlh
scoreboard players set #m_lit@ 0
execute if entity @a[tag=le.hlh] run scoreboard players set #m_lit@ 1
scoreboard players set #lit_r2_maiden le.ct 0
execute positioned %s run execute if entity @a[tag=le.hlh,distance=%s..] run scoreboard players set #lit_r2_maiden le.ct 1
execute if score #m_vis@ matches 1.. run scoreboard players remove #m_vis@ 2
execute if score #m_lit@ matches 1 run scoreboard players set #m_vis@ 40
execute if score #m_vial@ > #gt le.l if score #m_vis@ matches ..2 run scoreboard players set #m_vis@ 4
''' % (P([ci[0], ci[1], ci[2]]), n(m["r"] + 0.01)), "who within 6 holds a light (le.hlh); #lit_r2_maiden: one who does not stand in the circle; without light she is seen 2 s more; the vial: seen anyway")
out["k/lake_maiden/light"] = out["k/lake_maiden/light"].replace("run execute if entity", "if entity")
fn("k/lake_maiden/holds", '''
execute if items entity @s weapon.* #last_ember:hand_light run return 1
execute if entity @s[tag=le.carrier] if score #chapters le.alt matches 1.. run return 1
return 0
''', "as a player: 1 = a light in one of his hands, or he carries the Ember with its Light")
fn("k/lake_maiden/show", '''
tag @s add le.hvis
effect clear @s minecraft:invisibility
item replace entity @s armor.head with minecraft:stick[minecraft:item_model="last_ember:lab/maiden_gown"]
item replace entity @s armor.chest with minecraft:stick[minecraft:equippable={slot:"chest",asset_id:"last_ember:hunt_maiden"}]
item replace entity @s armor.legs with minecraft:stick[minecraft:equippable={slot:"legs",asset_id:"last_ember:hunt_maiden"}]
tag @s add le.hhead
playsound last_ember:creature.water_hag.breath_fast hostile @a[distance=..32] ~ ~ ~ 1.4 1
particle minecraft:falling_water ~ ~1.2 ~ 0.4 0.7 0.4 0 20
''', "she is seen")
fn("k/lake_maiden/hide", '''
tag @s remove le.hvis
tag @s remove le.hhead
scoreboard players set @s le.lfl 0
effect give @s minecraft:invisibility infinite 0 true
item replace entity @s armor.head with minecraft:air
item replace entity @s armor.chest with minecraft:air
item replace entity @s armor.legs with minecraft:air
''', "the dark takes her: nothing of her is left to see")
fn("k/lake_maiden/target", '''
tag @a remove le.htm
execute if score #r2_maiden_rs le.ct matches 0 run tag @p[%%PL%%,distance=..40] add le.htm
execute if score #r2_maiden_rs le.ct matches 1.. as @a[%%PL%%,distance=..40,sort=nearest] at @s positioned %s unless entity @s[distance=..%s] unless entity @a[tag=le.htm] run tag @s add le.htm
''' % (P(ci), n(m["r"] + 0.01)), "the nearest one (during the ritual: not who stands in the circle)")
fn("k/lake_maiden/dark", '''
scoreboard players operation #x@ = @s le.hut
scoreboard players operation #x@ %= #6@
execute if score #x@ matches 0 run function %M%/traces
scoreboard players operation #x@ = @s le.hut
scoreboard players operation #x@ %= #10@
execute if score #x@ matches 0 run function %M%/target
execute if score @s le.hus matches 2 run return run function %M%/retreat
execute unless entity @a[tag=le.htm] run return 0
execute if score @s le.lcd matches ..0 if entity @a[tag=le.htm,distance=..2.1] run return run function %M%/grab
execute unless entity @a[tag=le.htm,distance=..1.6] facing entity @p[tag=le.htm] feet rotated ~ 0 run function %M%/go13
''', "in the dark: to the nearest, a blow, back to the water")
fn("k/lake_maiden/traces", '''
execute positioned ~ 52 ~ if block ~ ~ ~ minecraft:water positioned ~ 52.95 ~ run particle minecraft:bubble_pop ~ ~ ~ 0.5 0 0.5 0.01 3 force @a[distance=..32]
execute positioned ~ 52 ~ if block ~ ~ ~ minecraft:water positioned ~ 52.95 ~ run particle minecraft:splash ~ ~ ~ 0.35 0 0.35 0 3 force @a[distance=..32]
execute positioned ~ 52 ~ unless block ~ ~ ~ minecraft:water positioned ~ 53.05 ~ run particle minecraft:splash ~ ~ ~ 0.2 0 0.2 0 4 force @a[distance=..32]
particle minecraft:falling_water ~ ~1.4 ~ 0.25 0.3 0.25 0 2 force @a[distance=..32]
''', "what is left of her in the dark: drops, rings on the water")
fn("k/lake_maiden/strike", STRIKE % "execute as @a[tag=le.hms,limit=1] at @s run function last_ember:contract/m/strike\nexecute as @a[tag=le.hms,limit=1] at @s run function last_ember:wound/murk" + "\ntag @a remove le.hms\n" + snd("water_hag.vo_attack_short", 1.6, 1.1) + "\n" + snd("water_hag.swoosh", 1), "8 and the murk to who has le.hms")
fn("k/lake_maiden/grab", '''
tag @a remove le.hms
tag @a[tag=le.htm] add le.hms
function %M%/strike
scoreboard players set @s le.lcd 30
execute if score #m_vis@ matches 1.. run return run scoreboard players set @s le.lcd 40
scoreboard players set @s le.hus 2
scoreboard players set @s le.hut 0
scoreboard players set #m_ret@ 120
execute if score #r2_maiden_hf le.ct matches 1 run scoreboard players set #m_ret@ 60
''', "a blow out of the dark, then back into the water for 6 s (3 from half health)")
near_pts = "\n".join("execute positioned %s ~ %s if entity @s[distance=..%d] run return run execute facing %s ~ %s rotated ~ 0 at @s run function %%M%%/go16" % (n(x + 0.5), n(z + 0.5), r_, n(x + 0.5), n(z + 0.5)) for r_ in (1, 200) for x, y, z in m["frm"][:1])
L0 = m["frm"][0]
fn("k/lake_maiden/retreat", '''
execute if score @s le.hut >= #m_ret@ run return run scoreboard players set @s le.hus 1
execute if score #m_vial@ > #gt le.l run return run scoreboard players set @s le.hus 1
execute facing %s ~ %s rotated ~ 0 run function %%M%%/go16
''' % (n(L0[0] + 0.5), n(L0[2] + 0.5)), "le.hus 2: into the lake and under")
fn("k/lake_maiden/seen", '''
scoreboard players operation #x@ = @s le.hut
scoreboard players operation #x@ %%= #10@
execute if score #x@ matches 0 run function %%M%%/target
execute if score #x@ matches 4 run particle minecraft:falling_water ~ ~1.2 ~ 0.3 0.6 0.3 0 3
execute if score #m_dawn@ matches 1.. run return run function %%M%%/retreat
execute if score @s le.hus matches 2 run scoreboard players set @s le.hus 1
execute if score #m_lit@ matches 1 run return run function %%M%%/to_light
execute unless entity @a[tag=le.htm] run return 0
execute if score #m_vial@ > #gt le.l if score @s le.lcd matches ..0 if entity @a[tag=le.htm,distance=..2.1] run return run function %%M%%/grab
execute unless entity @a[tag=le.htm,distance=..1.6] facing entity @p[tag=le.htm] feet rotated ~ 0 run function %%M%%/go8
''' % (), "seen: slower; in light - to the light")
fn("k/lake_maiden/to_light", '''
tag @a remove le.hms
execute if score #r2_maiden_rs le.ct matches 0 run tag @p[tag=le.hlh,distance=..2] add le.hms
execute if score #r2_maiden_rs le.ct matches 1.. as @a[tag=le.hlh,distance=..2] at @s positioned %s unless entity @s[distance=..%s] run tag @s add le.hms
execute if score @s le.lcd matches ..0 if entity @a[tag=le.hms] run return run function %%M%%/burned
execute if score #r2_maiden_rs le.ct matches 1.. positioned %s if entity @a[tag=le.hlh,distance=%s..] run return run execute as @s at @s facing entity @p[tag=le.hlh,distance=1.7..] feet rotated ~ 0 run function %%M%%/go8
execute unless entity @a[tag=le.hlh,distance=..1.7] facing entity @p[tag=le.hlh] feet rotated ~ 0 run function %%M%%/go8
''' % (P(ci), n(m["r"] + 0.01), P(ci), n(m["r"] + 0.01)), "to who holds the light; she strikes only when he is nearer than 2")
out["k/lake_maiden/to_light"] = out["k/lake_maiden/to_light"].replace("run return run execute as @s at @s facing", "at @s run return run execute facing")
fn("k/lake_maiden/burned", "function %M%/strike\nscoreboard players set @s le.lcd 40", "too near")
for nm, st in (("go13", "0.26"), ("go8", "0.156"), ("go16", "0.32")):
    way = lambda c, L: "\n".join("execute %srotated ~%s 0 if function %%M%%/try%s run return 1" % (c, a, nm[2:]) for a in L)      # round it on the side of the lake (north) first: on the other one the hill makes a pocket
    fn("k/lake_maiden/" + nm, "execute if score #m_stuck@ > #gt le.l run return 0\nrotate @s ~ 0\n" + way("", ("",)) + "\n" + way("if entity @s[y_rotation=-180..0] ", ("-40", "-80", "-105", "40", "80")) + "\n" + way("if entity @s[y_rotation=0..180] ", ("40", "80", "105", "-40", "-80")) + "\nscoreboard players operation #m_stuck@ = #gt le.l\nscoreboard players add #m_stuck@ 10\nreturn 0", "two ticks of her way (%s) where the caller looks, or round what is in the way; no way at all: she looks again half a second later" % st)
    fn("k/lake_maiden/try" + nm[2:], "tp @s ^ ^ ^%s ~ 0\nexecute at @s if function %%M%%/ok run return 1\ntp @s ~ ~ ~\nreturn 0" % st, "one direction: back again when she must not be there")
fn("k/lake_maiden/ok", "execute unless entity @s[%s] run return 0\n" % ("x=%d,y=40,z=%d,dx=%d,dy=30,dz=%s" % (mx1, mz1, mx2 - mx1, n(-191.6 - 0.75 - mz1))) + "execute positioned %s %s %s unless entity @s[distance=..31] run return 0\n" % tuple(m["lair"]) +      # the leash of T-020 (32) would put her back into the middle of the lake
   "\n".join("execute positioned %s ~ %s if entity @s[distance=..%s] run return 0" % (n(x), n(z), n(float(r_))) for x, z, r_ in m["keep"]) + '''
execute positioned ~ 52 ~ if block ~ ~ ~ minecraft:water run return 1
execute positioned ~ 52 ~ if block ~ ~ ~ #last_ember:blink_pass run return 0
execute positioned ~ 53 ~ unless block ~ ~ ~ #last_ember:blink_pass run return 0
execute positioned ~ 54 ~ unless block ~ ~ ~ #last_ember:blink_pass run return 0
return 1
''', "1 = she may be here: her water or 6 of the shore; not near the stone, the hidden bridge, the bonfire; not beyond her leash")
lev = lambda y: ("fn", "k/lake_maiden/level_%d" % round(y * 100))[1]
fn("k/lake_maiden/level", "execute if score @s le.hus matches 2 positioned ~ 52 ~ if block ~ ~ ~ minecraft:water positioned as @s run return run function %%M%%/level_%d\nexecute positioned ~ 52 ~ if block ~ ~ ~ minecraft:water positioned as @s run return run function %%M%%/level_%d\nfunction %%M%%/level_5300" % (DN, UP), "how high she is: the ground, the head over the water, or under it")
for y_ in (DN, UP, 5300):
    fn(lev(y_ / 100), "\n".join(("execute positioned ~ %s ~ if entity @s[distance=..0.005] run return 0" % n(y_ / 100), "execute positioned ~ %s ~ if entity @s[distance=..0.281] run return run tp @s ~ ~ ~" % n(y_ / 100), "execute positioned ~ %s ~ if entity @s[distance=..64] at @s run return run tp @s ~ ~0.28 ~" % n(y_ / 100 - 64), "tp @s ~ ~-0.28 ~")), "a step to that height (without her NBT)")
fn("k/lake_maiden/appear", '''
scoreboard players add @s le.hut 2
execute if score @s le.hut matches 2 run function %%M%%/show
execute if score @s le.hut matches 2 run tag @p[%%PL%%,distance=..48] add le.htm
execute if score @s le.hut matches 2 run %s
execute if score @s le.hut matches 20..60 if entity @a[tag=le.htm] facing entity @p[tag=le.htm] feet rotated ~ 0 run function %%M%%/go8
execute positioned ~ 52.95 ~ run particle minecraft:bubble_pop ~ ~ ~ 0.5 0 0.5 0.01 1 force @a[distance=..48]
execute at @s run function %%M%%/level
execute if score @s le.hut matches 62 run %s
execute if score @s le.hut matches 90.. run function %%M%%/awake
return 1
''' % (snd("water_hag.emerge", 1.6, 1.1), CRY % (2.4, 0.6)), "le.ls 1: a head over the water, it swims, it stops")
fn("k/lake_maiden/awake", '''
scoreboard players set @s le.ls 2
scoreboard players set @s le.lt 0
scoreboard players set @s le.hut 0
data merge entity @s {Invulnerable:0b}
execute store result score @s le.lhp run data get entity @s Health
function %M%/hide
''', "and she is gone from sight")
fn("k/lake_maiden/tick10", "function last_ember:contract/m/tick10", "every 10 ticks")
fn("k/lake_maiden/half", snd("water_hag.vo_taunt", 2, 1.1), "half of her health: she comes back sooner (#r2_maiden_hf)")
fn("k/lake_maiden/dawn", '''
scoreboard players add #m_dawn@ 1
scoreboard players set @s le.hus 2
scoreboard players set @s le.hut 0
scoreboard players set #m_ret@ 2000
scoreboard players set #m_vial@ 0
execute if score @s le.ls matches 1 run return 1
execute if score #m_dawn@ matches 8.. run return 1
execute store result score #y@ run data get entity @s Pos[1] 100
execute if score #y@ matches ..%d run return 1
return 0
''' % (DN + 20), "by day, every second: into the lake; 1 = under water")
fn("k/lake_maiden/idle", "execute if score #m_vis@ matches 1.. run return run %s\nexecute if score #r le.l matches 0..1 run %s\nexecute if score #r le.l matches 2 run %s" % (snd("water_hag.breath_slow", 1.2, 1.1), CRY % (1.8, 0.6), snd("water_hag.vo_mumble_high", 1.8, 0.75)), "lab/idle: the song is heard from where she is")
fn("k/lake_maiden/pain", snd("water_hag.vo_pain", 1.6, 1.2), "lab/pain")
fn("k/lake_maiden/dying", '''
execute if score @s le.lt matches 1 if entity @s[tag=!le.hvis] run function %%M%%/show
execute if score @s le.lt matches 1 run stopsound @a[distance=..64] hostile last_ember:sfx.mind.cry
execute if score @s le.lt matches 1 run %s
execute if score @s le.lt matches 12 run function last_ember:lab/lie
execute if score @s le.lt matches 12 run %s
execute if score @s le.lt matches 30..69 if block ~ ~0.2 ~ minecraft:water run tp @s ~ ~-0.06 ~
execute if score @s le.lt matches 30..69 unless block ~ ~0.2 ~ minecraft:water run tp @s ~ ~-0.025 ~
execute if score @s le.lt matches 70.. run function last_ember:lab/remove
''' % (snd("water_hag.vo_death_long", 1.8, 1.2), snd("water_hag.bodyfall", 1.2)), "le.ls 3 (lab/dying)")
fn("k/lake_maiden/vial", '''
execute unless score #r2_maiden_m le.ct matches 1 run return 0
execute store result score #m_vial@ run time query gametime
scoreboard players add #m_vial@ 400
''', "black_water/vial: a holy vial fell into the lake: for 20 s she is seen without light, does not dive, is hurt 1.5 times")

# ================================================================== r2: setup, props, the brood, Liv
fn("r2/setup", "\n".join("scoreboard objectives add %s %s" % o for o in (("le.hun", "dummy"), ("le.hus", "dummy"), ("le.hut", "dummy"), ("le.huh", "dummy"), ("le.hua", "minecraft.custom:minecraft.walk_one_cm"), ("le.hub", "minecraft.custom:minecraft.sprint_one_cm"),
   ("le.huc", "minecraft.custom:minecraft.jump"), ("le.hud", "minecraft.custom:minecraft.fall_one_cm"), ("le.huw", "dummy"), ("le.hug", "dummy"), ("le.liv", "dummy"), ("le.livwin", "dummy"))) + "\n" +
   "\n".join("scoreboard players set #%s@ %d" % (k, v) for k, v in (("100", 100), ("4", 4), ("5", 5), ("10", 10), ("20", 20), ("30", 30), ("floor", FL), ("deepm", DN))) + "\n" +
   "\n".join("execute unless score %s matches 0.. run scoreboard players set %s 0" % (s, s) for s in ("#liv le.ct", "#livg le.ct", "#livm le.ct", "#lit_r2_maiden le.ct", "#dc_g le.ct", "#dc_c le.ct", "#dc_m le.ct", "#dm_g le.ct", "#dm_c le.ct", "#dm_m le.ct", "#m_vial@", "#c_ci@")), "T-050: called from last_ember:load")

def quat(axis, deg):
    s, co = math.sin(math.radians(deg) / 2), math.cos(math.radians(deg) / 2); return {"x": [s, 0, 0, co], "y": [0, s, 0, co], "z": [0, 0, s, co]}[axis]
def disp(kind, site, x, y, z, yaw, what, q=(0, 0, 0, 1), s=(1, 1, 1), t=(0, 0, 0), extra="", tag=""):
    f = lambda v: "[" + ",".join("%sf" % n(round(float(a), 4)) if abs(a) > 5e-5 else "0f" for a in v) + "]"
    f4 = lambda v: "[" + ",".join("%.4ff" % a for a in v) + "]"
    return 'summon minecraft:%s_display %.2f %.2f %.2f {Tags:["le.cdh","le.cdh_%s"%s],Rotation:[%sf,0f],%s%s,transformation:{translation:%s,left_rotation:%s,scale:%s,right_rotation:[0f,0f,0f,1f]}}' % (kind, x, y, z, site, ',"%s"' % tag if tag else "", n(float(yaw)), what, extra, f4(t), f4(q), f(s))
def bstate(b):
    i, _, pr = b.partition("[")
    return 'block_state:{id:"%s"%s}' % (i, ",properties:{%s}" % ",".join('%s:"%s"' % tuple(p.split("=")) for p in pr.rstrip("]").split(",")) if pr else "")
def item(i, model=None): return 'item_display:"%s",item:{id:"minecraft:%s",count:1%s}' % ("none" if model else "fixed", "stick" if model else i.split(":")[1], ',components:{"minecraft:item_model":"last_ember:lab/%s"}' % model if model else "")
def slab(site, x, y, z, yaw, w_, h_, l_, b, dx=0.0, dz=0.0):
    return disp("block", site, x, y, z, yaw, bstate(b), s=(w_, h_, l_), t=(dx - w_ / 2, 0, dz - l_ / 2))
def prop(site, d):
    x, y, z = d["at"]; yaw = d.get("yaw", 0); k = d["k"]; L = []
    if k == "block":
        s = d["s"]
        if d.get("q") == "lie": L.append(disp("block", site, x, y, z, 25, bstate(d["b"]), q=quat("x", 90), s=s, t=(-s[0] / 2, s[2], -s[1] / 2)))
        else: L.append(disp("block", site, x, y, z, yaw, bstate(d["b"]), s=s, t=(-s[0] / 2, 0, -s[2] / 2)))
    elif k == "item": L.append(disp("item", site, x, y + 0.03, z, yaw, item(d["i"]), q=quat("x", 90), s=(d["s"],) * 3))
    elif k == "claw":
        for i in range(d["n"]): L.append(slab(site, x, y + 0.004, z, yaw + (i - 1.5) * 3, 0.055, 0.012, d["l"] * (1 - 0.13 * (i % 3)), "minecraft:black_concrete", dx=(i - (d["n"] - 1) / 2) * 0.17, dz=0.1 * (i % 2)))
    elif k in ("boot", "boot_full"): L.append(disp("item", site, x, y + 0.02, z, yaw, item("", k), q=quat("z", 84), s=(0.62,) * 3, t=(0, 0.13, 0)))
    elif k == "hole":
        r_ = d["r"]; L.append(disp("block", site, x, y + 0.004, z, 0, bstate("minecraft:black_concrete"), s=(r_ * 1.5, 0.01, r_ * 1.5), t=(-r_ * 0.75, 0, -r_ * 0.75))); L.append(disp("block", site, x, y + 0.005, z, 45, bstate("minecraft:black_concrete"), s=(r_ * 1.5, 0.01, r_ * 1.5), t=(-r_ * 0.75, 0, -r_ * 0.75)))
        for i in range(7):
            a = math.radians(i * 360 / 7 + 11); s = 0.2 + 0.09 * ((i * 5) % 3)
            L.append(disp("block", site, x + r_ * 1.05 * math.cos(a), y, z + r_ * 1.05 * math.sin(a), i * 47 % 360, bstate("minecraft:coarse_dirt" if i % 3 else "minecraft:gravel"), s=(s * 1.3, s * 0.6, s), t=(-s * 0.65, 0, -s / 2)))
    elif k == "furrow":
        for i in range(5):
            a = (i - 2) / 2; w_ = 0.42 - 0.05 * abs(i - 2)
            L.append(slab(site, x + a * d["l"] / 2 * math.cos(math.radians(yaw)), y + 0.004, z + 0.55 * a * a + a * d["l"] / 2 * math.sin(math.radians(yaw)), yaw + 90 + a * 22, w_, 0.012, d["l"] / 4.2, "minecraft:black_concrete"))
            L.append(slab(site, x + a * d["l"] / 2 * math.cos(math.radians(yaw)) + 0.33, y, z + 0.55 * a * a + a * d["l"] / 2 * math.sin(math.radians(yaw)) + 0.1, yaw + 70 + a * 22, 0.18, 0.1 + 0.03 * (i % 2), 0.4, "minecraft:coarse_dirt"))
    elif k == "cloth":
        for i, (dx, dz, w_, l_) in enumerate(((0, 0, 0.5, 0.75), (0.28, 0.2, 0.36, 0.5), (-0.24, 0.3, 0.3, 0.55))): L.append(slab(site, x + dx, y + 0.01 * (i + 1), z + dz, yaw + i * 24, w_, 0.02, l_, "minecraft:white_wool" if i != 1 else "minecraft:light_gray_wool"))
    elif k == "oar": L.append(disp("item", site, x, y + 0.75, z, yaw, item("minecraft:wooden_shovel"), q=quat("z", 200), s=(1.15,) * 3))
    return L
def props(site, table): return [l for k in sorted(table) for d in table[k] for l in prop(site, d)]
gp = {k: [dict(d, k="boot_full") if d["k"] == "boot" else d for d in v] for k, v in GHOUL_PROPS.items()}
SITES = {"g": ("r2_ghoul", props("g", gp), g["clues"]), "c": ("r2_centipede", props("c", CENT_PROPS), c["clues"])}
candles = []
for i in range(7):
    a = math.radians(90 + i * 360 / 7); px, pz = ci[0] + 0.5 + m["candles"] * math.cos(a), ci[2] + 0.5 + m["candles"] * math.sin(a); candles.append((px, pz))
SEVEN = 6
cand = [disp("block", "m", px, ci[1], pz, i * 50 % 360, bstate("minecraft:candle[candles=%d,lit=%s,waterlogged=false]" % (1 + i * 2 % 3 if i != SEVEN else 1, "false" if i == SEVEN else "true")), s=(1.25, 1.1 + 0.15 * (i % 3), 1.25), t=(-0.625, 0, -0.625), extra="" if i == SEVEN else ",brightness:{sky:4,block:13}", tag="le.cdh7" if i == SEVEN else "") for i, (px, pz) in enumerate(candles)]
SITES["m"] = ("r2_maiden", props("m", MAIDEN_PROPS) + cand, m["clues"])
S = ["execute if score #active le.ct matches 1.. run function %T%/deco_all", "execute if score #active le.ct matches 0 if score #dc_any le.ct matches 1 run function %T%/deco_all",
     "execute if score #r2_ghoul_s le.ct matches 2.. as @e[type=minecraft:husk,tag=le.brood_r2_ghoul] at @s run function %T%/brood_sec",
     "execute if score #r2_maiden_cu le.ct matches 1 run function %T%/liv_sec", "execute %s run function last_ember:contract/k/cave_centipede/orphan" % ALL4]
fn("r2/sec", "\n".join(S), "every second from contract/second")
D = ["scoreboard players set #dc_any le.ct 0"]
for s_, (cid, lst, cl) in SITES.items():
    mid_ = cl[len(cl) // 2]; ld = " ".join("if loaded %d %d %d" % tuple(p) for p in (cl[0], cl[-1])); st = "#%s_s le.ct" % cid
    want = "execute if score %s matches 2..4 positioned %s if entity @a[gamemode=!spectator,distance=..64] %s run function %%T%%/deco_%s" % (st, P(mid_), ld, s_)
    D += [want, "execute if score %s matches 2..4 run scoreboard players set #dc_any le.ct 1" % st]
    if s_ == "m": D += ["execute if score #r2_maiden_cu le.ct matches 1 if score #dc_m le.ct matches 1 positioned %s if entity @a[gamemode=!spectator,distance=..32] run return run scoreboard players set #dc_any le.ct 1" % P(ci)]
    D += ["execute unless score %s matches 2..4 if score #dc_%s le.ct matches 1 run scoreboard players set #dc_any le.ct 1" % (st, s_), "execute unless score %s matches 2..4 if score #dc_%s le.ct matches 1 %s run function %%T%%/clear_%s" % (st, s_, ld, s_)]
    fn("r2/clear_" + s_, "kill @e[type=#last_ember:displays,tag=le.cdh_%s]\nscoreboard players add #dm_%s le.ct 1\nexecute if score #dm_%s le.ct matches 5.. run scoreboard players set #dc_%s le.ct 0\nexecute if score #dc_%s le.ct matches 0 run scoreboard players set #dm_%s le.ct 0" % ((s_,) * 6), "the props of %s go: five seconds running, with its place loaded (the entities of a chunk come later than its blocks)" % cid)
    fn("r2/deco_" + s_, '''
execute store result score #dn le.ct if entity @e[type=#last_ember:displays,tag=le.cdh_%s]
execute if score #dn le.ct matches %d run scoreboard players set #dm_%s le.ct 0
execute unless score #dn le.ct matches %d run scoreboard players add #dm_%s le.ct 1
# new, or (for 3 s: the entities of a chunk load after its blocks) one is missing or twice there: all again
execute if score #dc_%s le.ct matches 0 run scoreboard players set #dm_%s le.ct 3
execute if score #dm_%s le.ct matches 3.. run function %%T%%/put_%s
''' % (s_, len(lst), s_, len(lst), s_, s_, s_, s_, s_) + ("function %T%/flames" if s_ == "m" else ""), "the props of %s: %d displays" % (cid, len(lst)))
    fn("r2/put_" + s_, "kill @e[type=#last_ember:displays,tag=le.cdh_%s]\nscoreboard players set #dc_%s le.ct 1\nscoreboard players set #dm_%s le.ct 0\n" % (s_, s_, s_) + "\n".join(lst), "the props of %s are put there" % cid)
fn("r2/deco_all", "\n".join(D), "the props of the trails: while the contract is taken and somebody is near")
fn("r2/flames", "\n".join("particle minecraft:small_flame %s 0.03 0.04 0.03 0 2 force @a[distance=..32]" % P([round(px, 2), ci[1] + 0.72, round(pz, 2)]) for i, (px, pz) in enumerate(candles) if i != SEVEN) + "\nexecute if score #r2_maiden_cu le.ct matches 1 run particle minecraft:small_flame %s 0.03 0.04 0.03 0 2 force @a[distance=..32]" % P([round(candles[SEVEN][0], 2), ci[1] + 0.72, round(candles[SEVEN][1], 2)]), "the flames of the candles (a display has none)")
fn("r2/brood_sec", '''
execute unless block ~ ~ ~ minecraft:water run return run scoreboard players set @s le.huw 0
scoreboard players add @s le.huw 1
execute if score @s le.huw matches 10.. run function last_ember:contract/m/vanish
''', "as one of the brood: 10 s in the water: gone (it would turn into a zombie)")
# ---- Liv
sh, va = m["liv_shore"], m["liv_vale"]
fn("r2/cured", '''
kill @e[type=minecraft:villager,tag=le.cured_r2_maiden]
stopsound @a[distance=..64] hostile last_ember:sfx.mind.cry
stopsound @a[distance=..64] hostile last_ember:creature.water_hag.vo_mumble_high
execute as @e[type=minecraft:block_display,tag=le.cdh7] run data modify entity @s block_state set value {id:"minecraft:candle",properties:{candles:"1",lit:"true",waterlogged:"false"}}
execute as @e[type=minecraft:block_display,tag=le.cdh7] run data modify entity @s brightness set value {sky:4,block:13}
execute positioned %s run playsound minecraft:item.flintandsteel.use block @a[distance=..32] ~ ~ ~ 1 1.2
scoreboard players set #liv le.ct 1
scoreboard players add #livg le.ct 1
function %%T%%/liv_put
function %%T%%/third
''' % P([round(candles[SEVEN][0], 2), ci[1], round(candles[SEVEN][1], 2)]), "on_cure of r2_maiden: the seventh candle burns, the song is over, Liv stands on the shore")
fn("r2/third", "tag @a[tag=le.cp_r2_maiden,tag=!le.holy3] add le.holy3", "who took part can carry three vials of holy water for good (who was away: when he is back)")
def liv(p): return ('summon minecraft:mannequin %s %s %s {Tags:["le.npc","le.keep","le.noelite","le.livnpc","le.livnew"],profile:{texture:"last_ember:entity/liv"},CustomName:{text:"Лив",color:"gold"},CustomNameVisible:1b,hide_description:1b,immovable:1b,Invulnerable:1b,Silent:1b,PersistenceRequired:1b,Rotation:[%s.0f,0f]}' % (n(p[0]), n(p[1]), n(p[2]), p[3]),
                    'summon minecraft:interaction %s %s %s {Tags:["le.cr2i","le.livnpc","le.livnew"],width:0.9f,height:2.0f,response:1b}' % (n(p[0]), n(p[1]), n(p[2])))
fn("r2/liv_put", "\n".join("execute if score #liv le.ct matches %d run %s" % (k, l) for k, p in ((1, sh), (2, va)) for l in liv(p)) + '''
scoreboard players operation @e[tag=le.livnew] le.liv = #livg le.ct
tag @e[tag=le.livnew] remove le.livnew
scoreboard players set #livm le.ct 0
''', "Liv at her place (#liv 1 the shore, 2 the valley), the current generation")
fn("r2/liv_sec", '''
function %%T%%/third
execute as @e[tag=le.livnpc] unless score @s le.liv = #livg le.ct run function last_ember:contract/r1/gone
execute if score #liv le.ct matches 1 positioned %s unless entity @a[gamemode=!spectator,distance=..32] run return run function %%T%%/liv_home
execute if score #liv le.ct matches 1 unless loaded %s run return 0
execute if score #liv le.ct matches 2 unless loaded %s run return 0
execute store result score #dn le.ct if entity @e[tag=le.livnpc]
execute if score #dn le.ct matches 2 run return run scoreboard players set #livm le.ct 0
scoreboard players add #livm le.ct 1
execute if score #livm le.ct matches 3.. run function %%T%%/liv_again
''' % (P(sh[:3]), P([math.floor(v) for v in sh[:3]]), P([math.floor(v) for v in va[:3]])), "every second after the cure: Liv is there exactly once; nobody within 32 of the shore: she has gone to the valley")
fn("r2/liv_again", "scoreboard players add #livg le.ct 1\nexecute as @e[tag=le.livnpc] run function last_ember:contract/r1/gone\nfunction %T%/liv_put", "she was missing (or twice there) for 3 s")
fn("r2/liv_home", '''
scoreboard players set #liv le.ct 2
scoreboard players add #livg le.ct 1
execute as @e[tag=le.livnpc] run function last_ember:contract/r1/gone
execute if loaded %s run function %%T%%/liv_put
''' % P([math.floor(v) for v in va[:3]]), "to the rotunda of the valley, by the Keeper")
fn("r2/click", '''
advancement revoke @s only last_ember:contract/r2_click
tag @s add le.clicker
scoreboard players set #ck le.ct 0
execute as @e[type=minecraft:interaction,tag=le.cr2i,distance=..8] if function last_ember:bonfire/is_mine run scoreboard players set #ck le.ct 1
execute as @e[type=minecraft:interaction,tag=le.cr2i,distance=..8] if function last_ember:bonfire/is_mine run data remove entity @s interaction
tag @s remove le.clicker
execute if score #ck le.ct matches 1 run function %T%/liv_talk
''', "advancement reward: a player right-clicked Liv")
fn("r2/liv_talk", '''
scoreboard players set @s le.livwin 3
execute unless entity @s[tag=le.cp_r2_maiden] run return run dialog show @s last_ember:contracts/liv_stranger
scoreboard players set @s le.livwin 2
execute if entity @s[tag=le.livgot] run return run dialog show @s last_ember:contracts/liv_again
scoreboard players set @s le.livwin 1
tag @s add le.livgot
execute at @s run function last_ember:give/loot {table:"last_ember:contract/cure_r2_maiden",need:3}
playsound minecraft:entity.item.pickup player @s ~ ~ ~ 0.8 1
dialog show @s last_ember:contracts/liv
''', "her windows: 1 the first time to who took part (with the gift, once), 2 later, 3 to a stranger")
fn("r2/reset", '''
execute as @e[tag=le.livnpc] run function last_ember:contract/r1/gone
scoreboard players set #liv le.ct 0
scoreboard players add #livg le.ct 1
tag @a remove le.holy3
tag @a remove le.livgot
scoreboard players reset @a le.livwin
''' + "\n".join("function %%T%%/clear_%s\nscoreboard players set #dc_%s le.ct 1\nscoreboard players set #dm_%s le.ct 0" % (s_, s_, s_) for s_ in SITES) + "\nscoreboard players set #dc_any le.ct 1", "TEST / admin: no Liv, no props, two vials again (the contracts themselves: contract/reset)")

def dump(p, o):
    p = os.path.join(DP, p); os.makedirs(os.path.dirname(p), exist_ok=True); json.dump(o, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
def window(name, lines): dump("dialog/contracts/%s.json" % name, {"type": "minecraft:notice", "title": tx("Лив", "gold"), "body": [{"type": "minecraft:plain_message", "contents": tx(l), "width": 300} for l in lines], "can_close_with_escape": True, "pause": False, "action": {"label": tx("Закрыть", "gray"), "width": 150}})
def main():
    window("liv", ["Там было темно, и я пела, чтобы он меня нашёл.", "Потом забыла, кого зову.", "Старик говорит, я теперь слышу воду, как он. Подставляй ладони: ты и третью донесёшь.", "И это возьми. Приданое. Мне оно уже ни к чему."])
    window("liv_again", ["Вода сегодня тихая. Я тоже."]); window("liv_stranger", ["Я тебя не помню. Это хорошо: я многих помню по голосу."])
    dump("advancement/contract/r2_click.json", {"criteria": {"click": {"trigger": "minecraft:player_interacted_with_entity", "conditions": {"entity": {"type": "minecraft:entity_properties", "entity": "this", "predicate": {"minecraft:entity_type": "minecraft:interaction", "minecraft:nbt": '{Tags:["le.cr2i"]}'}}}}}, "rewards": {"function": "last_ember:contract/r2/click"}})
    dump("advancement/contract/ghoul_hit.json", {"criteria": {"c": {"trigger": "minecraft:entity_hurt_player", "conditions": {"damage": {"source_entity": {"minecraft:nbt": '{Tags:["le.hghoul"]}'}}}}}, "rewards": {"function": "last_ember:contract/k/harbor_ghoul/hit"}})
    dump("advancement/contract/r2_struck.json", {"criteria": {"c": {"trigger": "minecraft:player_hurt_entity", "conditions": {"entity": {"type": "minecraft:entity_properties", "entity": "this", "predicate": {"minecraft:entity_type": ["minecraft:drowned", "minecraft:silverfish"]}}}}}, "rewards": {"function": "last_ember:contract/r2/struck"}})
    dump("advancement/lab/box_hit.json", {"criteria": {"c": {"trigger": "minecraft:player_hurt_entity", "conditions": {"entity": {"type": "minecraft:entity_properties", "entity": "this", "predicate": {"minecraft:entity_type": "minecraft:interaction"}}}}}, "rewards": {"function": "last_ember:lab/cent/struck"}})
    dump("predicate/contract/lit8.json", {"type": "minecraft:location_check", "predicate": {"light": {"light": {"min": 8}}}})
    dump("tags/item/hand_light.json", {"values": ["minecraft:" + i for i in LIGHTS]})
    dump("tags/block/near_wet.json", {"values": ["minecraft:water", "minecraft:lava"]}); dump("tags/block/near_water.json", {"values": ["#last_ember:blink_pass", "minecraft:water"]})
    for d in ("k/harbor_ghoul", "k/harbor_ghoul_w", "k/cave_centipede", "k/lake_maiden", "r2"): shutil.rmtree(os.path.join(FN, d), ignore_errors=True)
    for k, v in out.items():
        p = os.path.join(FN, k + ".mcfunction"); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w", encoding="utf-8").write(v)
    lines()
    print("hunt datapack: %d functions; props: %s" % (len(out), ", ".join("%s %d" % (v[0], len(v[1])) for v in SITES.values())))

def _all(names):
    reg = json.load(open(os.path.join(ROOT, "docs/reference/registries.json"), encoding="utf-8"))["minecraft:item"]["entries"]; r_ = [k.split(":")[1] for k in reg]
    return sorted(k for k in r_ if k in names or k.endswith(("_lantern", "_froglight")) and k != "sea_lantern" or k.endswith("copper_lantern"))
LIGHTS = _all(["torch", "soul_torch", "copper_torch", "redstone_torch", "lantern", "sea_lantern", "jack_o_lantern", "glowstone", "shroomlight", "end_rod", "beacon", "campfire", "soul_campfire", "lava_bucket", "magma_block", "glow_lichen", "glow_berries", "conduit"])

def lines():
    def q(p): return ",".join(str(v) for v in p)
    T1 = "Мой брат пошёл в Гавань за отцовским сундуком и обещал вернуться к утру. Я нашла его на пирсе. То, что оставили. Утопленники мёртвых не едят, я выросла у моря, я знаю. А это ест. Днём его не видно, ночью ходит под досками. Пока у меня горел фонарь, оно держалось за сваи и ждало."
    T2 = "Мы собирали грибы в нижнем зале, втроём, в мягких сапогах. Гуннар сел переобуться и притопнул, чтобы нога вошла. Пол под ним открылся. Мы стояли в трёх шагах и не дышали. Оно прошло между нами, я мог его потрогать. Глаз у него нет. Оно ждёт, когда кто-нибудь ещё притопнет."
    T3 = "Жених моей дочери уплыл через чёрное озеро и не вернулся. В ночь, на которую назначили свадьбу, Лив взяла свечу и пошла его встречать. Обещала ждать у воды в полночь. Свеча до сих пор горит на камне посреди озера. А на берегу по ночам поют, и кто идёт на голос, того больше не видят. Не рубите сразу. Посветите ей."
    C1 = [("Бочка с рыбой опрокинута. Рыбу не тронули.", "slime"), ("Борозды на камнях. Кого-то тащили к воде, и он цеплялся.", "scratch"), ("Сапог. Не пустой.", "blood"), ("Мокрые следы выходят на пирс. Обратных нет.", "track"), ("Доски изодраны снизу. Там, куда достаёт свет с маяка, они целые.", "scratch")]
    C2 = [("Раздавленный фонарь. Рядом сапог без пары.", "track"), ("Ходы в полу. Земля в них ещё осыпается.", "track"), ("Борозда огибает двоих, кто стоял на месте. Третий бежал.", "blood"), ("Пол вздрагивает, когда переступаешь. Замрёшь — и он замирает.", "scratch")]
    C3 = [("Следы босых ног. Вышли из воды и ушли в воду.", "track"), ("Лоскут белого подола на камне. Соли на нём нет: он из озера.", "fur"), ("Семь огарков кругом. Один ни разу не зажигали.", "bone"), ("Разбитая лодка. На весле лента, такие дарят жениху.", "fur")]
    L = ["# T-050 (generated by tools/build/hunt_dp.py from tools/build/hunt_plan.py: do not edit; the texts are HQ T-050, 3-5)",
         'item r2_ribbon minecraft:stick "Лента Лив" "Она вышила её к свадьбе. В полночь у воды, где причалила его лодка." home=%s of=r2_maiden model=last_ember:lab/ribbon' % q(m["ribbon"]),
         'contract r2_ghoul region=r2 board=r0 slot=4 monster=harbor_ghoul lair=%s spawn=night warn=15 rise=1 duo=1 coop=guard guard=husk:2 guard_at=near title="Тот, кто под сваями" giver="Ида, вязальщица сетей" text="%s"' % (q(g["lair"]), T1)]
    L += ['clue r2_ghoul %d %s "%s" p=%s' % (i, P(p), t, k) for i, (p, (t, k)) in enumerate(zip(g["clues"], C1), 1)]
    L += ['contract r2_centipede region=r2 board=r0 slot=5 monster=cave_centipede lair=%s spawn=lair duo=1 coop=bait wipe=last_ember:contract/k/cave_centipede/wipe title="Не топай" giver="Фритьоф, грибник" text="%s"' % (q(c["lair"]), T2)]
    L += ['clue r2_centipede %d %s "%s" p=%s' % (i, P(p), t, k) for i, (p, (t, k)) in enumerate(zip(c["clues"], C2), 1)]
    L += ['contract r2_maiden region=r2 health=%d board=r0 slot=6 monster=lake_maiden lair=%s from=%s spawn=night warn=20 rise=2 duo=1 coop=ritual_hold give_m=r2_ribbon title="Песня из тумана" giver="Сигне, мать Лив" text="%s"' % (MAIDEN_HP, q(m["lair"]), ";".join(q(p) for p in m["frm"]), T3)]
    L += ['clue r2_maiden %d %s "%s" p=%s%s' % (i, P(p), t, k, " deaf=le.el7" if i == 1 else "") for i, (p, (t, k)) in enumerate(zip(m["clues"], C3), 1)]
    L += ["ritual r2_maiden %s r=%d item=r2_ribbon time=midnight secs=40 hold=12 holy=1 lit=1 pron=f human=\"Лив\" on_cure=last_ember:contract/r2/cured" % (P(ci), m["r"])]
    p = os.path.join(ROOT, "contracts/contracts.txt"); keep = [l for l in open(p, encoding="utf-8").read().rstrip("\n").split("\n") if not l.startswith(("# T-050 (generated", "item r2_", "contract r2_", "clue r2_", "ritual r2_"))]
    open(p, "w", encoding="utf-8").write("\n".join(keep + L) + "\n")
if __name__ == "__main__": main()
