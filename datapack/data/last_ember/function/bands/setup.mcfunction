# T-036: the roving band of One-Hand (R1) and the Mill, called from last_ember:load. Blocks: tools/build/r1_bands.py (offline step
# tools/build/bands_step.sh); the generated part: function/bands/gen/* (tools/build/bands_dp.py, the scores explained there).
scoreboard objectives add le.bd dummy
scoreboard objectives add le.bdg dummy
scoreboard objectives add le.bdo dummy
scoreboard objectives add le.bwin dummy
scoreboard players set #3 le.bd 3
scoreboard players set #72000 le.bd 72000
scoreboard players set #24000 le.bd 24000
execute unless data storage last_ember:bands r1 run data modify storage last_ember:bands r1 set value {camp:1,alive:5,t:0,gen:0,done:0,routed:0,st:0,a1:1,a2:1,a3:1,a4:1,a5:1,cs1:1,cs2:0,cs3:0,lt1:0,lt2:0,lt3:0}
execute unless data storage last_ember:bands prisoner run data modify storage last_ember:bands prisoner set value 0
execute unless data storage last_ember:mill open run data modify storage last_ember:mill open set value 0
execute unless data storage last_ember:mill visited run data modify storage last_ember:mill visited set value 0
execute unless data storage last_ember:mill hatch run data modify storage last_ember:mill hatch set value 0
function last_ember:bands/restore
# a restart (or a reload) during a fight: the band rests on its points (the living), a new generation (no doubles)
execute if score #st le.bd matches 1 run scoreboard players add #g le.bd 1
scoreboard players set #st le.bd 0
scoreboard players set #lc le.bd 0
function last_ember:bands/save
schedule function last_ember:bands/loop 5t replace
