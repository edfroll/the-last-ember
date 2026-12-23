# T-047: as/at the keeper awake
execute store result score #hp le.is run data get entity @s Health
execute if score #hp le.is matches ..500 run return run function last_ember:isle/boss_die
execute if score #half le.is matches 0 if score #hp le.is <= #hh le.is run function last_ember:isle/boss_half
execute if score #half le.is matches 1 anchored eyes run particle minecraft:flame ^ ^ ^1.15 0.05 0.05 0.05 0.002 2 force @a[distance=..48]
function last_ember:isle/gen/leash
