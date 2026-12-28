# T-056: the Black Post of the Watch, called from last_ember:load. Blocks: tools/build/post_build.py (offline); the generated part: function/post/gen/*
# (tools/build/post_dp.py: the scores are explained there), dialog/post/*, traders/post.gen.txt. No cycle of its own: one line of region/r3_second
scoreboard objectives add le.pst dummy
scoreboard objectives add le.psg dummy
scoreboard objectives add le.pwin dummy
execute unless score #faded le.pst matches 0..1 store result score #faded le.pst run data get storage last_ember:post faded
scoreboard players set #in le.pst 0
scoreboard players set #qn le.pst 0
scoreboard players set #hd le.pst 0
function last_ember:post/gen/init
schedule clear last_ember:post/quick
