# T-056: the boards glide down, 9 ticks
execute as @e[type=minecraft:block_display,tag=le.wlfx] run data merge entity @s {start_interpolation:0,interpolation_duration:9,transformation:{left_rotation:[0.0f,0.0f,0.45f,0.893f],translation:[0f,-1.9f,-0.6f]}}
