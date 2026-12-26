scoreboard players set #sec le.ct 0
execute store result score #online le.ct if entity @a[gamemode=!spectator,gamemode=!creative]
function last_ember:contract/gen/bp
# T-053: #peace 1 = the peaceful difficulty (the number of the difficulty is 0): the monsters of the contracts wait
scoreboard players set #peace le.ct 0
execute if score #active le.ct matches 1.. unless function last_ember:contract/diff run scoreboard players set #peace le.ct 1
function last_ember:contract/gen/sec
function last_ember:contract/r1/gen/sec
# T-050: the props of the trails of R2, the brood, Liv, the third vial
function last_ember:contract/r2/sec
# the blood trail of a dragged player: seen by the others who crouch (rangers standing too)
execute if score #active le.ct matches 1.. as @e[type=minecraft:marker,tag=le.ctrail] at @s run particle minecraft:dust{color:[0.6,0.02,0.02],scale:1.2} ~ ~0.1 ~ 0.3 0.05 0.3 0 5 force @a[distance=..20,tag=!le.dragged,predicate=last_ember:sneaking]
execute if score #active le.ct matches 1.. as @e[type=minecraft:marker,tag=le.ctrail] at @s run particle minecraft:dust{color:[0.6,0.02,0.02],scale:1.2} ~ ~0.1 ~ 0.3 0.05 0.3 0 5 force @a[distance=..20,tag=!le.dragged,tag=le.class.ranger]
