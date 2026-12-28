# T-047: as the keeper asleep: a living player was in the hall for a second, or hit him: 20 + 120 for each in the hall (one at least; T-055), + 500
execute unless score #st le.is matches 0 run return 0
execute store result score #n le.is run function last_ember:isle/gen/hall_count
execute if score #n le.is matches ..0 run scoreboard players set #n le.is 1
scoreboard players operation #max le.is = #n le.is
scoreboard players operation #max le.is *= #120 le.is
scoreboard players add #max le.is 20
scoreboard players operation #hh le.is = #max le.is
scoreboard players operation #hh le.is /= #2 le.is
scoreboard players add #hh le.is 500
scoreboard players add #max le.is 500
execute store result storage last_ember:isle hp.max int 1 run scoreboard players get #max le.is
execute store result storage last_ember:isle hp.hp int 1 run scoreboard players get #max le.is
function last_ember:treasury/set_hp with storage last_ember:isle hp
function last_ember:isle/boss_lone
function last_ember:isle/gen/home
data merge entity @s {NoAI:0b,Silent:0b,CustomNameVisible:1b}
scoreboard players set #st le.is 1
execute store result storage last_ember:isle boss int 1 run scoreboard players get #st le.is
scoreboard players add #fight le.is 1
scoreboard players set #half le.is 0
scoreboard players set #die le.is -1
scoreboard players set #empty le.is 0
scoreboard players set #mb le.is 0
function last_ember:isle/gen/say {t:"Он ждал не вас."}
function last_ember:isle/gen/sound {s:"minecraft:entity.elder_guardian.curse",p:0.6}
schedule function last_ember:isle/boss_tick 1t replace
