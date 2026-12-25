# generated: as the main monster of r2_maiden at itself, every second tick (from contract/r2/tick; #t10 = the tick of ten)
execute if score #t10 le.ct matches 0 run return run function last_ember:contract/gen/mtt_r2_maiden
execute unless score @s le.ls matches 2 run return run function last_ember:contract/k/lake_maiden/still
execute if score #hunt_hit le.hun matches 1.. if function last_ember:contract/gen/mh_r2_maiden run return 1
function last_ember:contract/k/lake_maiden/pre
function last_ember:contract/r2/rest
