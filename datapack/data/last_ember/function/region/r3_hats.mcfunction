# T-054: the undead of the White Silence do not burn in the sun (the day timeline of 26.3 sets monsters_burn over the biome, so the biome cannot do
# it): the hat of T-031, an invisible stick in the head slot. Only new ones (no tag le.r3hat), only after the roll of the elites (le.rolled: the
# helmet of an elite goes on an empty head only); a head that is taken protects by itself. South of the axis z -870 our hat comes off
execute as @e[type=#last_ember:r3_sunburn,tag=le.rolled,tag=!le.r3hat] if entity @s[x=-1600,y=-64,z=-1600,dx=3199,dy=2000,dz=729] run function last_ember:region/r3_hat_on
execute as @e[type=#last_ember:r3_sunburn,tag=le.r3hat] unless entity @s[x=-1600,y=-64,z=-1600,dx=3199,dy=2000,dz=729] run function last_ember:region/r3_hat_off
