# generated: as the monster of r1_wolf: the curse is lifted, it becomes a man
scoreboard players set #r1_wolf_cu le.ct 1
scoreboard players set #r1_wolf_rs le.ct 0
scoreboard players set #r1_wolf_m le.ct 2
execute as @a[gamemode=!spectator,gamemode=!creative,distance=..24] run function last_ember:contract/gen/part_r1_wolf
particle minecraft:flash{color:[1.0,0.9,0.7,1.0]} ~ ~1 ~ 0 0 0 0 1 force
particle minecraft:end_rod ~ ~1 ~ 0.6 1 0.6 0.05 60 force
playsound minecraft:block.beacon.power_select hostile @a[distance=..32] ~ ~ ~ 1.2 0.7
summon minecraft:villager ~ ~ ~ {Tags:["le.npc","le.noelite","le.cured","le.cured_r1_wolf"],NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,Silent:1b,CustomNameVisible:1b,CustomName:{"text": "Ивар, сын мельника", "color": "white"},VillagerData:{level:1,profession:"minecraft:none",type:"minecraft:plains"}}
function last_ember:contract/m/vanish
tellraw @a[tag=le.cp_r1_wolf] {"text": "Проклятие снято.", "color": "gold"}
function last_ember:contract/r1/gen/wolf_cured
function last_ember:contract/gen/done_r1_wolf
