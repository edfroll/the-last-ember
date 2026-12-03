# T-036: as a resting member: up (the sleepers get up), an ordinary hostile raider
data merge entity @s {NoAI:0b}
ride @s[tag=le.bd_sleep] dismount
tag @s remove le.bdr
tag @s add le.bda
