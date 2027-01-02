# T-056: twice a second: whoever has a player within 6 looks at him, the others go back to their work
scoreboard players set #hd le.pst 0
execute as @e[type=minecraft:mannequin,tag=le.pnpc,x=-620,y=70,z=-850,dx=121,dy=60,dz=71] at @s run function last_ember:post/look
