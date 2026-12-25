# generated (tools/build/hunt_dp.py): as the carrier, every second: parts of an older body (their chunk was loaded after contract/reset) go
scoreboard players set #c_orp le.hun 0
scoreboard players operation #id le.l = @s le.lnk
execute as @e[tag=le.hbody] unless score @s le.lnk = #id le.l run kill @s
