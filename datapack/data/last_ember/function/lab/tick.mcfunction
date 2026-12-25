# every tick: the lab samples and the wounded players; every second the loose parts are cleaned up
execute store result score #gt le.l run time query gametime
# T-050: the monsters of R2 live every second tick
scoreboard players operation #t2 le.ct = #gt le.l
scoreboard players operation #t2 le.ct %= #2 le.l
# (T-040: one selector a type: by the tag of types every entity of the world is asked)
execute as @e[type=minecraft:zombie,tag=le.lab_body] at @s run function last_ember:lab/body
execute as @e[type=minecraft:wolf,tag=le.lab_body] at @s run function last_ember:lab/body
execute as @e[type=minecraft:slime,tag=le.lab_body] at @s run function last_ember:lab/body
execute as @e[type=minecraft:husk,tag=le.lab_body] at @s run function last_ember:lab/body
execute as @e[type=minecraft:silverfish,tag=le.lab_body] at @s run function last_ember:lab/body
# T-050: the ghoul of the Harbor and the maiden of the Black Lake
execute if score #t2 le.ct matches 0 as @e[type=minecraft:drowned,tag=le.lab_body] at @s run function last_ember:contract/r2/tick
execute if score #t2 le.ct matches 1 as @e[type=minecraft:drowned,tag=le.hodd] at @s run function last_ember:contract/r2/odd
# the carrier hit through a segment stays marked for one tick: the oils (potion/oil_hit, an advancement reward) find it
execute if score #chitv le.l matches 1 run tag @e[tag=le.chitv] remove le.chitv
scoreboard players set #chitv le.l 0
execute if entity @e[type=minecraft:silverfish,tag=le.cent,tag=!le.hcent,limit=1] as @e[type=minecraft:interaction,tag=le.cbox,tag=!le.hbox] if data entity @s attack run function last_ember:lab/cent/box_hit
# T-050: the hit boxes of the scolopendra of the contract are asked only after a punch (advancement lab/box_hit)
execute if score #boxhit le.l matches 1 run function last_ember:lab/cent/boxes
execute as @a[tag=le.wound] at @s run function last_ember:wound/tick
scoreboard players add #sec le.l 1
execute if score #sec le.l matches 20.. run function last_ember:lab/second
schedule function last_ember:lab/tick 1t replace
