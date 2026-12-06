# generated: every 5 ticks: twins (two braziers / levers within 1 s) of the contracts that are on
execute if score #r1_leshy_s le.ct matches 2..4 in minecraft:overworld positioned -302 90 -25 if entity @a[gamemode=!spectator,distance=..24] run function last_ember:contract/gen/twin_r1_leshy_braziers
