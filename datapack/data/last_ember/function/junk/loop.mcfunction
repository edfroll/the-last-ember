# T-038: every 10 ticks: the head of the dealer, the chime of the pendants (only while a player is within 48 of the oak or of the first
# pendant); every second (junk/second) the dealer, the junk and the pendants
scoreboard players set #run le.jnk 1
schedule function last_ember:junk/loop 10t replace
execute in minecraft:overworld run function last_ember:junk/gen/near
execute if score #near le.jnk matches 0 run return 0
execute in minecraft:overworld run function last_ember:junk/gen/look
execute in minecraft:overworld as @a[gamemode=!spectator] at @s if entity @e[type=minecraft:item_display,tag=le.jpend,distance=..6] run function last_ember:junk/chime
scoreboard players add #t le.jnk 1
execute if score #t le.jnk matches 2.. in minecraft:overworld run function last_ember:junk/second
