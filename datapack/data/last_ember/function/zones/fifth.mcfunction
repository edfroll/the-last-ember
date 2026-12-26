# every 5 ticks: the zones and the traps of every player, explosives near zones are defused; every 20 ticks the no_spawn zones
# (falling-block restore dropped: 26.3 falling blocks are not reliably selectable, see T-004 report)
schedule function last_ember:zones/fifth 5t replace
execute as @a[tag=le.slot1,gamemode=!creative,gamemode=!spectator] at @s run function last_ember:zones/run with storage last_ember:zt s1
execute as @a[tag=le.slot2,gamemode=!creative,gamemode=!spectator] at @s run function last_ember:zones/run with storage last_ember:zt s2
execute as @a[tag=le.slot3,gamemode=!creative,gamemode=!spectator] at @s run function last_ember:zones/run with storage last_ember:zt s3
execute as @a[tag=!le.slot1,tag=!le.slot2,tag=!le.slot3,gamemode=!creative,gamemode=!spectator] at @s run function last_ember:zones/run with storage last_ember:zt s0
# (T-040: a selector by a tag of types asks every entity of the world, 0.13 ms a tick; by one type it is 20 times cheaper)
execute as @e[type=minecraft:tnt] at @s run function last_ember:zones/explosive
execute as @e[type=minecraft:tnt_minecart] at @s run function last_ember:zones/explosive
execute if score #fly le.z matches 0 if entity @e[type=minecraft:ender_pearl,limit=1] run function last_ember:zones/thrown
execute if score #fly le.z matches 0 if entity @e[type=minecraft:end_crystal,limit=1] run function last_ember:zones/thrown
scoreboard players add #t20 le.z 1
execute if score #t20 le.z matches 4.. run function last_ember:zones/nospawn
