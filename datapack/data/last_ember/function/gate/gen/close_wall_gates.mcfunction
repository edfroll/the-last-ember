# generated: TEST ONLY: close the gate wall_gates again
scoreboard players set #gate_wall_gates le.gate 0
data modify storage last_ember:gates g.wall_gates set value {open:0b}
scoreboard players set #open_r3 le.gate 0
execute if score #gate_watch_gates le.gate matches 1 run scoreboard players set #open_r3 le.gate 1
