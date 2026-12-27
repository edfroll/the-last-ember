# generated: one tick of pt_spores
scoreboard players set #any le.tr 1
scoreboard players add #pt_spores_t le.tr 1
execute if score #pt_spores_t le.tr matches 1 in minecraft:overworld positioned 233 101 -69 run playsound minecraft:block.fire.extinguish block @a[distance=..20] ~ ~ ~ 1.2 0.5
execute if score #pt_spores_t le.tr matches 5 in minecraft:overworld run summon minecraft:area_effect_cloud 230.5 101.2 -71.5 {Radius:5f,RadiusPerTick:0.0f,RadiusOnUse:0.0f,Duration:160,WaitTime:0,ReapplicationDelay:20,custom_particle:{type:"minecraft:happy_villager"},potion_contents:{custom_color:3398744,custom_effects:[{id:"minecraft:poison",amplifier:0,duration:120,show_particles:0b}]}}
execute if score #pt_spores_t le.tr matches 5 in minecraft:overworld run summon minecraft:area_effect_cloud 229.5 103.2 -66.5 {Radius:5f,RadiusPerTick:0.0f,RadiusOnUse:0.0f,Duration:160,WaitTime:0,ReapplicationDelay:20,custom_particle:{type:"minecraft:happy_villager"},potion_contents:{custom_color:3398744,custom_effects:[{id:"minecraft:poison",amplifier:0,duration:120,show_particles:0b}]}}
execute if score #pt_spores_t le.tr matches 5 in minecraft:overworld run summon minecraft:area_effect_cloud 237.5 103.2 -68.5 {Radius:5f,RadiusPerTick:0.0f,RadiusOnUse:0.0f,Duration:160,WaitTime:0,ReapplicationDelay:20,custom_particle:{type:"minecraft:happy_villager"},potion_contents:{custom_color:3398744,custom_effects:[{id:"minecraft:poison",amplifier:0,duration:120,show_particles:0b}]}}
execute if score #pt_spores_t le.tr matches 170.. run scoreboard players set #pt_spores_st le.tr 0
