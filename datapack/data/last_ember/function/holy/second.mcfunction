# T-042: once a second while somebody is in Р2: the bath in the lake of the vale (not the font, not the brooks, not the faded lake)
execute as @a[scores={le.hld=1..}] run scoreboard players set @s le.hlq 0
scoreboard players set @a[scores={le.hld=1..}] le.hld 0
scoreboard players add @a[gamemode=!spectator] le.hlq 1
scoreboard players set @a[scores={le.hlq=11..}] le.hlq 10
execute if score #dry le.hl matches 1 run scoreboard players set @a[scores={le.hlw=1..}] le.hlw 0
execute if score #dry le.hl matches 0 as @a[scores={le.pcx=112..115,le.pcz=124..128}] at @s run function last_ember:holy/gen/in_lake
execute as @a[scores={le.hlr=1..}] unless score @s le.hlw matches 1.. run function last_ember:holy/bath_end
execute as @a[scores={le.hlr=1..,le.hlq=..9}] run function last_ember:holy/bath_end
execute as @a[scores={le.hlw=1..}] at @s run function last_ember:holy/bath
