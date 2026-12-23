# T-045: the Rotting Harbor (Р2), called from last_ember:load. Blocks: tools/build/harbor_build.py (offline); the generated part:
# function/harbor/gen/* (tools/build/harbor_dp.py), dialog/harbor/*, traders/r2_harbor.gen.txt. The cycles run only while #r2 le.reg is 1
# (tags r2/second, r2/quick) and somebody is in the Harbor. Scores (objective le.hb):
#   #near      1 = somebody is within 16 of the box; #t the time of the day, #day the number of the day; #df the difficulty; #s5 seconds 0..4
#   #c1..#c4   the chains of the anchor: 1 holds, 0 taken off for ever; #low 1 = the anchor sits on the floor; #key 1 = the relic was taken
#   #d1..#d4   their drowned: 0 asleep, 1 awake, 2 dead for ever, 3 without a chain, standing guard until somebody comes into the water
#   #m1..#m4   seconds missing; #gm1..4 generations (le.hbg on them); #inr living players in the water of the warehouse, #empty seconds without
#   le.hbr     (player) the ring he works at 1..4, le.hbw ticks of work (60 = done); le.hbi (ring, drowned) its number
#   #lit       1 = the lighthouse burns, #litn the day it was lit; #lamp the lights of the windows, #lp1..6 what stands
#   #all, #own drowned in the box / ours (never the four); #cap at most ours (harbor/drowned: 8 by night, 0 by day; faded 12 and 3), #night, #over, #b, #bub bubbles; #capped vanilla ones over the 15; #risen, #sunk counted for tests
#   #fish, #fl, #fill, #fk   the fish: counted, seconds the bay is loaded, filling up, the next place
#   #faded     1 = the Harbor is faded; #show what the colossus shows (0 stands, 1 lies)
#   #g_<k>, #miss_<k>   the generation of the entities `npc`, `rings`, `relic`, `bowl` (le.hbg on them), seconds missing
#   le.hbtrig  (trigger) the Fisher's buttons: 1 menu, 2..6 the topics; le.hbwin the last window; le.hbgift 1 = got his gift
scoreboard objectives add le.hb dummy
scoreboard objectives add le.hbg dummy
scoreboard objectives add le.hbi dummy
scoreboard objectives add le.hbr dummy
scoreboard objectives add le.hbw dummy
scoreboard objectives add le.hbwin dummy
scoreboard objectives add le.hbgift dummy
scoreboard objectives add le.hbtrig trigger
scoreboard players set #15 le.hb 15
scoreboard players set #24000 le.hb 24000
execute unless score #init le.hb matches 1 run function last_ember:harbor/new
scoreboard players set #near le.hb 0
scoreboard players set #fl le.hb 0
scoreboard players set #s5 le.hb 0
scoreboard players set #empty le.hb 0
scoreboard players set #m1 le.hb 0
scoreboard players set #m2 le.hb 0
scoreboard players set #m3 le.hb 0
scoreboard players set #m4 le.hb 0
scoreboard players reset * le.hbr
kill @e[type=minecraft:marker,tag=le.hbspot]
