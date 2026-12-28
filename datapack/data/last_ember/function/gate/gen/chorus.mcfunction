# generated: as/at a player the tick after eating a chorus fruit (gate/chorus_check): every border, then the hold boxes of closed gates
function last_ember:gate/gen/chorus_west_ridge
function last_ember:gate/gen/chorus_watch_ridge
function last_ember:gate/gen/chorus_north_wall
function last_ember:gate/gen/chorus_rift
function last_ember:gate/gen/chorus_east_ridge
function last_ember:gate/gen/chorus_edge_w
function last_ember:gate/gen/chorus_edge_e
function last_ember:gate/gen/chorus_edge_n
function last_ember:gate/gen/chorus_edge_s
execute if score #gate_west_pass le.gate matches 0 if entity @s[x=-664,y=-64,z=-195,dx=15,dy=500,dz=10] unless score @s le.chx matches -6649..-6481 run return run function last_ember:gate/chorus_back
execute if score #gate_west_pass le.gate matches 0 if entity @s[x=-664,y=-64,z=-195,dx=15,dy=500,dz=10] unless score @s le.chz matches -1959..-1841 run return run function last_ember:gate/chorus_back
execute if score #gate_watch_gates le.gate matches 0 if entity @s[x=-888,y=-64,z=-640,dx=15,dy=500,dz=19] unless score @s le.chx matches -8889..-8721 run return run function last_ember:gate/chorus_back
execute if score #gate_watch_gates le.gate matches 0 if entity @s[x=-888,y=-64,z=-640,dx=15,dy=500,dz=19] unless score @s le.chz matches -6409..-6201 run return run function last_ember:gate/chorus_back
execute if score #gate_wall_gates le.gate matches 0 if entity @s[x=-565,y=-64,z=-874,dx=10,dy=500,dz=3] unless score @s le.chx matches -5659..-5541 run return run function last_ember:gate/chorus_back
execute if score #gate_wall_gates le.gate matches 0 if entity @s[x=-565,y=-64,z=-874,dx=10,dy=500,dz=3] unless score @s le.chz matches -8749..-8701 run return run function last_ember:gate/chorus_back
