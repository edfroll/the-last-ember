# T-046: the Chalice of Two Waters (Р2, Altar II), called from last_ember:load. Blocks: tools/build/chalice_build.py (offline); the generated
# part: function/chalice/gen/* (tools/build/chalice_dp.py), the templates structure/chalice/bowl_dry|bowl_full, the altar `2 chalice` in
# altars/altars.txt. The state = the altar (storage last_ember:altars a.chalice): done:0b - dry, both bars of stone stand; done:1b - full for
# ever. The cycles run only while #r2 le.reg is 1 (tags r2/second, r2/quick) and somebody is near. Scores (objective le.chl):
#   #near    1 = a player is within the box round the ledge and the meadow under it; #ld 1 = its chunks are loaded
#   #l, #d   things on the pedestals of the light and of the dark side (0..2); #q the phase of chalice/gen/stir (0..3)
#   #lb, #lm the inscriptions found, seconds they were missing
#   #m2, #m4 the tick of the event modulo 2 and 4
scoreboard objectives add le.chl dummy
scoreboard players set #2 le.chl 2
scoreboard players set #4 le.chl 4
scoreboard players set #near le.chl 0
scoreboard players set #lm le.chl 0
scoreboard players set #q le.chl 0
