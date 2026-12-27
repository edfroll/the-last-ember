# T-053: nobody near the maze: once a second; what was about to change (they have just left) goes on
schedule function last_ember:maze/loop 20t replace
scoreboard players set #t10 le.mz 0
function last_ember:maze/second
function last_ember:maze/gen/pend
function last_ember:maze/gen/guards
