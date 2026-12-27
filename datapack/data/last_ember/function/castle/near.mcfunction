# every 5 ticks while somebody is at the castle (castle/loop), in the overworld: the carriers of the seal, the players (trigger, rock, the pass), the
# eyes, the ambush, the king
execute store result score #gt le.cas run time query gametime
tag @a remove le.sealh
execute as @a[gamemode=!spectator,gamemode=!creative] if items entity @s container.* *[minecraft:custom_data~{le_citem:"seal"}] run tag @s add le.sealh
execute as @a[gamemode=!spectator,gamemode=!creative,tag=!le.sealh] if items entity @s weapon.offhand *[minecraft:custom_data~{le_citem:"seal"}] run tag @s add le.sealh
# the pass is lost after 5 s outside the rock and the trigger (in any game mode, also far from the castle; offline time does not count)
execute as @a[tag=le.cpass] at @s run function last_ember:castle/pass_tick
execute if score #faded le.cas matches 0 as @a[x=330,y=40,z=-130,dx=250,dy=280,dz=260,gamemode=!spectator,gamemode=!creative,tag=!le.cwake,tag=!le.cfly] at @s run function last_ember:castle/player
execute if entity @a[tag=le.cwake] run schedule function last_ember:castle/tick 1t replace
execute if entity @a[tag=le.cfly] run schedule function last_ember:castle/tick 1t replace
function last_ember:castle/eyes
execute if score #amb le.cas matches 0 run function last_ember:castle/ambush_try
# T-029: the castle: the waking of the king, the fight's tick
function last_ember:castle/kg/loop5
