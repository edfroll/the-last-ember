# T-036: every 5 ticks, the band resting: now and then one of the awake-resting turns his head (+-12 degrees; the sleepers lie still)
execute store result score #r le.bd run random value 0..11
execute unless score #r le.bd matches 0 run return 0
execute as @e[tag=le.bnd_r1,tag=le.bdr,tag=!le.bd_sleep,sort=random,limit=1] at @s run function last_ember:bands/look_one
