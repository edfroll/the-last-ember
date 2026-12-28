# T-056: the Gates of the Wall (Р3), called from last_ember:load. Blocks: tools/build/wall_build.py (offline); the generated part: function/wall/gen/*
# (tools/build/wall_dp.py: the scores are explained there), structure/wall/*.nbt, structure/gates/wall_gates_*.nbt. It has no cycle of its own: post/second
# and post/quick call it while a living player is near. A ride never outlives a restart: the cage stands where it was going, whoever sat in it is put
# at that station when he comes back
scoreboard objectives add le.wl dummy
scoreboard objectives add le.wls dummy
scoreboard objectives add le.wld dummy
scoreboard objectives add le.wlg dummy
scoreboard objectives add le.wlt dummy
scoreboard objectives add le.wlw dummy
scoreboard objectives add le.wlq dummy
scoreboard players set #15 le.wl 15
scoreboard players set #30 le.wl 30
scoreboard players set #3 le.wl 3
scoreboard players set #2 le.wl 2
scoreboard players set #ride le.wl 0
scoreboard players set #t le.wl 0
scoreboard players set #tt le.wl 0
scoreboard players add #n le.wl 0
scoreboard players add #gen le.wl 1
execute unless score #lift le.wl matches 0..1 store result score #lift le.wl run data get storage last_ember:wall lift
execute unless score #cage le.wl matches 0..1 store result score #cage le.wl run data get storage last_ember:wall cage
execute unless score #torn le.wl matches 0..1 store result score #torn le.wl run data get storage last_ember:wall torn
schedule clear last_ember:wall/tick
