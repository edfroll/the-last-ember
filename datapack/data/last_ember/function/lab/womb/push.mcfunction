# as the womb: Motion toward the nearest player, macro f = blocks per tick along the ground, y = up
$execute at @s facing entity @p[gamemode=!spectator,gamemode=!creative] feet rotated ~ 0 positioned ^ ^ ^$(f) run summon minecraft:marker ~ ~ ~ {Tags:["le.lvec"]}
function last_ember:lab/vec_motion
$data modify entity @s Motion[1] set value $(y)d
