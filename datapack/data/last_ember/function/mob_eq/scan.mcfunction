# T-001b: every 10 ticks, newly seen geared mobs get metal-gear drop chances zeroed (no metal source from mobs).
execute as @e[type=#last_ember:geared,tag=!le.eq_done] run function last_ember:mob_eq/fix
# T-014: new mobs that can become elites get their one roll here too
execute as @e[type=#last_ember:elite_types,tag=!le.rolled,limit=40] at @s run function last_ember:elite/roll
execute as @e[type=#last_ember:cube_mobs,tag=le.elite] run function last_ember:elite/check_cube
schedule function last_ember:mob_eq/scan 10t replace
# T-029: at most 20 monsters in castle_halls (new ones beyond are removed)
execute in minecraft:overworld run function last_ember:castle/kg/cap
# T-033: the miners' helmets and pickaxes, at most 10 vanilla monsters in the workings of the Iron Ore Mines
execute in minecraft:overworld run function last_ember:mines/gen/scan
# T-044: at most 12 silverfish in the mine under the gorge
execute in minecraft:overworld run function last_ember:eyrie/gen/scan
# T-043: at most 12 monsters in the Poison Caves (new ones beyond are removed)
execute if score #r2 le.reg matches 1 in minecraft:overworld run function last_ember:black_water/gen/cap
# T-045: at most 15 drowned in the Rotting Harbor, no new ones while the lighthouse burns
execute in minecraft:overworld run function last_ember:harbor/gen/scan
# T-051: at most 8 monsters in the Tower of Thorns
execute if score #r2 le.reg matches 1 in minecraft:overworld run function last_ember:thorns/gen/scan
