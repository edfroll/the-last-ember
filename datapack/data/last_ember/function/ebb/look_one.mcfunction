# T-049: as/at a resting member: the head turns 12 degrees (never more than 12 off his base)
execute store result score #r le.eb run random value 0..1
execute if score #r le.eb matches 0 if score @s le.ebo matches -11.. run return run function last_ember:ebb/look_l
execute if score @s le.ebo matches ..11 run return run function last_ember:ebb/look_r
function last_ember:ebb/look_l
