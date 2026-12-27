# once a second, in the overworld: a player within 96 of the band's camp -> #n96 le.bd 1
execute if score #camp le.bd matches 1 if function last_ember:bands/gen/c1/near96 run scoreboard players set #n96 le.bd 1
execute if score #camp le.bd matches 2 if function last_ember:bands/gen/c2/near96 run scoreboard players set #n96 le.bd 1
execute if score #camp le.bd matches 3 if function last_ember:bands/gen/c3/near96 run scoreboard players set #n96 le.bd 1
