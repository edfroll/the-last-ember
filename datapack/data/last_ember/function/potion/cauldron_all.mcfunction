# every 4 ticks: all cauldrons over burning bonfires (interactions with the tag le.pot), and the healers' Amulets
# (#pot le.e = there is a cauldron: looked for once a second by char/slow and set by bonfire/cauldron_put_m, T-053)
execute if score #pot le.e matches 1 as @e[type=minecraft:interaction,tag=le.pot] at @s run function last_ember:potion/cauldron
execute as @a[tag=le.class.healer,gamemode=!spectator] at @s run function last_ember:potion/amulet
