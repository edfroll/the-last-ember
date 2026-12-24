# T-048: the Secret Tunnel (Р2), called from last_ember:load. Blocks: tools/build/tunnel_build.py (offline); the generated part:
# function/tunnel/gen/* (tools/build/tunnel_dp.py). The cycles run only while #r2 le.reg is 1 (tags r2/second, r2/quick). Scores (le.tu):
#   #near      1 = somebody is in the tunnel or before one of its ends; #df the difficulty, #day the day of the world
#   #s1..#s3   the spiders: 0 to be put, 1 alive, 2 killed on the day #k<n>; #m<n> seconds missing; #g<n> the generation (le.tug on it); where it
#              was last seen: storage last_ember:tunnel s<n>
#   #gs1..5    the generation of a sign, #ms<n> seconds missing
# A player: le.tuw = the last sign he read (tests)
scoreboard objectives add le.tu dummy
scoreboard objectives add le.tug dummy
scoreboard objectives add le.tuw dummy
scoreboard players set #near le.tu 0
scoreboard players set #24000 le.tu 24000
