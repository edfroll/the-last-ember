# T-042: a player drank the holy water (advancement holy/drunk): 4 of health and 20 s without poison and withering, an ashborn 2 and 10 s
advancement revoke @s only last_ember:holy/drunk
execute if entity @s[tag=!le.race.ashborn] run function last_ember:holy/remedy {ticks:400}
execute if entity @s[tag=!le.race.ashborn] run effect give @s minecraft:instant_health 1 0 true
execute if entity @s[tag=le.race.ashborn] run function last_ember:holy/remedy {ticks:200}
# a heart and no more: the cloud gives half of the instant health (the vanilla rule of a cloud), one time, to who stands in its middle
execute if entity @s[tag=le.race.ashborn] at @s run summon minecraft:area_effect_cloud ~ ~ ~ {Radius:0.5f,RadiusOnUse:0f,RadiusPerTick:0f,Duration:6,WaitTime:0,ReapplicationDelay:100,custom_particle:{type:"minecraft:block",block_state:"minecraft:air"},potion_contents:{custom_effects:[{id:"minecraft:instant_health",amplifier:0b,duration:1}]}}
execute at @s run particle minecraft:splash ~ ~1 ~ 0.3 0.5 0.3 0.1 20
execute at @s run particle minecraft:end_rod ~ ~1 ~ 0.3 0.6 0.3 0.02 6
execute at @s run playsound minecraft:block.amethyst_block.chime player @a[distance=..12] ~ ~ ~ 0.8 1.4
