# as a player: #n le.hl = the vials he has: the bag, the hands, what he holds on the cursor (clear ... 0 counts them all), the ender chest;
# a bundle with vials counts as one at least
execute store result score #n le.hl run clear @s minecraft:potion[minecraft:custom_data~{le_holy:1b}] 0
execute store result score #m le.hl if items entity @s enderchest.* minecraft:potion[minecraft:custom_data~{le_holy:1b}]
scoreboard players operation #n le.hl += #m le.hl
execute store result score #m le.hl if items entity @s container.* *[minecraft:bundle_contents~{items:{contains:[{predicates:{"minecraft:custom_data":{le_holy:1b}}}]}}]
scoreboard players operation #n le.hl += #m le.hl
execute store result score #m le.hl if items entity @s enderchest.* *[minecraft:bundle_contents~{items:{contains:[{predicates:{"minecraft:custom_data":{le_holy:1b}}}]}}]
scoreboard players operation #n le.hl += #m le.hl
