# T-056: at the last flight: it breaks
playsound minecraft:entity.zombie.break_wooden_door block @a[distance=..40] ~ ~ ~ 1 0.6
playsound last_ember:sfx.trap.branch_crack block @a[distance=..40] ~ ~ ~ 1.4 0.6
playsound minecraft:block.chain.break block @a[distance=..40] ~ ~ ~ 1 0.6
particle minecraft:block{block_state:{id:"minecraft:spruce_planks"}} ~ ~ ~ 0.6 1.4 0.4 0 60
particle minecraft:cloud ~ ~-1.8 ~ 0.9 0.1 0.6 0.02 14
