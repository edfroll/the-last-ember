"""T-050: the places of the three contracts of R2 as numbers (the world is not changed: every point stands on blocks of T-043 / T-045 /
T-042 as they are). Taken from server/build/r2/{harbor,black_water,valley}.json, checked against the blocks of the saved world by
tools/build/hunt_check.py; read by hunt_dp.py (the datapack, the R2 lines of contracts/contracts.txt), hunt_routes.py (the bot),
hunt_shots.py and tools/test_hunt.py. A clue / lair is [x, y, z] of a feet cell, a prop [x, y, z] of an entity."""

BOARD = [-58.5, 101, 19.5]                                     # before the board of the tavern (tests, frames)

# ---------------------------------------------------------------- 1: the Rotting Harbor (T-045)
GHOUL = dict(
    lair=[-1272, 61, 158],                                     # the middle of the open water between the two piers
    area=[-1279, 150, -1264, 164],                             # x1 z1 x2 z2: its water
    lanes=[[-1263, 150, -1253, 151], [-1263, 165, -1253, 166]],  # the water along the piers toward the quay, north and south of the house on piles
    boats=[[-1267.5, 144.4], [-1272.5, 144.4]],                # nothing of it nearer than 6 to them
    rise=[[-1276, 152], [-1267, 152], [-1272, 158], [-1275, 164], [-1266, 164]],     # where it comes up again after a dive
    stations=[[x, z] for z in (151, 166) for x in (-1278, -1274, -1270, -1266, -1262, -1258, -1254)],   # where it waits for a leap
    ylurk=60.9, ydeep=57.6, ylane=60.1,                        # feet: the eyes over the water / down out of reach / in the shallow lanes
    pier=[-1279, 146, -1252, 149], pier2=[-1275, 167, -1252, 170], quay=[-1251, 143, -1244, 172], deck=64,
    clues=[[-1230, 70, 150], [-1247, 64, 153], [-1249, 64, 166], [-1255, 64, 148], [-1274, 64, 148]],
    path=[[-1230, 150], [-1247, 150], [-1247, 153], [-1249, 153], [-1249, 166], [-1249, 148], [-1255, 148], [-1274, 148]],
    light=[-1293, 101, 117])                                   # the bowl of the lighthouse
# props of its clues: kind, x y z of the entity, yaw, ...
GHOUL_PROPS = {
    1: [dict(k="block", b="minecraft:barrel[facing=up,open=true]", at=[-1229.4, 70.0, 149.4], q="lie", s=[0.9, 0.9, 0.9]),
        dict(k="item", i="minecraft:cod", at=[-1230.6, 70.05, 149.5], yaw=20, flat=1, s=0.6), dict(k="item", i="minecraft:cod", at=[-1231.2, 69.55, 150.3], yaw=100, flat=1, s=0.6),
        dict(k="item", i="minecraft:salmon", at=[-1230.3, 70.05, 150.9], yaw=-50, flat=1, s=0.6), dict(k="item", i="minecraft:cod", at=[-1231.9, 69.55, 149.6], yaw=160, flat=1, s=0.55)],
    2: [dict(k="claw", at=[-1247.2, 64.0, 153.5], yaw=80, n=4, l=1.9), dict(k="claw", at=[-1248.9, 64.0, 154.1], yaw=72, n=3, l=1.3)],
    3: [dict(k="boot", at=[-1249.0, 64.0, 166.6], yaw=30)],
    5: [dict(k="claw", at=[-1274.4, 64.0, 148.4], yaw=10, n=4, l=1.7), dict(k="claw", at=[-1272.6, 64.0, 147.6], yaw=-25, n=3, l=1.2)],
}

# ---------------------------------------------------------------- 2: the lower hall of the Venomous caves (T-043)
CENT = dict(
    lair=[-854, 62, -236], arena=[-861, 62, -243, -846, 65, -228], inset=2, feet=62, elite=[-853.5, 62, -240.5],
    clues=[[-842, 73, -194], [-839, 62, -213], [-843, 62, -219], [-850, 62, -225]],
    path=[[-845, -192, 73], [-839, -201, 73], [-839, -211, 62], [-843, -219, 62], [-850, -225, 62], [-853, -229, 62]],
    fire=[-845, 73, -190])
CENT_PROPS = {
    1: [dict(k="block", b="minecraft:lantern[hanging=false]", at=[-841.2, 73.0, -193.6], q="lie", s=[1.0, 0.45, 1.0]), dict(k="boot", at=[-842.4, 73.0, -192.9], yaw=-60)],
    2: [dict(k="hole", at=[-838.6, 62.0, -212.0], r=0.8), dict(k="hole", at=[-840.4, 62.0, -213.6], r=0.55)],
    3: [dict(k="furrow", at=[-843.0, 62.0, -218.0], yaw=70, l=2.6)],
    4: [dict(k="hole", at=[-849.4, 62.0, -225.8], r=0.7)],
}

# ---------------------------------------------------------------- 3: the southern shore of the Black Lake (T-043)
MAIDEN = dict(
    lair=[-944, 51, -213], frm=[[-944, 51, -213], [-951, 51, -213], [-937, 51, -215]], wy=52, feet=53,
    shore=[-951, -196, -890, -191],                            # the dry ground between the water and the wall
    lake=[-956, -222, -889, -197],                             # the water she keeps to
    keep=[[-923.5, -227.5, 12], [-919, -219, 8], [-916, -213, 7], [-912, -205, 7], [-912, -201, 6], [-929.5, -194.5, 6]],   # x z r: the stone, the hidden bridge, the bonfire 15
    circle=[-937, 53, -194], r=3, candles=2.6,
    clues=[[-900, 53, -194], [-916, 53, -194], [-934, 53, -193], [-941, 53, -194]],
    path=[[-900, -194], [-916, -194], [-934, -193], [-941, -194]],
    oar=[-942.2, 53.5, -193.0], ribbon=[-942.35, 54.35, -193.0], boat=[-946, -194, -940, -190],
    liv_shore=[-935.5, 53, -191.5, 20], liv_vale=[-911.5, 81, -61.5, 45], keeper=[-909.5, 81, -57.5], font=[-914.5, 81, -58.5],
    fire=[-930, 53, -195], grate=[-921, 53, -190])
MAIDEN_PROPS = {
    2: [dict(k="cloth", at=[-915.3, 53.0, -192.6], yaw=25)],
    4: [dict(k="oar", at=[-942.2, 53.5, -193.0], yaw=0)],
}
