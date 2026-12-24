# T-047: every second: the fight goes on with nobody near or its hall unloaded: 15 s -> asleep, a new generation
scoreboard players add #empty le.is 1
execute if score #empty le.is matches ..14 run return 0
scoreboard players add #gb le.is 1
function last_ember:isle/boss_calm
