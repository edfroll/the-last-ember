# generated: the ritual of r2_maiden starts: one vial of holy water is spent (1), or nobody near has one (0)
tag @a remove le.chv
execute in minecraft:overworld positioned -937 53 -194 as @a[gamemode=!spectator,distance=..3] if function last_ember:holy/has run tag @s add le.chv
execute in minecraft:overworld positioned -937 53 -194 unless entity @a[tag=le.chv] as @a[gamemode=!spectator,distance=..12,tag=le.cp_r2_maiden] if function last_ember:holy/has run tag @s add le.chv
execute as @a[tag=le.chv,limit=1] if function last_ember:holy/take_one run return run tag @a remove le.chv
return 0
