# T-047: the keeper is dead for ever: light, the line, the experience, the trophies (the absent are paid when they are back: isle/second), the ways
scoreboard players set #st le.is 2
scoreboard players set #die le.is -1
scoreboard players set #dark le.is 0
execute store result storage last_ember:isle boss int 1 run scoreboard players get #st le.is
scoreboard players operation #won le.is = #fight le.is
execute as @e[type=minecraft:guardian,tag=le.is_x] run function last_ember:isle/vanish
function last_ember:isle/gen/lights
function last_ember:isle/gen/doors
function last_ember:isle/gen/say {t:"Море отпустило."}
function last_ember:isle/gen/sound {s:"minecraft:block.conduit.activate",p:0.6}
function last_ember:isle/gen/xp
execute as @a[tag=le.isp,gamemode=!spectator] if score @s le.isf = #won le.is at @s run function last_ember:isle/pay
