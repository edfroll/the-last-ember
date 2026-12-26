# T-028: every 5 ticks: somebody is at the castle (T-053: #near le.cas, one box around the lake and the rock) -> castle/near; a pass is lost far away
# too; the fight of the king goes on whoever has left; every second castle/second (the faded lake, the gate's click box, the state in storage)
# (T-053: nobody near: once a second castle/far)
execute in minecraft:overworld store success score #near le.cas if entity @a[x=300,y=-64,z=-160,dx=310,dy=400,dz=320]
execute if score #near le.cas matches 0 run return run function last_ember:castle/far
schedule function last_ember:castle/loop 5t replace
execute in minecraft:overworld run function last_ember:castle/near
scoreboard players add #t20 le.cas 1
execute if score #t20 le.cas matches 4.. in minecraft:overworld run function last_ember:castle/sec
