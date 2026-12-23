# T-044: the Eagle's Eyrie and the silverfish mine (Р2), called from last_ember:load. Blocks: tools/build/eyrie_build.py (offline); the
# generated part: function/eyrie/gen/* (tools/build/eyrie_dp.py), dialog/eyrie/*, traders/r2_falconer.gen.txt. The cycles run only while
# #r2 le.reg is 1 (tags r2/second, r2/quick). Scores (objective le.ey):
#   #w         the wind: runs of r2/quick in this round (1..16 quiet, 17 starts the warning, 25 = a new round), 0 = nobody within 24
#   #g         ticks of the warning and the gust (1..30, 31..46), 0 = none; #gusts gusts so far; #wind_off 1 = no wind (the bot)
#   le.eyp     (player) ticks of the push that are left (5..1); tag le.eydone: pushed in this gust; markers le.eyw: where they stood
#   #dr        the bowl: 0 empty, 1 it drips, 2 full, 3 the key was taken; #dt seconds counted (0..180, only while a living player is in the grotto)
#   #in        living players in the grotto; #away seconds without them; #phn phantoms alive; #df the difficulty; #lv the level of the bowl
#   #grate     1 = the grate of the mine stands open for ever
#   #fc        gametime until the stone may wake again (2 s for the whole mine); #woken blocks that woke; #capped silverfish over the 12
#   #c1, #c2   1 = the cart was put once
#   #gen_<k>, #miss_<k>   the generation of the entities `npc`, `grate`, `picks` (le.eygen on them), seconds missing
#   le.eytrig  (trigger) the Falconer's buttons: 1 menu, 2 the birds, 3 the bridge, 4 the spring, 5 the way down; le.eywin the last window shown
scoreboard objectives add le.ey dummy
scoreboard objectives add le.eygen dummy
scoreboard objectives add le.eyp dummy
scoreboard objectives add le.eywin dummy
scoreboard objectives add le.eytrig trigger
scoreboard players set #3 le.ey 3
scoreboard players set #4 le.ey 4
scoreboard players set #w le.ey 0
scoreboard players set #g le.ey 0
scoreboard players set #away le.ey 0
scoreboard players set #fc le.ey 0
scoreboard players add #gusts le.ey 0
scoreboard players add #wind_off le.ey 0
scoreboard players add #dr le.ey 0
scoreboard players add #dt le.ey 0
scoreboard players add #phn le.ey 0
scoreboard players add #grate le.ey 0
scoreboard players add #woken le.ey 0
scoreboard players add #capped le.ey 0
scoreboard players add #c1 le.ey 0
scoreboard players add #c2 le.ey 0
scoreboard players add #gen_npc le.ey 0
scoreboard players add #gen_grate le.ey 0
scoreboard players add #gen_picks le.ey 0
scoreboard players set #miss_npc le.ey 0
scoreboard players set #miss_grate le.ey 0
scoreboard players set #miss_picks le.ey 0
kill @e[type=minecraft:marker,tag=le.eyw]
tag @a remove le.eydone
scoreboard players reset * le.eyp
