# at the mob: #full = 1 when there are too many elites: 8 in the world, 2 within 48 blocks of any player who is within 48 blocks of this mob
# (T-032: the elite spiders of the thicket, le.sp_el, do not count; T-033: nor Bran, le.mn_bran; T-043: nor the four of the Poison Caves, le.bw_el)
scoreboard players set #full le.el 0
execute store result score #wc le.el if entity @e[tag=le.elite,tag=!le.sp_el,tag=!le.mn_bran,tag=!le.bw_el]
execute if score #wc le.el >= #elimit_w le.el run scoreboard players set #full le.el 1
execute as @a[distance=..48] at @s run function last_ember:elite/limit_player
