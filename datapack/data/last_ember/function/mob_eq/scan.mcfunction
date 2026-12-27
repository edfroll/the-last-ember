# T-001b: every 10 ticks, newly seen geared mobs get metal-gear drop chances zeroed (no metal source from mobs).
schedule function last_ember:mob_eq/scan 10t replace
execute as @e[type=#last_ember:geared,tag=!le.eq_done] run function last_ember:mob_eq/fix
# T-014: new mobs that can become elites get their one roll here too
execute as @e[type=#last_ember:elite_types,tag=!le.rolled,limit=40] at @s run function last_ember:elite/roll
# (#last_ember:cube_mobs, one selector a type, T-053)
execute as @e[type=minecraft:slime,tag=le.elite] run function last_ember:elite/check_cube
execute as @e[type=minecraft:magma_cube,tag=le.elite] run function last_ember:elite/check_cube
# T-029: at most 20 monsters in castle_halls (new ones beyond are removed)
execute if score #near le.cas matches 1 in minecraft:overworld run function last_ember:castle/kg/cap
# T-033: the miners' helmets and pickaxes, at most 10 vanilla monsters in the workings of the Iron Ore Mines
execute if score #near le.mn matches 1.. in minecraft:overworld run function last_ember:mines/gen/scan
# the places of Р2 (T-053: only while somebody is in the region)
execute if score #r2 le.reg matches 1 in minecraft:overworld run function last_ember:mob_eq/r2
