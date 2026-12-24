# T-047: as/at the keeper awake, every 5 ticks (reading his health and a particle seen from afar are the dear part of the fight)
execute store result score #hp le.is run data get entity @s Health
execute if score #hp le.is matches ..500 run return run function last_ember:isle/boss_die
execute if score #half le.is matches 0 if score #hp le.is <= #hh le.is run function last_ember:isle/boss_half
function last_ember:isle/gen/leash
execute if score #half le.is matches 0 run return 0
execute store success score #gl le.is if score #gl le.is matches 0
execute if score #gl le.is matches 1 anchored eyes run particle minecraft:flame ^ ^ ^1.15 0.08 0.08 0.08 0.002 6 force @a[distance=..48]
