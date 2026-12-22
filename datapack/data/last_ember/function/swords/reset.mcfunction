# T-035 (admin/tests): every echo stopped, nobody has heard any (the first visit plays them again), cooldowns off
function last_ember:swords/gen/stop_all
tag @a remove le.echo1
tag @a remove le.echo2
tag @a remove le.echo3
tag @a remove le.echo4
tag @a remove le.echo6
scoreboard players set @a le.ssn 0
