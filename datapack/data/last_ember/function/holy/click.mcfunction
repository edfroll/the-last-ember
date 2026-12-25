# T-042: a player clicked the font (advancement holy/font): an empty bottle in a hand starts the filling (3 s, holy/fill), unless the font
# sleeps (the faded vale by day), he has two vials already (bag, hands, ender chest) or he had one less than 5 minutes ago
advancement revoke @s only last_ember:holy/font
execute if score @s le.hlf matches 1.. run return 0
execute if score #dry le.hl matches 1 unless predicate last_ember:night run return run function last_ember:holy/no {t:"Вода молчит. Она просыпается ночью."}
execute unless items entity @s weapon.* minecraft:glass_bottle run return 0
function last_ember:holy/count
# (T-050: who took part in the cure of r2_maiden carries three)
execute if score #n le.hl matches 3.. run return run function last_ember:holy/no {t:"Купель даёт только то, что можно унести."}
execute if score #n le.hl matches 2.. unless entity @s[tag=le.holy3] run return run function last_ember:holy/no {t:"Купель даёт только то, что можно унести."}
execute if score @s le.hlc > #gt le.e run return run function last_ember:holy/no {t:"Вода ещё не поднялась."}
scoreboard players set @s le.hlf 1
playsound minecraft:item.bottle.fill player @a[distance=..12] ~ ~ ~ 0.6 0.7
schedule function last_ember:holy/fill 5t replace
