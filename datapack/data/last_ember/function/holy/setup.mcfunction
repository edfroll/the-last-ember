# T-042: the holy water (module, called from last_ember:load): the font of the Healing Vale, the vial, the bath in the lake. The places of the
# font and of the lake are written by the step of the vale (function/holy/gen/*, tools/build/valley_dp.py).
#   le.hlc    (player) gametime from which the font gives again (6000 ticks after a vial); a score: it survives leaving the game
#   le.hlf    (player) steps of 5 ticks he has been filling (0 = he is not); 12 = the vial
#   le.hld    (player) damage taken (statistic), le.hlq seconds without damage (up to 10), le.hlw seconds in the lake, le.hlr seconds of the
#             regeneration of the bath (0 = none is on)
#   #dry le.hl 1 = the vale has faded: the lake heals nobody, the font gives at night only (region/hook/fade_r2_valley)
# For other tasks: holy/has, holy/take_one, holy/remedy {ticks}.
scoreboard objectives add le.hl dummy
scoreboard objectives add le.hlc dummy
scoreboard objectives add le.hlf dummy
scoreboard objectives add le.hld minecraft.custom:minecraft.damage_taken
scoreboard objectives add le.hlq dummy
scoreboard objectives add le.hlw dummy
scoreboard objectives add le.hlr dummy
execute unless score #dry le.hl matches 0..1 run scoreboard players set #dry le.hl 0
scoreboard players set #10 le.hl 10
scoreboard players set #5 le.hl 5
scoreboard players set @a le.hlf 0
