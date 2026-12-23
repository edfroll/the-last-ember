# T-046: every 5 ticks while a living player is in Р2 (tag r2/quick): the channels wake while things lie on the pedestals
execute if score #near le.chl matches 0 run return 0
execute if score #l le.chl matches 0 if score #d le.chl matches 0 run return 0
execute unless data storage last_ember:altars a.chalice{ev:-1,done:0b} run return 0
function last_ember:chalice/gen/stir
