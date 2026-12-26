# T-054: as a new undead mob in Р3 (tag le.r3hat: seen here). Writing the NBT of a mob is the dear part, so: the fire is put out only when there is one,
# and the hat does not fall as loot because of the curse of vanishing, not because of drop_chances
tag @s add le.r3hat
execute if predicate last_ember:contract/on_fire run data modify entity @s Fire set value 0s
execute if items entity @s armor.head * run return 0
item replace entity @s armor.head with minecraft:stick[minecraft:item_model="last_ember:heather_none",minecraft:custom_data={le_hat:1b},minecraft:enchantments={"minecraft:vanishing_curse":1},minecraft:enchantment_glint_override=false]
