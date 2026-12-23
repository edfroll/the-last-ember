# T-045: the lighthouse burns: at the dawn, or when the night was slept away, it goes out
execute if score #t le.hb matches 12000..22999 if score #day le.hb = #litn le.hb run return run function last_ember:harbor/gen/lit_sec
function last_ember:harbor/gen/light_off
