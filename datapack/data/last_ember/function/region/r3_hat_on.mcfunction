# T-054: as a new undead mob in Р3 (tag le.r3hat: seen here)
tag @s add le.r3hat
data modify entity @s Fire set value 0s
execute if items entity @s armor.head * run return 0
item replace entity @s armor.head with minecraft:stick[minecraft:item_model="last_ember:heather_none",minecraft:custom_data={le_hat:1b}]
data modify entity @s drop_chances.head set value 0.0f
