# T-042: the Pass and the Healing Vale (Р2), called from last_ember:load. Blocks: tools/build/r2_valley.py (offline); the generated part:
# function/valley/gen/* (tools/build/valley_dp.py, every point of it), dialog/valley/*, structure/valley/rotunda_alive|faded.nbt, the zones
# `outpost` and `sanctuary`. The holy water is a module of its own: function/holy/. The cycles run only while #r2 le.reg is 1
# (tags r2/second, r2/quick). Scores (objective le.vl):
#   #rs<k>     the rockfall of stretch k (1, 2): 0 idle, else 1 + ticks since a player walked in; #rc<k> gametime until it is quiet again
#   #rd<k>     seconds to the next trickle of dust on the slope of stretch k
#   le.rkh     (player) hits of this rockfall (at most 2), le.rkt the tick of the last one
#   #sk<n>     the skeleton of point n (1, 2 the towers, 3 the arch): 0 none, 1 there, 2 killed in the night #skd<n>; #skm<n> seconds missing
#              where he was last seen: storage last_ember:valley sk<n> {x,y,z}
#   #ck, #day, #df   the clock, its day, the difficulty
#   #kgen      the generation of the Keeper and of the click boxes (entities le.vent carry it in le.vgen; another one goes), #vmiss missing
#   #met       the generation of the acquaintances (valley/reset: +1), le.kmet (player) the one he has, le.kwin the last window shown to him
#              (1 first, 2 the ashborn's first, 3 the menu, 4 after the fade, 12..16 the answers of the buttons 2..6)
#   #stands    1 = the two empty stands of the outpost were put
#   #sheep     1 = the ten sheep were put by the water once; #shl seconds the whole hollow has been loaded; #faded 1 = the vale has faded (region/hook/fade_r2_valley)
#   le.ktrig   (trigger) the buttons of the Keeper: 1 menu, 2 the water, 3 why so little, 4 the other water, 5 the roads, 6 about him
scoreboard objectives add le.vl dummy
scoreboard objectives add le.vgen dummy
scoreboard objectives add le.rkh dummy
scoreboard objectives add le.rkt dummy
scoreboard objectives add le.kmet dummy
scoreboard objectives add le.kwin dummy
scoreboard objectives add le.ktrig trigger
scoreboard players add #kgen le.vl 0
scoreboard players add #met le.vl 0
scoreboard players add #sheep le.vl 0
scoreboard players set #shl le.vl 0
scoreboard players add #stands le.vl 0
scoreboard players add #faded le.vl 0
scoreboard players set #vmiss le.vl 0
scoreboard players set #24000 le.vl 24000
scoreboard players set #rs1 le.vl 0
scoreboard players set #rs2 le.vl 0
scoreboard players set #rd1 le.vl 2
scoreboard players set #rd2 le.vl 4
scoreboard players add #rc1 le.vl 0
scoreboard players add #rc2 le.vl 0
