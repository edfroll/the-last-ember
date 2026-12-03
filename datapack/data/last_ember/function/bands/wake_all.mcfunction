# T-036: the whole band wakes at once (the sentry saw somebody, somebody came close, somebody hit one of them)
execute if score #st le.bd matches 1 run return 0
scoreboard players set #st le.bd 1
scoreboard players add #wakes le.bd 1
execute as @e[tag=le.bnd_r1,tag=le.bdr] run function last_ember:bands/wake_one
execute at @e[tag=le.bnd_r1,tag=le.bd_sentry,limit=1] run playsound minecraft:entity.pillager.celebrate hostile @a[distance=..32] ~ ~1 ~ 1.4 0.8
execute at @e[tag=le.bnd_r1,type=minecraft:vindicator,limit=1] run playsound minecraft:entity.vindicator.ambient hostile @a[distance=..32] ~ ~1 ~ 1.4 0.7
function last_ember:bands/save
