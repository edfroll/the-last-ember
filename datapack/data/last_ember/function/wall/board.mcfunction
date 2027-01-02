# T-056: as/at a player who rides: his seat (#k), his pets (the rule of the shortcuts), the light of the Ember
scoreboard players operation @s le.wls = #k le.wl
scoreboard players add #k le.wl 1
scoreboard players operation @s le.wlg = #gen le.wl
scoreboard players operation @s le.wlt = #n le.wl
tag @s add le.lift
ride @s dismount
function last_ember:gate/sc_pre
tag @s remove le.scme
tag @e[type=#last_ember:shortcut_pets,tag=le.scpet,distance=..12] add le.wlpet
tag @e[type=#last_ember:shortcut_pets,tag=le.wlpet] remove le.scpet
