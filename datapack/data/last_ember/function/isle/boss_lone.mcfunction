# T-055: as the keeper awake, when he wakes and every second of the fight: while ONE living player is in the hall (or none: the other one breathes in
# the third room) his beam does half: 4.5 of 9 to a bare player (vanilla: 3 of magic, then his attack damage over what the first blow did)
execute store result score #lone le.is run function last_ember:isle/gen/hall_count
execute if score #lone le.is matches 2.. run return run attribute @s minecraft:attack_damage modifier remove last_ember:lone
attribute @s minecraft:attack_damage modifier add last_ember:lone -0.5 add_multiplied_total
