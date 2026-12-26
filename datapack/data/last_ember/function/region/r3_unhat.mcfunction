# T-054: once a second from region/r3_second, also while nobody is in Р3: a mob with our hat that has left Р3 (south of the axis z -870) loses it
execute as @e[type=#last_ember:r3_sunburn,tag=le.r3hat] unless entity @s[x=-1600,y=-64,z=-1600,dx=3199,dy=2000,dz=729] run function last_ember:region/r3_hat_off
