# T-044: ADMIN: the eyrie as new: the bowl empty (the key free again only through altar/reset {chapter:2}), the grate shut, the entities and
# the carts again. The infested stone and the ore that were dug stay dug
scoreboard players set #dr le.ey 0
scoreboard players set #dt le.ey 0
data modify storage last_ember:keys k.drop_source.got set value 0b
function last_ember:eyrie/ph_leave
scoreboard players set #grate le.ey 0
scoreboard players add #gen_npc le.ey 1
scoreboard players add #gen_grate le.ey 1
scoreboard players add #gen_picks le.ey 1
scoreboard players set #c1 le.ey 0
scoreboard players set #c2 le.ey 0
