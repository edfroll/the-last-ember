# T-047: once a fight, half of his health: the lanterns go out, two guardians come out of the recesses
scoreboard players set #half le.is 1
scoreboard players add #halves le.is 1
scoreboard players set #dark le.is 1
execute in minecraft:overworld run function last_ember:isle/gen/lights
execute in minecraft:overworld run function last_ember:isle/gen/half
execute in minecraft:overworld run function last_ember:isle/gen/sound {s:"minecraft:block.beacon.deactivate",p:0.5}
