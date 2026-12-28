# T-057: as a player at his place, away from any warmth: the cold of this second. Water 100 whatever he wears; powder snow 40 without a piece of leather;
# under the open sky 10, 5 more while it snows, 2 less for every piece of leather; under a roof nothing
execute if predicate last_ember:cold/in_water run scoreboard players add @s le.cold 100
execute if predicate last_ember:cold/in_water run return run execute if score @s le.cold matches 2401.. run scoreboard players set @s le.cold 2400
scoreboard players set #a le.cold 0
scoreboard players set #l le.cold 0
execute if items entity @s armor.head #minecraft:freeze_immune_wearables run scoreboard players add #l le.cold 2
execute if items entity @s armor.chest #minecraft:freeze_immune_wearables run scoreboard players add #l le.cold 2
execute if items entity @s armor.legs #minecraft:freeze_immune_wearables run scoreboard players add #l le.cold 2
execute if items entity @s armor.feet #minecraft:freeze_immune_wearables run scoreboard players add #l le.cold 2
# the open sky = his feet are less than 1 under the height of motion_blocking_no_leaves in his column (a spruce is no roof, a half slab under his feet no cellar)
execute positioned over motion_blocking_no_leaves positioned ~ ~500 ~ if entity @s[distance=..500.99] run scoreboard players set #a le.cold 10
execute if score #a le.cold matches 10 if score #snow le.cold matches 1 run scoreboard players set #a le.cold 15
execute if score #a le.cold matches 1.. run scoreboard players operation #a le.cold -= #l le.cold
execute if score #a le.cold matches ..-1 run scoreboard players set #a le.cold 0
execute if score #l le.cold matches 0 if block ~ ~ ~ minecraft:powder_snow run scoreboard players set #a le.cold 40
scoreboard players operation @s le.cold += #a le.cold
execute if score @s le.cold matches 2401.. run scoreboard players set @s le.cold 2400
