# generated (tools/build/hunt_dp.py): to who holds the light; she strikes only when he is nearer than 2
tag @a remove le.hms
execute if score #r2_maiden_rs le.ct matches 0 run tag @p[tag=le.hlh,distance=..2] add le.hms
execute if score #r2_maiden_rs le.ct matches 1.. as @a[tag=le.hlh,distance=..2] at @s positioned -937 53 -194 unless entity @s[distance=..3.01] run tag @s add le.hms
execute if score @s le.lcd matches ..0 if entity @a[tag=le.hms] run return run function last_ember:contract/k/lake_maiden/burned
execute if score #r2_maiden_rs le.ct matches 1.. positioned -937 53 -194 if entity @a[tag=le.hlh,distance=3.01..] at @s run return run execute facing entity @p[tag=le.hlh,distance=1.7..] feet rotated ~ 0 run function last_ember:contract/k/lake_maiden/go8
execute unless entity @a[tag=le.hlh,distance=..1.7] facing entity @p[tag=le.hlh] feet rotated ~ 0 run function last_ember:contract/k/lake_maiden/go8
