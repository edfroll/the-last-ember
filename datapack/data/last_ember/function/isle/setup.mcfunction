# T-047: the Isle of Mists and the Sunken Temple (Р2), called from last_ember:load. Blocks: tools/build/isle_build.py, isle_temple.py
# (offline); the generated part: function/isle/gen/* (tools/build/isle_dp.py). The cycles run only while #r2 le.reg is 1 (tags r2/second,
# r2/quick). Scores (objective le.is):
#   #near      1 = somebody is at the isle or the temple (16 round the boxes), #temple 1 = in the passage or at the temple; #df the difficulty, #gt the game time
#   #fog       1 = the mist is open for ever, for everybody (storage last_ember:isle fog); #lp the last place of a returned boat; #ff seconds the water before the pier of the Harbor is kept loaded
#   #faded     1 = the gods look away from the Harbor; #show what their heads show
#   #s1..#s8   the guardians of the ways: 1 = he lives; #d1..#d8 1 = killed, #k<n> the game time of it; #m<n> seconds missing; #g<n> generations (le.isg on them)
#   #st        the keeper of the hall: 0 asleep, 1 the fight, 2 dead for ever (storage last_ember:isle boss); #gb his generation, #mb seconds missing, #wk passes with somebody in the hall
#   #fight     the number of the fight (players: tag le.isp, score le.isf); #won the one that killed him; #n players at the start, #max, #hp, #hh health (all + 500: his own death), #half 1 = the half is over
#   #die       ticks of his dying (-1 none); #empty seconds with nobody in the hall and in the third room, #al ticks with nobody in Р2; #dark 1 = the lanterns of the hall are out; #gl every other pass his eye glows; #resets, #halves, #paid, #backs (returns by the mist) for tests
#   #key       1 = the shell was taken; #g_<k>, #miss_<k> the entities `shell`, `oars`
scoreboard objectives add le.is dummy
scoreboard objectives add le.isg dummy
scoreboard objectives add le.isf dummy
execute unless score #init le.is matches 1 run function last_ember:isle/new
execute store result score #fog le.is run data get storage last_ember:isle fog
execute store result score #st le.is run data get storage last_ember:isle boss
# a restart (or a reload) in a fight: asleep again, a new generation (what the fight left vanishes when its chunks load), the lanterns burn
execute if score #st le.is matches 1 run scoreboard players set #st le.is 0
execute if score #st le.is matches 0 run scoreboard players add #gb le.is 1
execute store result storage last_ember:isle boss int 1 run scoreboard players get #st le.is
scoreboard players set #dark le.is 0
scoreboard players set #die le.is -1
scoreboard players set #empty le.is 0
scoreboard players set #al le.is 0
scoreboard players set #mb le.is 0
scoreboard players set #wk le.is 0
scoreboard players set #near le.is 0
scoreboard players set #temple le.is 0
scoreboard players set #2 le.is 2
scoreboard players set #120 le.is 120
execute if score #ff le.is matches 1.. in minecraft:overworld run function last_ember:isle/gen/unforce
scoreboard players add #ff le.is 0
