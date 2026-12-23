# T-046: once a second while a living player is in Р2 (tag r2/second), in the overworld
execute store success score #near le.chl if entity @a[x=-1010,y=76,z=-240,dx=110,dy=110,dz=110]
execute if score #near le.chl matches 0 run return 0
execute unless function last_ember:chalice/gen/loaded run return run scoreboard players set #lm le.chl 0
function last_ember:chalice/gen/labels
function last_ember:chalice/gen/ped_ids
function last_ember:chalice/gen/jet
function last_ember:chalice/gen/drip
execute unless data storage last_ember:altars a.chalice{ev:-1} run return 0
function last_ember:chalice/gen/sync
function last_ember:chalice/gen/count
