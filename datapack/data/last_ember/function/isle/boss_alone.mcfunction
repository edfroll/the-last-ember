# T-047: every 5 ticks of a fight while nobody alive is in Р2 at all (the cycles of the region stand still): 15 s -> asleep, a new generation
scoreboard players add #al le.is 5
execute if score #al le.is matches ..299 run return 0
scoreboard players add #gb le.is 1
function last_ember:isle/boss_calm
