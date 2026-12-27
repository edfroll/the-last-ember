# invalid copies are taken from players; nobody but the carrier keeps a valid one (should not happen: only one carrier may exist)
function last_ember:ember/purge_stale with storage last_ember:ember
execute as @a[tag=!le.carrier] if function last_ember:ember/has run function last_ember:ember/adopt
