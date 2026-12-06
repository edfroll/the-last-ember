# generated: the twin braziers of r1_leshy is done together (-1: done until it is rearmed)
scoreboard players set #r1_leshy_braziers_ta le.ct -1
scoreboard players set #r1_leshy_braziers_tb le.ct -1
execute in minecraft:overworld positioned -302 90 -25 run playsound minecraft:block.respawn_anchor.charge block @a[distance=..32] ~ ~ ~ 1.2 0.7
execute as @e[tag=le.ct_r1_leshy,tag=le.cmain,limit=1] at @s run function last_ember:contract/m/weaken {t:400}
tellraw @a[tag=le.cp_r1_leshy] {"text": "Огонь с двух сторон — кора трескается!", "color": "gold"}
execute as @a[gamemode=!spectator,gamemode=!creative] at @s in minecraft:overworld positioned -302 90 -25 if entity @s[distance=..32] run tellraw @s {"text": "Огонь с двух сторон — кора трескается!", "color": "gold"}
schedule function last_ember:contract/gen/twin_rearm_r1_leshy_braziers 20s replace
