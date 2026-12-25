# generated: everyone is far away (or it is day / the second player left): the monster of r2_centipede goes back; nothing of the contract is reset
scoreboard players set #r2_centipede_rs le.ct 0
scoreboard players set #r2_centipede_rt le.ct 0
execute in minecraft:overworld run tp @s -854 62 -236
scoreboard players set @s le.ls 0
function last_ember:contract/m/full
