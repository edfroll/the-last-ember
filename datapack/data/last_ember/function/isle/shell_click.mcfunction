# T-047: advancement reward: a player right-clicked the shell on the throne
advancement revoke @s only last_ember:isle/shell
execute if score #key le.is matches 1 run return 0
execute unless score #st le.is matches 2 run return run title @s actionbar {"text":"Он ещё здесь.","color":"gray","italic":true}
execute if data storage last_ember:keys k.shell_sea_gods{got:1b} run return 0
# once per world: the key system of T-013 (got = 1b: the Call leads here no longer)
scoreboard players set #key le.is 1
function last_ember:altar/gen/item_shell_sea_gods with storage last_ember:keys k.shell_sea_gods
data modify storage last_ember:keys k.shell_sea_gods.got set value 1b
kill @e[type=#last_ember:isle_ents,tag=le.ise_shell]
execute at @s run playsound minecraft:block.conduit.activate player @a[distance=..24] ~ ~ ~ 1.4 0.8
