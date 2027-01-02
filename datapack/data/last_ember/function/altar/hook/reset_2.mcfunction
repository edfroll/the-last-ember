# altar/reset {chapter:2} (test/admin): undo what the end of the chapter changed in the world: the region Р2 un-fades (T-042: biomes back, the
# bonfires that went out burn again, the places by their hooks). The next tasks of Р2 add theirs
function last_ember:region/gen/unfade_r2
# T-046: the Watch gate shuts again; the Chalice follows its altar by itself (chalice/second: done = 0b -> dry, the bars of stone stand)
function last_ember:gate/close {id:"watch_gates"}
# T-056: the gate on the crest of the Wall shuts, the cage is locked again
function last_ember:wall/lock
