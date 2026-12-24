# as a monster of a contract (from lab/body, every tick): 1 = the lab body skips this tick
# T-050: the monsters of R2 live their own way
execute if entity @s[tag=le.hcent] if score #t2 le.ct matches 0 run function last_ember:contract/r2/tick
execute if entity @s[tag=le.hcent] if score #t2 le.ct matches 1 run function last_ember:contract/r2/odd
execute if entity @s[tag=le.hcent] run return 1
scoreboard players set #hurt le.ct 0
return run function last_ember:contract/gen/mt
