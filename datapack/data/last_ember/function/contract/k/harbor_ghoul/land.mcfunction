# generated (tools/build/hunt_dp.py): as/at its prey: where it can land, at him or beside him (#g_land, #g_e?)
execute if function last_ember:contract/k/harbor_ghoul/land_ok run return run function last_ember:contract/k/harbor_ghoul/land_set
execute positioned ~1 ~ ~ if function last_ember:contract/k/harbor_ghoul/land_ok run return run function last_ember:contract/k/harbor_ghoul/land_set
execute positioned ~-1 ~ ~ if function last_ember:contract/k/harbor_ghoul/land_ok run return run function last_ember:contract/k/harbor_ghoul/land_set
execute positioned ~ ~ ~1 if function last_ember:contract/k/harbor_ghoul/land_ok run return run function last_ember:contract/k/harbor_ghoul/land_set
execute positioned ~ ~ ~-1 if function last_ember:contract/k/harbor_ghoul/land_ok run return run function last_ember:contract/k/harbor_ghoul/land_set
return 0
