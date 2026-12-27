# generated: one tick of ws_smoke
scoreboard players set #any le.tr 1
scoreboard players add #ws_smoke_t le.tr 1
execute if score #ws_smoke_t le.tr matches 1 in minecraft:overworld positioned -803 71 126 run playsound minecraft:block.fire.extinguish block @a[distance=..20] ~ ~ ~ 1.2 0.5
execute if score #ws_smoke_t le.tr matches 5 in minecraft:overworld run summon minecraft:area_effect_cloud -802.5 73.2 126.5 {Radius:5.91f,RadiusPerTick:0.0f,RadiusOnUse:0.0f,Duration:160,WaitTime:0,ReapplicationDelay:20,custom_particle:{type:"minecraft:happy_villager"},potion_contents:{custom_color:3398744,custom_effects:[{id:"minecraft:poison",amplifier:0,duration:120,show_particles:0b}]}}
execute if score #ws_smoke_t le.tr matches 170.. run scoreboard players set #ws_smoke_st le.tr 0
