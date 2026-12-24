# the floor of pt_scree falls
execute in minecraft:overworld positioned 30 87 -224 run playsound minecraft:entity.generic.explode block @a[distance=..20] ~ ~ ~ 0.8 0.6
execute in minecraft:overworld run summon minecraft:falling_block 30.5 87.5 -224.5 {BlockState:"minecraft:coarse_dirt",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block 30.5 87.5 -223.5 {BlockState:"minecraft:coarse_dirt",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block 30.5 87.5 -222.5 {BlockState:"minecraft:coarse_dirt",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block 31.5 87.5 -224.5 {BlockState:"minecraft:coarse_dirt",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block 31.5 87.5 -223.5 {BlockState:"minecraft:coarse_dirt",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block 31.5 87.5 -222.5 {BlockState:"minecraft:coarse_dirt",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run fill 30 87 -225 31 87 -223 minecraft:air replace minecraft:coarse_dirt
