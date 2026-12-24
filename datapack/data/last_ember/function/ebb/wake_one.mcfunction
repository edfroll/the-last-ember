# T-049: as a resting member: up (the sleepers get up), an ordinary hostile raider
data merge entity @s {NoAI:0b}
ride @s[tag=le.eb_sleep] dismount
tag @s remove le.ebr
tag @s add le.eba
