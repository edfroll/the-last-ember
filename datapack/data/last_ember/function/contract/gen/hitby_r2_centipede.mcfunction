# generated: as the player who hurt the monster of r2_centipede: a participant, the last hitter
tag @s add le.catk
scoreboard players set #atk le.ct 1
function last_ember:contract/gen/part_r2_centipede
data modify storage last_ember:contracts c.r2_centipede.last set from entity @s UUID
function last_ember:contract/k/cave_centipede/hitby
