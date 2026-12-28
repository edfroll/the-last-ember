"""T-035: the datapack part of the swords of the fallen Bearers of R1 and of the Burnt Watchtower, written by tools/build/r1_landmarks.py
(tools/build/landmarks_dp_only.py: from server/build/r1/landmarks.json only): function/swords/gen/*, advancement swords/note (hand
written), dialog/swords/note_<n>.

T-042: the swords of Р2 come from a second file, tools/build/valley_swords.json (committed; the step of the place writes it, the same fields):
sword 6 on the saddle (tools/build/r2_valley.py). They are added to the ones of Р1 in run(); their entities have a generation of their own,
the numbers, tags and generation of the swords of Р1 do not change. The points of Р2 are looked at only while #r2 le.reg is 1.

Points (meta["swords"]): n 1 the Sword in the Poplars, 2 the Hill of Three Swords (T-027), 3 the sword by the pier (T-028), 4 the sword
of the Dragon Ridge (T-031), 5 the Burnt Watchtower (a note only, no echo). Each note: an item_display of paper pressed under a stone
(block_display) + an interaction 0.6 x 0.4 (tags le.snote, le.sn<n>); a click opens dialog swords/note_<n> (score le.swin = n).
Decoration entities (the three helmets in the poplars, the spyglass on the parapet): item_display with tags le.sdeco, le.sd<k>.
All are summoned by the datapack when their chunk is loaded (swords/gen/ents_<site> from swords/loop while a player is near) and
deduplicated by count; they carry the generation tag le.sg<G> (G from their positions): an entity of another generation is removed.

Scores (objective le.sw, fake players):
  #e<n>   the echo of sword n: 0 idle, else 1 + ticks since it started (+5 every 5 ticks); lines at 6, 76, 146, 216, the end at 286
  #cd<n>  the cooldown of the repeat (ticks, 600 = 30 s from the start of an echo, -10 every loop)
  #run    some echo is running (swords/tick reschedules itself every 5 ticks while it is 1); #tk 1 = the tick chain is scheduled
  le.ssn  (player) loops of 10 ticks in a row the player sneaked within 3 of an echo point (5 = 2 s at least)
  le.swin (player) the last note window shown (1..5), for the tests
Tags: le.echo<n> the player heard echo n once (the first visit plays it by itself only once); le.el<n> the player is listening to the
echo n now (removed beyond 16, at its end and at the server start)."""
import json, math, os, zlib

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DP = os.path.join(ROOT, "datapack/data/last_ember")
GEN = os.path.join(DP, "function/swords/gen")
DLG = os.path.join(DP, "dialog/swords")

TITLES = {1: "Записка под камнем", 2: "Записка у плиты", 3: "Записка у воды", 4: "Записка у головы", 5: "Записка дозорного", 6: "Записка на седле", 7: "Записка у моста", 8: "Записка у меча", 9: "Записка у подножия", 10: "Записка в кругу", 11: "Записка на льду"}
NOTES = {
    1: "Встали отдохнуть на полдня. Уголь тлеет ровно, Ирме лучше. / Вест говорит, до Плачущих рукой подать, к ночи дойдём. / Я воткнул меч, чтобы было где повесить котелок. / Если кто найдёт — мы ушли на запад. Мы вернёмся за мечом.",
    2: "Мы дошли втроём, и у всех троих был огонь. / Смотритель пустил нас переночевать. Ночью в склепе кто-то ходил. / Утром Уголь был холодный. / Мы не спорили, чей черёд нести. Мы спорили, кто виноват.",
    3: "Остальные пошли через топи, я — к замку, один. / Говорят, короли у воды пропускают своих. / Я поднял Уголь над головой, чтобы они видели. Они видели. / Если найдёшь это — не иди к ним с пустыми руками. Им нужен знак, а не огонь.",
    4: "Мы шли на север, потому что так сказал старший. / Шли по хребту, пока он не кончился головой. / Из пасти виден весь Дол и не виден путь. / Старший говорил, что Стену видно с северного холма, где сгорела дозорная. Я туда не дойду.",
    5: "Третью ночь на Стене огни. Не наши. / Сменщика нет с весны. / Сегодня огни спустились к подножию. / Я зажёг сигнальный, как велено. Пусть видят из Приюта. / Пусть видят и они.",
    6: "Мы вышли на седло к вечеру. Внизу светло, как до всего этого. / Гальд сказал: вот ради чего несли. Никто не ответил. / Если спуститься, придётся нести Уголь дальше. Отсюда можно просто смотреть. / Решили остаться до утра. Это третье утро.",
    7: "Мост начинается от берега, и мы пошли по мосту. / Он ведёт туда, куда смотришь, а не туда, куда надо. / Орм воткнул меч в дно, чтобы держаться. Меч стоит. / Кто пойдёт после — смотри не на столбы. Смотри вверх.",
    8: "На остров пошли трое, я остался с вещами. Туман сошёлся за ними, как дверь. / Лодка вернулась утром. Пустая, вёсла уложены ровно. / Моряки вяжут к мечу канаты, говорят, держит в любой шторм. Пусть вяжут. / Я подожду ещё один прилив.",
    9: "Спустились трое. Лестница упала за нами, и мы даже обрадовались: не надо выбирать. / Рагна дошла до костра первой. Костёр был холодный. / Уголь у Стейна в рукавице. Он говорит, тёплый. Рука у него белая.",
    10: "Нас двенадцать. Торв сказал встать кругом и держать меч в середине, чтобы никто не упал. / Если стоять плечом к плечу, тепло. Было тепло. / Я слева от него. Я ещё пишу, значит, стоим.",
    11: "Ингрид перебежала. Хельг шёл с мечом и с Углём, он тяжелее. / Я слышала, как треснуло, и не обернулась. Потом обернулась. / Меч вмёрз ровно. За рукоять можно было бы вытащить.",
}
ECHO = {
    1: ["Посидим ещё. Ноги не идут.", "Уголь стал тяжёлый. Как камень.", "Мы же только на полдня…", "Слышите? Плачут. Совсем близко."],
    2: ["Твой черёд. Я больше не удержу.", "Не мой. Ты уронил его у склепа.", "Тише. Он слушает из-под земли.", "Тогда понесём вместе. Все трое."],
    3: ["Смотрите. Я несу его. Я свой.", "Почему вы не открываете глаза?", "Знак… у мёртвых был знак…", "Вода холодная. Очень холодная."],
    4: ["Выше. Ещё выше. Отсюда увижу.", "Только Дол. Один Дол во все стороны.", "Где вы все? Я же звал.", "Посплю немного. У него во рту тепло."],
    6: ["Смотрите. Там свет. Настоящий.", "Спустимся завтра. Сегодня посмотрим.", "Ты это вчера говорил.", "И завтра скажу."],
    7: ["Столбы стоят. Значит, тут ходили.", "Дальше досок нет.", "Я на мече постою. Кидай верёвку.", "Верёвка сухая. Почему она сухая?"],
    8: ["Лодка на всех не потянет.", "Значит, один ждёт следующую.", "Следующей не будет.", "Знаю. Греби."],
    9: ["Рагна, зажги.", "Нечем. Давай Уголь.", "Он тёплый. Правда, тёплый.", "Стейн. Разожми руку."],
    10: ["Плечо к плечу. Не садиться.", "Кто перестал петь?", "Все перестали.", "Тогда слушайте. Он идёт по полю."],
    11: ["Ингрид, не беги.", "Лёд белый. Он держит.", "Тут темно. Тут кто-то светит снизу.", "Держи рукоять. Держи."],
}
# who speaks each line (index into the silhouettes of the sword): three voices at swords 1 and 2, the fourth line is the first voice's
SPEAKER = {1: [0, 1, 2, 0], 2: [0, 1, 2, 0], 3: [0, 0, 0, 0], 4: [0, 0, 0, 0], 6: [0, 1, 2, 1], 7: [0, 1, 0, 1], 8: [0, 1, 0, 1], 9: [0, 1, 0, 1], 10: [0, 1, 2, 0], 11: [0, 0, 1, 1]}
STEP = 5                            # swords/tick runs every 5 ticks while an echo runs (70 = 14 steps)
LINE_T = [6, 76, 146, 216]          # ticks of the echo at which the lines come (one every 70 ticks; it starts at 1, +5 a call)
END_T = 286
NEAR = 32                           # the loop looks at a point only with a player this near
AUTO_R, HEAR_R, REP_R = 6, 16, 3
COOLDOWN = 600
SNEAK_N = 5                         # loops of 10 ticks in a row (>= 40 ticks)
PALE = "0.78,0.78,0.8"; BRIGHT = "0.97,0.97,1.0"


def tx(t, color="white", italic=False): return {"text": t, "color": color, "italic": italic}


def generation(meta):
    """T-037b, 2: from the positions only (the notes, the echo points, the silhouettes, the decoration); the measures of the world kept
    with them in meta (`reach`: the cells of the BFS, `dist`, `start`) change when the world has lived and must not change the tag"""
    pos = {k: {f: v[f] for f in ("note", "echo", "ghosts") if f in v} for k, v in meta["swords"].items()}
    s = json.dumps([pos, meta.get("deco", [])], sort_keys=True)
    return zlib.crc32(s.encode()) % 100000


R2_SWORDS = [os.path.join(ROOT, "tools/build/%s_swords.json" % p) for p in ("valley", "black_water", "harbor")]      # T-043: a file per place, each with a generation of its own


R3_SWORDS = [os.path.join(ROOT, "tools/build/silence_swords.json")]      # T-057: the swords 9..11 of Р3, looked at only while #r3 le.reg is 1


def f3(v): return "%.3f" % v


def quat_y(deg):
    a = math.radians(deg) / 2; return [0.0, math.sin(a), 0.0, math.cos(a)]


def qmul(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return [aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw,
            aw * bw - ax * bx - ay * by - az * bz]


def quat_x(deg):
    a = math.radians(deg) / 2; return [math.sin(a), 0.0, 0.0, math.cos(a)]


def quat_z(deg):
    a = math.radians(deg) / 2; return [0.0, 0.0, math.sin(a), math.cos(a)]


def qs(q): return "[%s]" % ",".join("%.4ff" % v for v in q)


def note_summons(n, p, G):
    """the paper flat on the ground (slightly tilted), a small stone on its corner, the interaction round them; p = {x, y, z, yaw}:
    x, z the centre of the sheet, y the top of the ground under it (a slab: .5)"""
    x, y, z, yaw = p["x"], p["y"], p["z"], p.get("yaw", 0)
    tags = '"le.snote","le.sn%d","le.sg%d"' % (n, G)
    rot = qmul(quat_y(-yaw), qmul(quat_x(-90 + 7), quat_z(9)))       # lying flat, lifted a little at one edge
    paper = ('summon minecraft:item_display %s %s %s {Tags:[%s,"le.snd"],item:{id:"minecraft:paper",count:1},item_display:"fixed",'
             'transformation:{left_rotation:%s,right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.55f,0.55f,0.55f]},'
             'view_range:0.6f,brightness:{sky:15,block:0}}' % (f3(x), f3(y + 0.04), f3(z), tags, qs(rot)))
    sr = qmul(quat_y(-yaw + 23), quat_x(11))
    sx, sz = x + 0.17 * math.cos(math.radians(yaw)) , z + 0.17 * math.sin(math.radians(yaw))
    stone = ('summon minecraft:block_display %s %s %s {Tags:[%s,"le.snd"],block_state:"minecraft:cobblestone",'
             'transformation:{left_rotation:%s,right_rotation:[0f,0f,0f,1f],translation:[-0.1f,0f,-0.1f],scale:[0.2f,0.13f,0.2f]},'
             'view_range:0.6f}' % (f3(sx), f3(y + 0.02), f3(sz), tags, qs(sr)))
    inter = 'summon minecraft:interaction %s %s %s {Tags:[%s,"le.sni"],width:0.6f,height:0.4f}' % (f3(x), f3(y), f3(z), tags)
    return [paper, stone, inter]


def deco_summon(k, d, G):
    """d = {kind: helmet_iron|helmet_chain|helmet_leather|spyglass, x, y, z, yaw, pitch, roll, scale}"""
    item = {"helmet_iron": '{id:"minecraft:iron_helmet",count:1}', "helmet_chain": '{id:"minecraft:chainmail_helmet",count:1}',
            "helmet_leather": '{id:"minecraft:leather_helmet",count:1,components:{"minecraft:dyed_color":4271134}}',
            "spyglass": '{id:"minecraft:spyglass",count:1}'}[d["kind"]]
    rot = qmul(quat_y(-d.get("yaw", 0)), qmul(quat_x(d.get("pitch", 0)), quat_z(d.get("roll", 0))))
    sc = d.get("scale", 0.9)
    return ('summon minecraft:item_display %s %s %s {Tags:["le.sdeco","le.sd%d","le.sg%d"],item:%s,item_display:"%s",'
            'transformation:{left_rotation:%s,right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[%sf,%sf,%sf]},view_range:0.8f}'
            % (f3(d["x"]), f3(d["y"]), f3(d["z"]), k, G, item, d.get("display", "head"), qs(rot), sc, sc, sc))


def ghost_draw(pts, speaker, n):
    """the silhouettes of sword n (pale dust in the shape of halluc/shadow: a body and a head), the speaker brighter; forced to the
    listeners only. Two particle commands a figure (every 5 ticks; dust lives 8..40 ticks)"""
    out = []
    for i, (x, y, z) in enumerate(pts):
        c, s1, s2, k = (BRIGHT, 1.5, 1.7, 9) if i == speaker else (PALE, 1.2, 1.4, 7)
        out.append("particle minecraft:dust{color:[%s],scale:%s} %s %s %s 0.17 0.5 0.13 0 %d force @a[tag=le.el%d]" % (c, s1, f3(x), f3(y + 0.85), f3(z), k, n))
        out.append("particle minecraft:dust{color:[%s],scale:%s} %s %s %s 0.1 0.1 0.1 0 2 force @a[tag=le.el%d]" % (c, s2, f3(x), f3(y + 1.85), f3(z), n))
    return out


def run(meta):
    sw = {int(k): v for k, v in meta["swords"].items()}
    deco = meta.get("deco", [])
    G = generation(meta); GN = {n: G for n in sw}; far = set(); far3 = set()
    for f in R2_SWORDS + R3_SWORDS:                              # T-042, T-043
        if not os.path.exists(f): continue
        m2 = json.load(open(f)); g2 = generation(m2)
        for k, v in m2["swords"].items(): sw[int(k)] = v; GN[int(k)] = g2; (far3 if f in R3_SWORDS else far).add(int(k))
    os.makedirs(GEN, exist_ok=True); os.makedirs(DLG, exist_ok=True)
    for f in os.listdir(GEN): os.remove(os.path.join(GEN, f))
    for f in os.listdir(DLG): os.remove(os.path.join(DLG, f))
    files = {}
    def w(name, lines, head=None):
        files[name] = (["# generated by tools/build/landmarks_dp.py (T-035)" + (": " + head if head else "")] + lines)
    OW = "execute in minecraft:overworld "
    # ---- entities: per site (a note with the decoration near it), summoned when loaded, deduplicated, old generations removed
    sites = {}
    for n, s in sw.items():
        sites.setdefault(n, {"pt": s["note"], "notes": [n], "deco": []})
    for k, d in enumerate(deco, 1):
        sites[d["site"]]["deco"].append(k)
    near, near2, near3 = [], [], []
    for n, st in sorted(sites.items()):
        p = st["pt"]; bx, by, bz = int(math.floor(p["x"])), int(math.floor(p["y"])), int(math.floor(p["z"]))
        L = []
        for m in st["notes"]:
            q = sw[m]["note"]
            L.append("execute if loaded %d %d %d unless entity @e[type=minecraft:interaction,tag=le.sn%d] run function last_ember:swords/gen/note_%d"
                     % (int(math.floor(q["x"])), int(math.floor(q["y"])), int(math.floor(q["z"])), m, m))
            w("note_%d" % m, note_summons(m, q, GN[m]), "note %d (paper, stone, click box)" % m)
            for kind in ("interaction", "item_display", "block_display"):
                L += ["execute store result score #c le.sw if entity @e[type=minecraft:%s,tag=le.sn%d]" % (kind, m),
                      "execute if score #c le.sw matches 2.. as @e[type=minecraft:%s,tag=le.sn%d,limit=1] run tag @s add le.sone" % (kind, m),
                      "execute if score #c le.sw matches 2.. run kill @e[type=minecraft:%s,tag=le.sn%d,tag=!le.sone]" % (kind, m),
                      "tag @e[type=minecraft:%s,tag=le.sone] remove le.sone" % kind]
        for k in st["deco"]:
            d = deco[k - 1]
            L.append("execute if loaded %d %d %d unless entity @e[type=minecraft:item_display,tag=le.sd%d] run %s"
                     % (int(math.floor(d["x"])), int(math.floor(d["y"])), int(math.floor(d["z"])), k, deco_summon(k, d, G)))
            L += ["execute store result score #c le.sw if entity @e[type=minecraft:item_display,tag=le.sd%d]" % k,
                  "execute if score #c le.sw matches 2.. as @e[type=minecraft:item_display,tag=le.sd%d,limit=1] run tag @s add le.sone" % k,
                  "execute if score #c le.sw matches 2.. run kill @e[type=minecraft:item_display,tag=le.sd%d,tag=!le.sone]" % k,
                  "tag @e[type=minecraft:item_display,tag=le.sone] remove le.sone"]
        L.append("kill @e[type=#last_ember:swords_ents,tag=le.snote,tag=!le.sg%d,distance=..64]" % GN[n])
        L.append("kill @e[type=minecraft:item_display,tag=le.sdeco,tag=!le.sg%d,distance=..64]" % GN[n])
        w("ents_%d" % n, L, "the entities of site %d (as the loop at its note, a player within %d)" % (n, NEAR))
        (near3 if n in far3 else near2 if n in far else near).append(OW + "positioned %s %s %s if entity @a[distance=..%d] run function last_ember:swords/gen/ents_%d" % (f3(p["x"]), f3(p["y"]), f3(p["z"]), NEAR + 16, n))
    # ---- echo points
    for n, s in sorted(sw.items()):
        if "echo" not in s: continue
        e = s["echo"]; ex, ey, ez = e["x"] + 0.5, e["y"], e["z"] + 0.5
        pos = "positioned %s %s %s" % (f3(ex), f3(ey), f3(ez))
        (near3 if n in far3 else near2 if n in far else near).append(OW + "%s if entity @a[distance=..%d] run function last_ember:swords/gen/p%d" % (pos, NEAR, n))
        w("p%d" % n, [
            "# as the loop, at the echo point %d (a player within %d)" % (n, NEAR),
            "scoreboard players add @a[distance=..%d,predicate=last_ember:sneaking,gamemode=!spectator] le.ssn 1" % REP_R,
            "execute if score #e%d le.sw matches 0 if entity @a[distance=..%d,tag=!le.echo%d,gamemode=!spectator,gamemode=!creative] run function last_ember:swords/gen/auto_%d" % (n, AUTO_R, n, n),
            "execute if score #e%d le.sw matches 0 if score #cd%d le.sw matches ..0 if entity @a[distance=..%d,scores={le.ssn=%d..},gamemode=!spectator] run function last_ember:swords/gen/rep_%d" % (n, n, REP_R, SNEAK_N, n),
            "execute if score #cd%d le.sw matches 1.. run scoreboard players remove #cd%d le.sw 10" % (n, n)])
        w("auto_%d" % n, ["# the first visit: everybody within %d who has not heard it" % HEAR_R,
                          "tag @a[distance=..%d,tag=!le.echo%d,gamemode=!spectator] add le.el%d" % (HEAR_R, n, n),
                          "tag @a[tag=le.el%d] add le.echo%d" % (n, n), "function last_ember:swords/gen/start_%d" % n])
        w("rep_%d" % n, ["# a player sneaked by the sword for 2 s: again for everybody within %d" % HEAR_R,
                         "tag @a[distance=..%d,gamemode=!spectator] add le.el%d" % (HEAR_R, n),
                         "scoreboard players set @a[distance=..%d] le.ssn 0" % REP_R, "function last_ember:swords/gen/start_%d" % n])
        w("start_%d" % n, ["scoreboard players set #e%d le.sw 1" % n, "scoreboard players set #cd%d le.sw %d" % (n, COOLDOWN),
                           "scoreboard players add #starts le.sw 1", "scoreboard players set #run le.sw 1",
                           "execute unless score #tk le.sw matches 1 run function last_ember:swords/tick_start"])
        # the tick of the echo (every 2 ticks while it runs)
        pts = [(g[0], g[1], g[2]) for g in s["ghosts"]]
        T = ["scoreboard players add #e%d le.sw %d" % (n, STEP),
             "# listeners beyond %d (or in another dimension) drop out" % HEAR_R,
             "tag @a[tag=le.el%d] add le.elx" % n,
             OW + "%s run tag @a[tag=le.elx,distance=..%d] remove le.elx" % (pos, HEAR_R),
             "tag @a[tag=le.elx] remove le.el%d" % n, "tag @a remove le.elx",
             "execute unless entity @a[tag=le.el%d] run return run function last_ember:swords/gen/stop_%d" % (n, n)]
        for i, t in enumerate(LINE_T): T.append("execute if score #e%d le.sw matches %d run function last_ember:swords/gen/l%d_%d" % (n, t, n, i + 1))
        for i, t in enumerate(LINE_T):
            hi = LINE_T[i + 1] - 1 if i + 1 < len(LINE_T) else END_T - 1
            T.append("execute if score #e%d le.sw matches %d..%d run function last_ember:swords/gen/g%d_%d" % (n, t, hi, n, SPEAKER[n][i]))
        T += ["execute if score #e%d le.sw matches %d.. run return run function last_ember:swords/gen/end_%d" % (n, END_T, n),
              "scoreboard players set #run le.sw 1"]
        w("e%d" % n, T, "the echo of sword %d, every %d ticks while it runs" % (n, STEP))
        for i, line in enumerate(ECHO[n]):
            js = json.dumps({"text": "«%s»" % line, "color": "gray", "italic": True}, ensure_ascii=False)
            w("l%d_%d" % (n, i + 1), ["scoreboard players set @a[tag=le.el%d] le.line 3" % n, "title @a[tag=le.el%d] actionbar %s" % (n, js),
                                      "execute as @a[tag=le.el%d] at @s run playsound last_ember:sfx.mind.whisper player @s ~ ~ ~ 0.4 1" % n,
                                      "scoreboard players set #line%d le.sw %d" % (n, i + 1)])
        for sp in sorted(set(SPEAKER[n])):
            w("g%d_%d" % (n, sp), ghost_draw(pts, sp, n) + ["scoreboard players add #draw%d le.sw 1" % n, "scoreboard players set #spk%d le.sw %d" % (n, sp + 1)],
              "the silhouettes of sword %d, voice %d brighter" % (n, sp + 1))
        D = []
        for (x, y, z) in pts:
            D += ["particle minecraft:soul %s %s %s 0.2 0.6 0.2 0.02 10 force @a[tag=le.el%d]" % (f3(x), f3(y + 1.0), f3(z), n),
                  "particle minecraft:white_ash %s %s %s 0.3 0.7 0.3 0.01 40 force @a[tag=le.el%d]" % (f3(x), f3(y + 1.0), f3(z), n)]
        w("end_%d" % n, ["# after the last line: the silhouettes fall apart"] + D + ["scoreboard players add #ends%d le.sw 1" % n, "function last_ember:swords/gen/stop_%d" % n])
        w("stop_%d" % n, ["scoreboard players set #e%d le.sw 0" % n, "scoreboard players set #line%d le.sw 0" % n, "tag @a remove le.el%d" % n])
    if near2:
        w("near_r2", near2, "the points of Р2 (a living player is in Р2)")
        near.append("execute if score #r2 le.reg matches 1 run function last_ember:swords/gen/near_r2")
    if near3:
        w("near_r3", near3, "T-057: the points of Р3 (a living player is in Р3)")
        near.append("execute if score #r3 le.reg matches 1 run function last_ember:swords/gen/near_r3")
    w("near", near, "every 10 ticks: the points with a player near")
    ticks = ["execute if score #e%d le.sw matches 1.. run function last_ember:swords/gen/e%d" % (n, n) for n in sorted(sw) if "echo" in sw[n]]
    w("ticks", ticks, "the running echoes")
    w("stop_all", ["function last_ember:swords/gen/stop_%d" % n for n in sorted(sw) if "echo" in sw[n]] +
      ["scoreboard players set #cd%d le.sw 0" % n for n in sorted(sw) if "echo" in sw[n]])
    # the tests: tp to the points
    for n, s in sorted(sw.items()):
        q = s["note"]
        w("tp_note_%d" % n, ["tp @s %s %s %s" % (f3(q["stand"][0] + 0.5), f3(q["stand"][1]), f3(q["stand"][2] + 0.5))])
        if "echo" in s:
            e = s["echo"]; w("tp_echo_%d" % n, ["tp @s %s %s %s" % (f3(e["x"] + 0.5), f3(e["y"]), f3(e["z"] + 0.5))])
    for name, lines in files.items():
        open(os.path.join(GEN, name + ".mcfunction"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    # ---- the windows (read at the server start)
    for n, t in NOTES.items():
        o = {"type": "minecraft:notice", "title": tx(TITLES[n], "gray"),
             "body": [{"type": "minecraft:plain_message", "contents": tx(t.replace(" / ", "\n")), "width": 300}],
             "can_close_with_escape": True, "pause": False, "action": {"label": tx("Закрыть", "gray"), "width": 150}}
        json.dump(o, open(os.path.join(DLG, "note_%d.json" % n), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        files["open_%d" % n] = None
        open(os.path.join(GEN, "open_%d.mcfunction" % n), "w", encoding="utf-8").write(
            "# generated by tools/build/landmarks_dp.py (T-035): note %d for @s\nscoreboard players set @s le.swin %d\ndialog show @s last_ember:swords/note_%d\n" % (n, n, n))
    clk = ["execute if entity @e[type=minecraft:interaction,tag=le.sn%d,distance=..8] run return run function last_ember:swords/gen/open_%d" % (n, n) for n in sorted(sw)]
    open(os.path.join(GEN, "click.mcfunction"), "w", encoding="utf-8").write("# generated by tools/build/landmarks_dp.py (T-035): which note @s clicked (the nearest within 8)\n" + "\n".join(clk) + "\n")
    return G
