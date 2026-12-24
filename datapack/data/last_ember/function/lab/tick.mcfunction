# every tick: the lab samples and the wounded players; every second the loose parts are cleaned up
execute store result score #gt le.l run time query gametime
# (T-040: one selector a type: by the tag of types every entity of the world is asked)
execute as @e[type=minecraft:zombie,tag=le.lab_body] at @s run function last_ember:lab/body
execute as @e[type=minecraft:wolf,tag=le.lab_body] at @s run function last_ember:lab/body
execute as @e[type=minecraft:slime,tag=le.lab_body] at @s run function last_ember:lab/body
execute as @e[type=minecraft:husk,tag=le.lab_body] at @s run function last_ember:lab/body
execute as @e[type=minecraft:silverfish,tag=le.lab_body] at @s run function last_ember:lab/body
# T-050: the ghoul of the Harbor and the maiden of the Black Lake
execute as @e[type=minecraft:drowned,tag=le.lab_body] at @s run function last_ember:lab/body
# the carrier hit through a segment stays marked for one tick: the oils (potion/oil_hit, an advancement reward) find it
execute if score #chitv le.l matches 1 run tag @e[tag=le.chitv] remove le.chitv
scoreboard players set #chitv le.l 0
execute as @e[type=minecraft:interaction,tag=le.cbox] if data entity @s attack run function last_ember:lab/cent/box_hit
execute as @a[tag=le.wound] at @s run function last_ember:wound/tick
scoreboard players add #sec le.l 1
execute if score #sec le.l matches 20.. run function last_ember:lab/second
schedule function last_ember:lab/tick 1t replace
