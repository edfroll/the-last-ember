# every second: unbuilt altars, the numbers of the click boxes, the check for the event, the tiers of the players, keys that are owed to players who came back
function last_ember:altar/gen/build_pending
function last_ember:altar/gen/ped_ids
function last_ember:altar/gen/check
function last_ember:altar/tier_sync
execute if score #kpend le.alt matches 1 run function last_ember:altar/gen/keys_pend
schedule function last_ember:altar/loop 20t replace
execute unless entity @a[tag=le.carrier] run function last_ember:altar/light_off
