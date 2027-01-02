# T-055: once a second (biomes/safe_sweep) while tiles of a chapter wait (#bpend le.bio), and when a chapter fades: every player asks for those round
# him (tools/gen_biomes.py: biomes/gen/p/<cell>)
execute unless score #bpend le.bio matches 1.. run return 0
scoreboard players set #lx le.bio -1
execute as @a at @s if dimension minecraft:overworld run function last_ember:biomes/player
