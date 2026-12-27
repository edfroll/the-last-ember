# T-049: every 5 ticks while a living player is in Р2 (tag r2/quick): the band's wake checks / leash, a player within 96 of its camp
execute if score #n96 le.eb matches 1 if score #done le.eb matches 0 if score #routed le.eb matches 0 run function last_ember:ebb/gen/near
