# generated (tools/build/hunt_dp.py): on_cure of r2_maiden: the seventh candle burns, the song is over, Liv stands on the shore
kill @e[type=minecraft:villager,tag=le.cured_r2_maiden]
stopsound @a[distance=..64] hostile last_ember:sfx.mind.cry
stopsound @a[distance=..64] hostile last_ember:creature.water_hag.vo_mumble_high
execute as @e[type=minecraft:block_display,tag=le.cdh7] run data modify entity @s block_state set value {id:"minecraft:candle",properties:{candles:"1",lit:"true",waterlogged:"false"}}
execute as @e[type=minecraft:block_display,tag=le.cdh7] run data modify entity @s brightness set value {sky:4,block:13}
execute positioned -934.47 53 -191.88 run playsound minecraft:item.flintandsteel.use block @a[distance=..32] ~ ~ ~ 1 1.2
scoreboard players set #liv le.ct 1
scoreboard players add #livg le.ct 1
function last_ember:contract/r2/liv_put
function last_ember:contract/r2/third
