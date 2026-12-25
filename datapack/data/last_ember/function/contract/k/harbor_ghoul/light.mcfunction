# generated (tools/build/hunt_dp.py): #g_lit: the lighthouse burns, or it stands in the light of a lamp (block light 8 and more; at night)
scoreboard players set #g_lit le.hun 0
execute if score #lit le.hb matches 1 run scoreboard players set #g_lit le.hun 1
execute if score @s le.hus matches 4 if predicate last_ember:contract/lit8 run scoreboard players set #g_lit le.hun 1
