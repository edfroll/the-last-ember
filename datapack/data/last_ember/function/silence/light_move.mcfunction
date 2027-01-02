# T-057: as a light of the dead, at the next place of its way: over the ground there (a tree in the way is passed at the old height), never into an unloaded chunk
execute unless loaded ~ ~ ~ run return fail
execute positioned over motion_blocking_no_leaves positioned ~ ~1.35 ~ if entity @s[distance=..4] run return run tp @s ~ ~ ~
tp @s ~ ~ ~
