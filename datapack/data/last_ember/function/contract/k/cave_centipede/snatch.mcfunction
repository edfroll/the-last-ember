# generated (tools/build/hunt_dp.py): the head darts down at the nearest one it hears
rotate @s facing entity @p[tag=le.hhd] feet
execute rotated as @s run rotate @s ~ 0
function last_ember:lab/turn
function last_ember:lab/gen/cent_rear_slam
function last_ember:lab/s/fish_swing
tag @s add le.lme
execute as @a[tag=le.hhd,distance=..3.4,sort=nearest,limit=1] at @s run function last_ember:contract/m/strike
tag @s remove le.lme
