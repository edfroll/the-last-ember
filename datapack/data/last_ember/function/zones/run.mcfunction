# macro, as/at one player; storage last_ember:zt s<slot> = what is known of the cell he was in (written by zones/moved): u, v its corner - 1, dim, k / t the
# names of the cell in the indexes of the zones and the traps ("none": nothing reaches it), s the slot.
# T-053: a player's NBT is his whole inventory, a macro call costs as much as ten commands: the NBT is read only when he has left the cell by more
# than a block (the indexes register a thing 2 blocks beyond its reach at least; a player who stands on the rim of two cells, as the middle of
# the Refuge is, must not be asked every time), and everything that needs the cell is in this one macro.
$execute unless entity @s[x=$(u),y=-4000,z=$(v),dx=65,dy=30000,dz=65] run return run function last_ember:zones/moved {s:$(s)}
$execute unless dimension $(dim) run return run function last_ember:zones/moved {s:$(s)}
# inside any zone (+5 blocks reach margin) -> adventure; left all zones -> back to survival (only if we set adventure). #sig le.z = the sum over the
# zones he is in (which flags, how many times: tools/gen_zones.py); the flag tags are written only when it changed
scoreboard players set #sig le.z 0
$function last_ember:zones/gen/p/$(k)
$execute unless score #sig le.z = @s le.zsig run function last_ember:zones/flags {k:"$(k)"}
execute if score #sig le.z matches 1.. if entity @s[gamemode=survival] run function last_ember:zones/enter
execute if score #sig le.z matches 0 if entity @s[tag=le.zadv] run function last_ember:zones/leave
$function last_ember:trap/gen/p/$(t)
