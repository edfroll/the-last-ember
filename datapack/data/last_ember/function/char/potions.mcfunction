# every tick while a healer is in the game: his fresh potions fly further
execute as @e[type=minecraft:splash_potion,tag=!le.ar] run function last_ember:char/potion_new
execute as @e[type=minecraft:lingering_potion,tag=!le.ar] run function last_ember:char/potion_new
