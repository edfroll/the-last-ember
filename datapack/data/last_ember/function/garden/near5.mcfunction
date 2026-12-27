# every 5 ticks while somebody is near the garden (garden/loop), in the overworld
execute store result score #gt le.gd run time query gametime
execute if score #asleep le.gd matches 0 run function last_ember:garden/gen/sensors
execute if score #asleep le.gd matches 1 if score #t20 le.gd matches 5 run function last_ember:garden/gen/blooms
execute if score #asleep le.gd matches 1 if score #t20 le.gd matches 15 run function last_ember:garden/gen/blooms
