# T-044: advancement reward: a player right-clicked the empty pole beside the Falconer: his window
advancement revoke @s only last_ember:eyrie/talk
# T-051: the feather from the Tower of Thorns in the hand: he takes it
execute if items entity @s weapon.mainhand *[minecraft:custom_data~{le_citem:"thorns_feather"}] run return run function last_ember:thorns/gen/feather_back
scoreboard players enable @s le.eytrig
scoreboard players set @s le.eywin 1
dialog show @s last_ember:eyrie/menu
