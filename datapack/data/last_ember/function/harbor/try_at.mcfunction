# T-045: macro a, d: 1 = a drowned rose there
$execute rotated $(a) 0 positioned ^ ^ ^$(d) positioned ~ 61.2 ~ align xz positioned ~0.5 ~ ~0.5 run summon minecraft:marker ~ ~ ~ {Tags:["le.hbspot"]}
execute as @e[type=minecraft:marker,tag=le.hbspot,limit=1] at @s if function last_ember:harbor/gen/spot run return run function last_ember:harbor/gen/rise
return fail
