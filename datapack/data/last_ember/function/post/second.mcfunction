# T-056: every second, from region/r3_second, while somebody is in the cells 117..129 x 113..116 (the plain before the Wall, the Post, both faces of the Wall): the Post and the Gates only when a living player is in their six cells
scoreboard players set #in le.pst 0
execute if entity @a[scores={le.pcx=118..120,le.pcz=114..115}] if entity @e[type=minecraft:player,gamemode=!spectator,x=-640,y=-64,z=-896,dx=191,dy=2000,dz=127] run scoreboard players set #in le.pst 1
execute if score #in le.pst matches 1 run function last_ember:post/place
execute if predicate last_ember:grove/night as @e[type=minecraft:player,gamemode=!spectator,scores={le.pcx=117..129,le.pcz=113..115}] at @s if dimension minecraft:overworld run function last_ember:wall/whisper
function last_ember:post/gen/ents_mound
function last_ember:wall/gen/claws
