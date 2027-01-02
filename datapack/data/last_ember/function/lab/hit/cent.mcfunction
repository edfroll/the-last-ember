# a hit by the scolopendra: the claws (its own melee attack) poison — wound/venom; the blow of the body (lab/cent/slam_hit, tag le.noven) does not
advancement revoke @s only last_ember:lab/hit_cent
execute if entity @s[tag=le.noven] run return 0
# T-055: the bite of the one of the contract of R2 only prolongs it
scoreboard players set #vh le.wven 0
execute on attacker if entity @s[tag=le.hcent] run scoreboard players set #vh le.wven 1
execute if score #vh le.wven matches 1 run return run function last_ember:wound/venom_hold
function last_ember:wound/venom
