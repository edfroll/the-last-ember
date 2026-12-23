# T-045: advancement reward: a player right-clicked the bowl of the lighthouse: 3 dried kelp blocks in the hand, between 12000 and 23000
advancement revoke @s only last_ember:harbor/bowl
execute if score #lit le.hb matches 1 run return 0
execute store result score #day le.hb run time query time
scoreboard players operation #t le.hb = #day le.hb
scoreboard players operation #t le.hb %= #24000 le.hb
scoreboard players operation #day le.hb /= #24000 le.hb
execute unless score #t le.hb matches 12000..22999 run return run title @s actionbar {"text":"Огонь нужен ночи.","color":"gold"}
execute store result score #q le.hb run data get entity @s SelectedItem.count
execute unless items entity @s weapon.mainhand minecraft:dried_kelp_block run scoreboard players set #q le.hb 0
execute unless score #q le.hb matches 3.. run return run title @s actionbar {"text":"Три тюка на ночь.","color":"gold"}
item modify entity @s weapon.mainhand {"type":"minecraft:set_count","count":-3,"add":true}
function last_ember:harbor/gen/light_on
