# every 20 ticks when the number of the players changed: each of the first three keeps the knowledge of his cell in his own storage (tag le.slot1..3);
# whoever has none shares slot 0 (right too, only dearer: zones/run sees that the cell is not his)
execute store result score #slotn le.z if entity @a
tag @a remove le.slot1
tag @a remove le.slot2
tag @a remove le.slot3
tag @a[limit=1] add le.slot1
tag @a[tag=!le.slot1,limit=1] add le.slot2
tag @a[tag=!le.slot1,tag=!le.slot2,limit=1] add le.slot3
# nothing is known of anybody's cell: zones/run finds nobody in the box of these and asks zones/moved
data modify storage last_ember:zt s0 set value {s:0,u:-60000000,v:-60000000,dim:"minecraft:overworld",k:"none",t:"none",c:"none"}
data modify storage last_ember:zt s1 set value {s:1,u:-60000000,v:-60000000,dim:"minecraft:overworld",k:"none",t:"none",c:"none"}
data modify storage last_ember:zt s2 set value {s:2,u:-60000000,v:-60000000,dim:"minecraft:overworld",k:"none",t:"none",c:"none"}
data modify storage last_ember:zt s3 set value {s:3,u:-60000000,v:-60000000,dim:"minecraft:overworld",k:"none",t:"none",c:"none"}
