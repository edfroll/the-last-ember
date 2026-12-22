# as a human every tick: health < 6 -> a short regeneration II and strength I, cooldown 3 minutes
# T-040: the NBT of a player is dear (0.1 ms a read): no read while the cooldown runs, else only when the health (+ absorption, rounded up:
# le.hpv, the vanilla criterion) has changed since the last read or is 6 or less
execute if score #gt le.e < @s le.swcd run return 0
execute if score @s le.hpv matches 7.. if score @s le.hpv = @s le.hpl run return 0
scoreboard players operation @s le.hpl = @s le.hpv
execute store result score @s le.hp run data get entity @s Health
execute if score @s le.hp matches 1..5 if score #gt le.e >= @s le.swcd run function last_ember:char/second_wind_go
