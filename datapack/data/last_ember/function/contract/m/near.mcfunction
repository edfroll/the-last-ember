# generated (tools/build/hunt_dp.py): guard_at=near: as/at a player (macro id, kind): one of the brood in a free cell 7..12 from him, out of his sight (#wet le.ct 1 = in water too)
scoreboard players set #tries le.hun 40
$data modify storage last_ember:contracts br set value {id:"$(id)",kind:"$(kind)"}
return run execute at @s run function last_ember:contract/m/near_try
