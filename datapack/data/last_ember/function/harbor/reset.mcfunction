# T-045: ADMIN: the Harbor as new: the chains, the four, the anchor, the relic (the key free again only through altar/reset {chapter:2}), the
# lighthouse out, the entities anew. Blocks that players broke in the town stay broken
data modify storage last_ember:keys k.anchor_drowned.got set value 0b
kill @e[type=minecraft:drowned,tag=le.hba]
kill @e[type=minecraft:drowned,tag=le.hbd]
function last_ember:harbor/new
scoreboard players reset * le.hbgift
scoreboard players reset * le.hbr
