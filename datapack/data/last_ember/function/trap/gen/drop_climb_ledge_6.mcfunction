# the floor of climb_ledge_6 falls
execute in minecraft:overworld positioned -1104 112 -94 run playsound minecraft:entity.generic.explode block @a[distance=..20] ~ ~ ~ 0.8 0.6
execute in minecraft:overworld run summon minecraft:falling_block -1105.5 112.5 -95.5 {BlockState:"minecraft:cracked_stone_bricks",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block -1105.5 112.5 -94.5 {BlockState:"minecraft:cracked_stone_bricks",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block -1105.5 112.5 -93.5 {BlockState:"minecraft:cracked_stone_bricks",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block -1105.5 112.5 -92.5 {BlockState:"minecraft:cracked_stone_bricks",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block -1104.5 112.5 -95.5 {BlockState:"minecraft:cracked_stone_bricks",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block -1104.5 112.5 -94.5 {BlockState:"minecraft:cracked_stone_bricks",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block -1104.5 112.5 -93.5 {BlockState:"minecraft:cracked_stone_bricks",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block -1104.5 112.5 -92.5 {BlockState:"minecraft:cracked_stone_bricks",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block -1103.5 112.5 -95.5 {BlockState:"minecraft:cracked_stone_bricks",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block -1103.5 112.5 -94.5 {BlockState:"minecraft:cracked_stone_bricks",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block -1103.5 112.5 -93.5 {BlockState:"minecraft:cracked_stone_bricks",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run summon minecraft:falling_block -1103.5 112.5 -92.5 {BlockState:"minecraft:cracked_stone_bricks",Time:1,DropItem:0b,CancelDrop:1b,HurtEntities:0b,Tags:["le.trap_fb"]}
execute in minecraft:overworld run fill -1105 112 -95 -1103 112 -92 minecraft:air replace minecraft:cracked_stone_bricks
