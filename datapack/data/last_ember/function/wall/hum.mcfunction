# T-056: as/at a passenger every 30 ticks: the winch, the chains, the wind that grows with the height (#y)
playsound minecraft:block.wooden_trapdoor.open block @s ~ ~2 ~ 0.5 0.5
playsound minecraft:block.chain.step block @s ~ ~3 ~ 1 0.6
execute if score #y le.wl matches 1050000..1299999 run playsound minecraft:entity.breeze.idle_air ambient @s ~ ~4 ~ 0.25 0.5
execute if score #y le.wl matches 1300000..1599999 run playsound minecraft:entity.breeze.idle_air ambient @s ~ ~4 ~ 0.45 0.5
execute if score #y le.wl matches 1600000..1899999 run playsound minecraft:entity.breeze.idle_air ambient @s ~ ~4 ~ 0.7 0.55
execute if score #y le.wl matches 1900000.. run playsound minecraft:entity.breeze.idle_air ambient @s ~ ~4 ~ 1 0.6
