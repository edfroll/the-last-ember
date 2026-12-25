# generated (tools/build/hunt_dp.py): it hits whom it flies into, once a leap
scoreboard players set #g_hit le.hun 1
tag @s add le.lme
execute positioned ~ ~1 ~ as @a[gamemode=!spectator,gamemode=!creative,distance=..1.9] at @s run function last_ember:contract/m/strike
tag @s remove le.lme
