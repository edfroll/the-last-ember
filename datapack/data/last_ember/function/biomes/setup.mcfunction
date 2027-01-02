# T-023: called from last_ember:load: the faded versions of the chapters are applied tile by tile where the chunks are loaded
scoreboard objectives add le.bio dummy
scoreboard players set #64 le.bio 64
function last_ember:biomes/gen/init
