# T-049: every 5 ticks, the band resting: now and then one of the awake-resting turns his head (+-12 degrees; the sleepers lie still)
execute store result score #r le.eb run random value 0..11
execute unless score #r le.eb matches 0 run return 0
execute as @e[tag=le.eb_m,tag=le.ebr,tag=!le.eb_sleep,sort=random,limit=1] at @s run function last_ember:ebb/look_one
