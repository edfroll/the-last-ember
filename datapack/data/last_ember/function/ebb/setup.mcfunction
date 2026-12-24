# T-049: the band of the Ebb (Р2), called from last_ember:load; its cycles: ebb/quick, ebb/second (tags r2/quick, r2/second). Blocks:
# tools/build/ebb_build.py (offline step tools/build/ebb_step.sh); the generated part: function/ebb/gen/* (tools/build/ebb_dp.py, the
# scores explained there). The rules of T-036; the code of that band is not touched
scoreboard objectives add le.eb dummy
scoreboard objectives add le.ebg dummy
scoreboard objectives add le.ebo dummy
scoreboard objectives add le.ebwin dummy
scoreboard players set #3 le.eb 3
scoreboard players set #72000 le.eb 72000
scoreboard players set #24000 le.eb 24000
execute unless data storage last_ember:ebb band run data modify storage last_ember:ebb band set value {camp:1,alive:5,t:0,gen:0,done:0,routed:0,st:0,a1:1,a2:1,a3:1,a4:1,a5:1,cs1:1,cs2:0,cs3:0,lt1:0,lt2:0,lt3:0}
function last_ember:ebb/restore
# a restart (or a reload) during a fight: the band rests on its points (the living), a new generation (no doubles)
execute if score #st le.eb matches 1 run scoreboard players add #g le.eb 1
scoreboard players set #st le.eb 0
function last_ember:ebb/save
