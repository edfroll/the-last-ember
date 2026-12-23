# T-046: one tick of the event of Altar II (called by altar/gen/ev_chalice at the centre of the platform; #ev le.alt = the tick, 1..260):
#   1..59 a hum, the water trembles; 60, 80 the light bar loses two blocks, 90, 110 the dark one; 120 both last blocks go, the waters run into
#   the chalice; 180 it is full (template); 200 silence; 220..260 a pillar of light; then the usual end of the chapter (T-013).
# Every tick only one of the parts runs (each line of a function called every tick costs time, T-044).
scoreboard players operation #m4 le.chl = #ev le.alt
scoreboard players operation #m4 le.chl %= #4 le.chl
execute if score #ev le.alt matches ..59 run return run function last_ember:chalice/gen/ev_hum
execute if score #ev le.alt matches 60..199 run return run function last_ember:chalice/gen/ev_flow
execute if score #ev le.alt matches 200 run return run function last_ember:chalice/gen/ev_hush
execute unless score #ev le.alt matches 220..260 run return 0
scoreboard players operation #m2 le.chl = #ev le.alt
scoreboard players operation #m2 le.chl %= #2 le.chl
function last_ember:chalice/gen/ev_light
