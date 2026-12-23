# T-043: the Poison Caves and the Black Lake (Р2), called from last_ember:load. Blocks: tools/build/black_water_build.py (offline); every
# coordinate: function/black_water/gen/* (tools/build/black_water_dp.py). The cycles run only while #r2 le.reg is 1 (tags r2/second, r2/quick)
# and only for the half (caves, lake) with a player in it. Scores (objective le.bw):
#   #cv, #lk   living players in the box of the caves / of the lake (with the dry stairs), new every second
#   #heal      1 = the lake is healed (region/hook/fade_r2_black_lake): no withering, no darkness, no drowned
#   #glow      gametime until the piles of the hidden bridge shine (a vial of holy water in the lake: +30 s from now)
#   #cd        gametime until the drowned rise again;  #rises how often they rose (tests)
#   #key       0 the stone lies on the island, 2 it was taken for good;  #grate 1 = the grate of the dry stairs is open for good
#   #b<i>      the bed i: 0 the bush stands, else the gametime it grows back
#   #es<i>     the elite i: 0 not placed yet, 1 alive, 2 killed (never comes back); #em<i> seconds missing
#   #nest      1 = the four cave spiders of the nest were placed;  #capped monsters removed by the limit of 12 (tests)
#   #w<name>   seconds a click box is missing
#   le.bwd     (player) seconds in the deep water, 0 out of it;  le.bwb (player) seconds in a boat over it
# Tags of a player: le.bwheavy = the weight of the black water (slowness II, weakness I) until a burning bonfire within 6 or his death.
# The weight is looked at from bonfire/spawn_loop: it goes with him out of Р2.
scoreboard objectives add le.bw dummy
scoreboard objectives add le.bwd dummy
scoreboard objectives add le.bwb dummy
scoreboard players set #cv le.bw 0
scoreboard players set #lk le.bw 0
scoreboard players set #2 le.bw 2
scoreboard players add #heal le.bw 0
scoreboard players add #glow le.bw 0
scoreboard players add #cd le.bw 0
scoreboard players add #key le.bw 0
scoreboard players add #grate le.bw 0
scoreboard players add #nest le.bw 0
function last_ember:black_water/gen/init
