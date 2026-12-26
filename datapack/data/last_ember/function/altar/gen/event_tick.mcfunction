# generated: every tick while #evn le.alt is 1 (altar/tick), the events that run (ev >= 0); none runs any more: #evn 0 (T-053)
scoreboard players set #evn le.alt 0
scoreboard players set #ev le.alt -1
execute store result score #ev le.alt run data get storage last_ember:altars a.weepers.ev
execute if score #ev le.alt matches 0.. run scoreboard players set #evn le.alt 1
execute if score #ev le.alt matches 0.. in minecraft:overworld positioned -420 111 -180 run function last_ember:altar/gen/ev_weepers
scoreboard players set #ev le.alt -1
execute store result score #ev le.alt run data get storage last_ember:altars a.chalice.ev
execute if score #ev le.alt matches 0.. run scoreboard players set #evn le.alt 1
execute if score #ev le.alt matches 0.. in minecraft:overworld positioned -958 109 -191 run function last_ember:altar/gen/ev_chalice
