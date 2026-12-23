# T-045: advancement reward: a player right-clicked the relic on the anchor
advancement revoke @s only last_ember:harbor/relic
execute if score #key le.hb matches 1 run return 0
scoreboard players operation #n le.hb = #c1 le.hb
scoreboard players operation #n le.hb += #c2 le.hb
scoreboard players operation #n le.hb += #c3 le.hb
scoreboard players operation #n le.hb += #c4 le.hb
execute if score #n le.hb matches 4 run return run title @s actionbar {"text":"Держат цепи. Четыре.","color":"gray"}
execute if score #n le.hb matches 3 run return run title @s actionbar {"text":"Держат цепи. Три.","color":"gray"}
execute if score #n le.hb matches 2 run return run title @s actionbar {"text":"Держат цепи. Две.","color":"gray"}
execute if score #n le.hb matches 1 run return run title @s actionbar {"text":"Держат цепи. Одна.","color":"gray"}
execute if data storage last_ember:keys k.anchor_drowned{got:1b} run return 0
# once per world: the key system of T-013 (got = 1b: the Call leads here no longer)
scoreboard players set #key le.hb 1
function last_ember:altar/gen/item_anchor_drowned with storage last_ember:keys k.anchor_drowned
data modify storage last_ember:keys k.anchor_drowned.got set value 1b
kill @e[type=#last_ember:harbor_ents,tag=le.hbe_relic]
execute at @s run playsound minecraft:block.conduit.activate player @a[distance=..24] ~ ~ ~ 1.4 0.8
