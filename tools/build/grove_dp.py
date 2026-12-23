"""T-030: the datapack part of the Mushroom Grove of the Advisor, written by tools/build/r1_grove.py: function/grove/gen/*, dialog/grove/*
(the face templates structure/grove/*.nbt are written by r1_grove.py itself). Generated, do not edit. The hand-written logic:
function/grove/*.mcfunction.

Scores (objective le.grv): #ap the point the Advisor should be at (0 day: the armchair by the hearth, 1 night: the observatory, 2 the
west arch of the Circle of the Weepers, 3 pinned by grove/advisor_here; T-046: 4 by the bonfire 13 of Р2, 5 the platform of the Chalice), #cur the point of the live Advisor (-1 none yet), #agen the
generation of his entities (an entity of another generation - a double from a chunk that was not loaded - goes), #miss seconds he was
missing at his point, #pin (1: grove/advisor_here, no moves), #met the generation of the acquaintances (grove/reset: +1), #t the loop
counter. Entities: the mannequin (le.advisor), its seat (armor stand marker le.aseat, day), the click box (interaction le.advtalk), the
pipe on the armrest (item display le.advpipe, night): all le.advent with le.agen = #agen. Players: le.atrig (trigger: 1 menu, 2 the
castle, 3 the maze, 4 the pale garden, 5 the fens, 6 the Weepers, 7 about him; T-046, in Р2: 8 the spring, 9 the black water, 10 the harbor,
11 the island, 12 the chalice), tag le.amet + le.ametg = #met (met him)."""
import json, os

def tx(t, color="white", italic=False): return {"text": t, "color": color, "italic": italic}
NAME = "Советчик"
SKIN = "last_ember:entity/advisor"
PIPE = '{id:"minecraft:stick",count:1,components:{"minecraft:item_model":"last_ember:advisor_pipe"}}'
DLG = {   # HQ T-030, 4: word for word
    "intro": "А, Несущие. Заходите, у огня тепло. Зовите меня Советчиком: я советую, больше ничего не умею. Уголь у вас совсем тусклый. Это поправимо. В Доле четыре вещи, которые помнят огонь. Отнесите их Плакальщицам — и Уголь вспомнит, каким был.",
    "menu_day": "Спрашивайте. Трубка ещё долго не погаснет.",
    "menu_night": "Тише. Смотрю на звёзды. Их стало меньше, чем было, когда я был молод. Спрашивайте.",
    "castle": "Король за озером на востоке спит и никого не пускает. Колоссы у воды помнят только своих. Спросите того, кто хоронит рыцарей у Брода: он знает, чью руку они помнят.",
    "maze": "Живая изгородь на севере перестраивается, пока вы внутри. Не спорьте с ней. Статуи в тупиках смотрят вслед тому, кто уходит. Куда смотрят — туда и идите.",
    "garden": "В бледном саду на северо-востоке деревья не любят шума. Ходите тихо. У сада шесть сердец. Когда уснёт последнее, уснёт и сад.",
    "fens": "В топях на юге живут три сестры. Венец отдадут за услугу, но служить можно только одной. Две другие не простят. Выбирайте, с кем вам дальше жить.",
    "weepers": "Плакальщицы на севере всё ждут тех, кто не вернулся. Положите четыре вещи на камни, и пусть Несущий стоит рядом. Тогда они перестанут плакать.",
    "self": "Я? Старик с трубкой. Сижу здесь дольше, чем стоит этот лес. Здесь тепло, и отсюда хорошо видно.",
    "circle": "Все четыре у вас. Кладите на камни, по одной на каждый. Несущий пусть стоит рядом, шагах в десяти, не дальше. Они долго ждали. Не заставляйте ждать ещё.",
    "after": "Плакальщицы замолчали. Дол темнеет, а здесь всё так же тепло. Не спрашивайте почему. Идите дальше. Я догоню.",
    # HQ T-046, 5: word for word
    "after2": "Воды сошлись, я слышал отсюда. На севере открыли ворота. Там холодно. Одевайтесь теплее, чем кажется нужным.",
    "r2": "Я же говорил, догоню. Спрашивайте.",
    "r2_spring": "На севере есть мост над пустотой. Ветер там дует не всегда, вы его услышите. За мостом капает вода, и её надо дождаться.",
    "r2_black": "Под горой лежит вода, которая ничего не отражает. Лодке там не рады. А дорога есть, её просто не видно.",
    "r2_harbor": "В порту подняли то, что лучше было оставить на дне. Дыхания хватит, если не жадничать.",
    "r2_isle": "Туман у острова не пробить. Он пускает тех, кто несёт с собой воду из купели. Одной склянки хватит на всех.",
    "r2_chalice": "Над озером, на уступе. Две воды текут к ней и не доходят. Им не хватает вас.",
    "chalice": "Светлое к светлому, тёмное к тёмному. Камни подскажут. Несущий пусть встанет рядом. И не отводите глаз, такого давно никто не видел.",
}
TOPICS = [(2, "castle", "О замке"), (3, "maze", "О лабиринте"), (4, "garden", "О бледном саде"), (5, "fens", "О топях"), (6, "weepers", "О Плакальщицах"), (7, "self", "О тебе")]
TOPICS2 = [(8, "r2_spring", "О роднике"), (9, "r2_black", "О чёрной воде"), (10, "r2_harbor", "О порте"), (11, "r2_isle", "Об острове"), (12, "r2_chalice", "О чаше")]
KEYS2 = ["drop_source", "shell_sea_gods", "stone_black_water", "anchor_drowned"]      # the four keys of chapter II
# T-046: his two points in Р2 (the blocks there are checked by tools/build/chalice_check.py: r1_grove.py runs before Р2 is built)
R2_FIRE = (-909, 81, -35, 129.8)             # the south-eastern corner of the pad of the bonfire 13, looking at the fire
R2_CHALICE = (-950, 109, -184, 131.2)        # the platform of Altar II, looking at the middle
KEYS = ["signet_king", "tear_creaker", "crown_witches", "thread_labyrinth"]       # the four keys of chapter I (altars/keys.txt)
CIRCLE = (-442, 111, -185, -90.0)            # T-023: storage last_ember:r1 m.weepers_advisor (checked against the weepers markers below)
BOOK = ["Звёзды над Долом, видные из рощи. В год первых Несущих — шестьдесят. В год Ордена Ясеня — тридцать одна. Нынче — девять.",
        "Гаснут не они. Гаснет тот, кто на них смотрит.",
        "Эти дойдут дальше прошлых. Посмотрим."]

def book_nbt():
    pg = ",".join('{raw:"%s"}' % p.replace('"', '\\"') for p in BOOK)
    return '{Book:{id:"minecraft:written_book",count:1,components:{"minecraft:written_book_content":{title:{raw:"Счёт звёзд"},author:"Советчик",pages:[%s]}}}}' % pg

def circle_point(root):
    """the point of T-023 (the markers of the Circle write it into the storage): read from the generated function, never guessed"""
    import re
    t = open(os.path.join(root, "datapack/data/last_ember/function/weepers/gen/markers.mcfunction"), encoding="utf-8").read()
    m = re.search(r"m\.weepers_advisor set value \{pos:\[(-?\d+),(-?\d+),(-?\d+)\],yaw:(-?[\d.]+)f\}", t)
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)), float(m.group(4)))

def run(meta):
    import r1_grove as R
    ROOT, DP = R.ROOT, R.DP
    GEN = os.path.join(DP, "function/grove/gen"); os.makedirs(GEN, exist_ok=True)
    for f in os.listdir(GEN):
        if f.endswith(".mcfunction"): os.remove(os.path.join(GEN, f))
    hdr = "# generated by tools/build/r1_grove.py (grove_dp.py): "
    def w(name, lines): open(os.path.join(GEN, name + ".mcfunction"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    cx, cz, r = meta["centre"]
    ch = meta["chair"]; ng = meta["night"]; cp = circle_point(ROOT)
    # the points: (mannequin x y z yaw, seat?) - the seat: an armor stand marker 0.6 above the stair block, the mannequin rides it
    PTS = {0: ("day", ch[0] + 0.5, ch[1] + 0.0, ch[2] + 0.5, 180.0, True),
           1: ("night", ng[0] + 0.5, ng[1], ng[2] + 0.5, -90.0, False),
           2: ("circle", cp[0] + 0.5, cp[1], cp[2] + 0.5, cp[3], False),
           4: ("r2_fire", R2_FIRE[0] + 0.5, R2_FIRE[1], R2_FIRE[2] + 0.5, R2_FIRE[3], False),
           5: ("r2_chalice", R2_CHALICE[0] + 0.5, R2_CHALICE[1], R2_CHALICE[2] + 0.5, R2_CHALICE[3], False)}
    meta["advisor_points"] = {v[0]: [v[1], v[2], v[3], v[4]] for v in PTS.values()}
    MAN = ('{Tags:["le.npc","le.keep","le.noelite","le.advisor","le.advent","le.advnew"],profile:{texture:"%s"},CustomName:{text:"%s",color:"gold"},'
           'CustomNameVisible:1b,hide_description:1b,immovable:1b,Invulnerable:1b,Silent:1b,PersistenceRequired:1b,Rotation:[%.1ff,0f]%s}')
    def put(k):
        nm, x, y, z, yaw, seat = PTS[k]
        hand = ",equipment:{mainhand:%s}" % PIPE if k != 1 else ""
        L = [hdr + "the Advisor to his point: %s (a new generation: the old entities go wherever they are, now or when their chunk loads)" % nm,
             "scoreboard players add #agen le.grv 1", "kill @e[tag=le.advent]"]
        if seat:
            L.append('summon minecraft:armor_stand %.2f %.2f %.2f {Tags:["le.aseat","le.advent","le.advnew"],Invisible:1b,Marker:1b,NoGravity:1b,Invulnerable:1b,Rotation:[%.1ff,0f]}' % (x, y + 0.6, z, yaw))
            L.append("summon minecraft:mannequin %.2f %.2f %.2f %s" % (x, y + 0.6, z, MAN % (SKIN, NAME, yaw, hand)))
            L.append("ride @e[type=minecraft:mannequin,tag=le.advnew,limit=1] mount @e[type=minecraft:armor_stand,tag=le.advnew,limit=1]")
            L.append('summon minecraft:interaction %.2f %.2f %.2f {Tags:["le.advtalk","le.advent","le.advnew"],width:1.0f,height:1.7f,response:1b}' % (x, y, z))
        else:
            L.append("summon minecraft:mannequin %.2f %.2f %.2f %s" % (x, y, z, MAN % (SKIN, NAME, yaw, hand)))
            L.append('summon minecraft:interaction %.2f %.2f %.2f {Tags:["le.advtalk","le.advent","le.advnew"],width:0.9f,height:2.0f,response:1b}' % (x, y, z))
        if k == 1:     # night: the pipe lies on the armrest
            a = meta["armrest"]
            L.append('summon minecraft:item_display %.2f %.2f %.2f {Tags:["le.advpipe","le.advent","le.advnew"],item:%s,transformation:{left_rotation:[0.7071f,0f,0f,0.7071f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.55f,0.55f,0.55f]},Rotation:[30f,0f]}' % (a[0] + 0.5, a[1] + 1.03, a[2] + 0.5, PIPE))
        L += ["scoreboard players operation @e[tag=le.advnew] le.agen = #agen le.grv", "tag @e[tag=le.advnew] remove le.advnew",
              "scoreboard players set #cur le.grv %d" % k, "scoreboard players set #miss le.grv 0"]
        w("put_%s" % nm, L)
    for k in PTS: put(k)
    def near(k, d=12): nm, x, y, z, yaw, seat = PTS[k]; return "@a[gamemode=!spectator,x=%.1f,y=%.1f,z=%.1f,distance=..%d]" % (x, y, z, d)
    def loaded(k): nm, x, y, z, yaw, seat = PTS[k]; return "if loaded %d %d %d" % (int(x // 1), int(y), int(z // 1))
    # moves: only when nobody is within 12 of the old and of the new point (HQ T-030, 3); the new point must be loaded
    L = [hdr + "the Advisor should be at #ap, is at #cur: move when the new point is loaded and nobody is within 12 of either point"]
    for k in PTS:
        L.append("execute if score #ap le.grv matches %d %s unless entity %s run function last_ember:grove/gen/move_%s" % (k, loaded(k), near(k), PTS[k][0]))
        M = [hdr + "to %s, unless somebody is by the old point" % PTS[k][0]]
        for j in PTS:
            if j != k: M.append("execute if score #cur le.grv matches %d if entity %s run return 0" % (j, near(j)))
        M.append("function last_ember:grove/gen/put_%s" % PTS[k][0])
        w("move_%s" % PTS[k][0], M)
    w("try_move", L)
    # missing: the mannequin or its click box not at the point for 2 s in a row (the entities of a chunk load a little after its blocks)
    L = [hdr + "every second: the Advisor of this generation is at his point (else, after 2 s, a new one)", "scoreboard players set #here le.grv 1"]
    for k in PTS:
        nm, x, y, z, yaw, seat = PTS[k]
        L.append("execute if score #cur le.grv matches %d %s unless entity @e[type=minecraft:mannequin,tag=le.advisor,x=%.2f,y=%.2f,z=%.2f,distance=..1.5] run scoreboard players set #here le.grv 0" % (k, loaded(k), x, y + 0.5, z))
        L.append("execute if score #cur le.grv matches %d %s unless entity @e[type=minecraft:interaction,tag=le.advtalk,x=%.2f,y=%.2f,z=%.2f,distance=..1.5] run scoreboard players set #here le.grv 0" % (k, loaded(k), x, y + 0.5, z))
    L.append("execute if score #here le.grv matches 1 run scoreboard players set #miss le.grv 0")
    L.append("execute if score #here le.grv matches 0 run scoreboard players add #miss le.grv 1")
    for k in PTS:
        L.append("execute if score #miss le.grv matches 2.. if score #cur le.grv matches %d %s run function last_ember:grove/gen/put_%s" % (k, loaded(k), PTS[k][0]))
    L.append("execute if score #cur le.grv matches -1 run function last_ember:grove/gen/try_move")
    w("check_here", L)
    # the circle rule: all four keys of chapter I taken (got:1b), chapter I not done
    w("circle_rule", [hdr + "#ap = 2 when every key of chapter I was taken and the chapter is not done (HQ T-030, 3)",
                      "execute if score #chapters le.alt matches 0 " + " ".join("if data storage last_ember:keys k.%s{got:1b}" % k for k in KEYS) + " run scoreboard players set #ap le.grv 2"])
    w("r2_rule", [hdr + "T-046: chapter I done, chapter II not: #ap = 4 while a living player is in Р2, 5 when every key of chapter II was taken",
                  "execute unless score #chapters le.alt matches 1 run return 0", "execute if score #r2 le.reg matches 1 run scoreboard players set #ap le.grv 4",
                  "execute " + " ".join("if data storage last_ember:keys k.%s{got:1b}" % k for k in KEYS2) + " run scoreboard players set #ap le.grv 5"])
    # smoke of the pipe (every 2 s, a player within 24) - by the head: sitting lower
    w("smoke", [hdr + "the smoke of the pipe by the Advisor's head (day: sitting, circle: standing; at night the pipe lies on the armrest)",
                "execute if score #cur le.grv matches 0 as @e[type=minecraft:mannequin,tag=le.advisor,limit=1] at @s if entity @a[distance=..24] run particle minecraft:campfire_cosy_smoke ^-0.25 ^1.25 ^0.45 0.02 0.04 0.02 0.003 1",
                "execute if score #cur le.grv matches 2..5 as @e[type=minecraft:mannequin,tag=le.advisor,limit=1] at @s if entity @a[distance=..24] run particle minecraft:campfire_cosy_smoke ^-0.25 ^1.5 ^0.45 0.02 0.04 0.02 0.003 1",
                "execute if score #cur le.grv matches 0 as @e[type=minecraft:mannequin,tag=le.advisor,limit=1] at @s if entity @a[distance=..24] run particle minecraft:smoke ^-0.25 ^1.3 ^0.45 0.01 0.02 0.01 0.0 1",
                "execute if score #cur le.grv matches 2..5 as @e[type=minecraft:mannequin,tag=le.advisor,limit=1] at @s if entity @a[distance=..24] run particle minecraft:smoke ^-0.25 ^1.55 ^0.45 0.01 0.02 0.01 0.0 1"])
    # players near the grove (the loop works only then): the circle r 45 + 32, or the circle point within 48
    w("near", [hdr + "#near = players near the grove or near the Advisor's points by the Circle and in Р2",
               "execute store result score #near le.grv if entity @a[x=%d,y=%d,z=%d,distance=..%d]" % (cx, 130, cz, r + 48),
               "execute if score #near le.grv matches 0 store result score #near le.grv if entity @a[x=%d,y=%d,z=%d,distance=..64]" % (cp[0], cp[1], cp[2])] +
              ["execute if score #near le.grv matches 0 store result score #near le.grv if entity @a[x=%d,y=%d,z=%d,distance=..64]" % p[:3] for p in (R2_FIRE, R2_CHALICE)])
    # the decor entities (once): the maps on the table, a map on the wall, the open books, the spyglass of the observatory
    tb = meta["table"]; sp = meta["spyglass"]
    D = [hdr + "the decor entities of the house (once; all le.gdeco): 2 maps on the table, 1 on the wall, 2 open books, the spyglass"]
    for k, (x, y, z) in enumerate(tb):       # one map a table (T-041: two frames stood in one point)
        D.append('summon minecraft:item_frame %d.5 %.3f %d.5 {Tags:["le.gdeco"],Facing:1b,Fixed:1b,Invulnerable:1b,Invisible:0b,ItemRotation:%db,Item:{id:"minecraft:map",count:1}}' % (x, y + 1.0, z, k))
    fx, fy, fz = tb[0][0] + 1, tb[0][1] + 2, tb[0][2]
    D.append('summon minecraft:item_frame %d.5 %d.5 %d.5 {Tags:["le.gdeco"],Facing:4b,Fixed:1b,Invulnerable:1b,Item:{id:"minecraft:map",count:1}}' % (fx - 1, fy, fz))
    for k, (x, y, z) in enumerate(tb):
        D.append('summon minecraft:item_display %d.5 %.3f %d.5 {Tags:["le.gdeco"],item:{id:"minecraft:writable_book",count:1},transformation:{left_rotation:[0.7071f,0f,0f,0.7071f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.5f,0.5f,0.5f]},Rotation:[%df,0f]}' % (x, y + 1.05, z, 20 + 50 * k))
    D.append('summon minecraft:item_display %d.5 %.2f %d.5 {Tags:["le.gdeco"],item:{id:"minecraft:spyglass",count:1},transformation:{left_rotation:[0f,0f,0.38f,0.92f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.9f,0.9f,0.9f]},Rotation:[-90f,0f]}' % (sp[0], sp[1] + 0.45, sp[2]))
    w("deco", D)
    hx, hy, hz = meta["house"][0], meta["L"], meta["house"][1]
    w("deco_check", [hdr + "every second (the house loaded): the decor entities once (they are part of the house)",
                     "execute if loaded %d %d %d unless entity @e[type=minecraft:item_display,tag=le.gdeco,x=%d,y=%d,z=%d,distance=..16] run function last_ember:grove/gen/deco" % (hx, hy, hz, hx, hy + 6, hz)])
    # the 2 bees of the garden (tag le.gbee, kept in the nest's entity data): one strayed > 40 comes back to the nest (its hive again), one
    # missing (nest + out < 2) is born at the nest, a third (one from a chunk loaded late) goes
    nx_, ny_, nz_ = meta["garden"]["nest"]
    w("bees", [hdr + "every second (the garden loaded): the two bees of the nest",
               "execute unless loaded %d %d %d run return 0" % (nx_, ny_, nz_),
               "execute store result score #bn le.grv run data get block %d %d %d bees" % (nx_, ny_, nz_),
               "execute store result score #be le.grv if entity @e[type=minecraft:bee,tag=le.gbee]",
               "scoreboard players operation #bn le.grv += #be le.grv",
               'execute if score #bn le.grv matches ..1 run summon minecraft:bee %.1f %d %.1f {Tags:["le.gbee"],PersistenceRequired:1b,hive_pos:[I;%d,%d,%d]}' % (nx_ + 1.5, ny_, nz_ + 0.5, nx_, ny_, nz_),
               "execute as @e[type=minecraft:bee,tag=le.gbee] unless entity @s[x=%d,y=%d,z=%d,distance=..40] run function last_ember:grove/gen/bee_home" % (nx_, ny_, nz_),
               "execute if score #bn le.grv matches 3.. run kill @e[type=minecraft:bee,tag=le.gbee,sort=furthest,limit=1,x=%d,y=%d,z=%d]" % (nx_, ny_, nz_)])
    w("bee_home", [hdr + "a strayed bee of the garden back by its nest, the nest its hive again",
                   "tp @s %.1f %d %.1f" % (nx_ + 1.5, ny_, nz_ + 0.5), "data modify entity @s hive_pos set value [I;%d,%d,%d]" % (nx_, ny_, nz_)])
    # the faces: open / closed (admin, for the ending)
    for st in ("open", "closed"):
        w("faces_%s" % st, [hdr + "the 6 faces in the poplars: %s (the chunks must be loaded)" % st] +
          ["place template last_ember:grove/face_%d_%s %d %d %d" % (f["k"], st, f["origin"][0], f["origin"][1], f["origin"][2]) for f in meta["faces"]])
    w("faces_count", [hdr + "#fo = faces with open eyes (verdant froglight in an eye cell)", "scoreboard players set #fo le.grv 0"] +
      ["execute if block %d %d %d minecraft:verdant_froglight run scoreboard players add #fo le.grv 1" % tuple(eye_cell(f)) for f in meta["faces"]])
    # ------------------------------------------------------------------ dialogs (read at the server start only)
    DD = os.path.join(DP, "dialog/grove"); os.makedirs(DD, exist_ok=True)
    for f in os.listdir(DD): os.remove(os.path.join(DD, f))
    def dump(name, o): json.dump(o, open(os.path.join(DD, name + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    def msg(t): return {"type": "minecraft:plain_message", "contents": tx(t), "width": 300}
    def btn(label, n, color="green"): return {"label": tx(label, color), "width": 200, "action": {"type": "minecraft:run_command", "command": "trigger le.atrig set %d" % n}}
    title = tx(NAME, "gold")
    leave = {"label": tx("Пойдём", "gray"), "width": 150}
    def multi(name, text, buttons):
        dump(name, {"type": "minecraft:multi_action", "title": title, "body": [msg(text)], "can_close_with_escape": True, "pause": False,
                    "after_action": "close", "columns": 2 if len(buttons) > 3 else 1, "actions": buttons, "exit_action": leave})
    def notice(name, text, label, n=None):
        a = {"label": tx(label, "green" if n else "gray"), "width": 150}
        if n: a["action"] = {"type": "minecraft:run_command", "command": "trigger le.atrig set %d" % n}
        dump(name, {"type": "minecraft:notice", "title": title, "body": [msg(text)], "can_close_with_escape": True, "pause": False, "action": a})
    multi("intro", DLG["intro"], [btn("Расспросить", 1)])
    for nm in ("menu_day", "menu_night"): multi(nm, DLG[nm], [btn(lbl, n) for (n, key, lbl) in TOPICS])
    for (n, key, lbl) in TOPICS: notice(key, DLG[key], "Ещё", 1)
    notice("circle", DLG["circle"], "Пойдём")
    multi("after", DLG["after"], [btn("О тебе", 7)])
    multi("after2", DLG["after2"], [btn("О тебе", 7)])
    multi("r2", DLG["r2"], [btn(lbl, n) for (n, key, lbl) in TOPICS2])
    for (n, key, lbl) in TOPICS2: notice(key, DLG[key], "Ещё", 1)
    notice("chalice", DLG["chalice"], "Пойдём")
    meta["dialogs"] = sorted(os.listdir(DD))

def eye_cell(f):
    import grove_build as GB
    dx, dz = GB.DXZ[f["side"]]; px, pz = -dz, dx
    return [f["x"] + dx + px, f["y"] + 5, f["z"] + dz + pz]

def eye_front(f):
    """the cell in front of the eye (the fold of the closed face)"""
    import grove_build as GB
    dx, dz = GB.DXZ[f["side"]]; e = eye_cell(f)
    return [e[0] + dx, e[1], e[2] + dz]
