# T-047: the fight is over without a winner: the state only
scoreboard players set #st le.is 0
scoreboard players set #die le.is -1
scoreboard players set #empty le.is 0
scoreboard players set #wk le.is 0
scoreboard players set #dark le.is 0
scoreboard players add #resets le.is 1
execute store result storage last_ember:isle boss int 1 run scoreboard players get #st le.is
