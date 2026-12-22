# bowl = cauldron at anchor + (0, 1, bz), bz = 3, or -3 for an urn that faces north (T-041): items land in it
$execute in $(dim) positioned $(x) $(y) $(z) positioned ~ ~1.2 ~$(bz) run function last_ember:urn/bowl_store
