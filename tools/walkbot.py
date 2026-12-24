#!/usr/bin/env python3
"""Walk bot (T-008): the dev client player really walks a route (vanilla physics, survival/adventure), driven by the shot agent
(!fwd_on / !fwd_off) and RCON (yaw via tp, position polling). Reports where it gets stuck or falls, with a screenshot.
Usage: walkbot.py route.json [--player Cam] [--out DIR]
route.json: {"start": [x, y, z], "points": [[x, z, expected_y], ...]}   (block-centre coordinates are used as given)
  a point [x, z, expected_y, 1] is jumped to (T-026: a gap of the boardwalk): the bot sneaks to the edge (sneaking does not step off it),
  stands up and jumps from there (a slow client would press a running jump too late)
  a point [x, z, top_y, 2, yaw] is a ladder up (T-036): the bot faces `yaw` (the ladder's wall) and holds forward until its feet reach
  top_y; a point [x, z, bottom_y, 3] is a ladder down: the bot walks onto (x, z) (an open hatch over a ladder), lets go and waits until
  its feet are at bottom_y (the ladder slows the fall)"""
import argparse, json, math, os, sys, time, importlib.util
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sp = importlib.util.spec_from_file_location("rcon", os.path.join(ROOT, "tools/rcon.py")); rc = importlib.util.module_from_spec(sp); sp.loader.exec_module(rc)
CL = os.path.join(ROOT, "server/client")
PEND = [False]
def ready():
    """the agent has answered the last request sent without waiting (send)"""
    if PEND[0] and os.path.exists(os.path.join(CL, "shot-done.txt")): PEND[0] = False
    return not PEND[0]
def send(cmd):
    """a request without waiting for the answer (the jump: the bot keeps being watched while a slow agent takes it)"""
    d = os.path.join(CL, "shot-done.txt")
    if os.path.exists(d): os.remove(d)
    open(os.path.join(CL, "shot-request.txt"), "w").write(cmd + "\n"); PEND[0] = True
def agent(cmd):
    for _ in range(100):
        if ready(): break
        time.sleep(0.05)
    PEND[0] = False
    d = os.path.join(CL, "shot-done.txt")
    if os.path.exists(d): os.remove(d)
    open(os.path.join(CL, "shot-request.txt"), "w").write(cmd + "\n")
    for _ in range(100):
        time.sleep(0.05)
        if os.path.exists(d): return open(d).read()
    return "timeout"
def pos(p):
    r = rc.run(f"data get entity {p} Pos")
    v = r.split(":", 1)[1].strip().strip("[]").replace("d", "").split(",")
    return [float(t) for t in v]
NOT = ",".join("type=!" + t for t in ("player", "item", "arrow", "spectral_arrow", "trident", "experience_orb", "interaction", "item_display", "text_display",
                                      "block_display", "marker", "armor_stand", "item_frame", "glow_item_frame", "painting", "leash_knot", "area_effect_cloud")) + ",tag=!le.npc"   # T-038: not our people (the dealer in the oak, traders)
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("route"); ap.add_argument("--player", default="Cam"); ap.add_argument("--out", default=os.path.join(ROOT, "server/build/walk")); ap.add_argument("--jump", action="store_true"); ap.add_argument("--clear", action="store_true", help="remove mobs within 6 blocks of the bot while it walks (tests the route, not the fauna)")
    a = ap.parse_args(); route = json.load(open(a.route)); os.makedirs(a.out, exist_ok=True); P = a.player; globals()["CL"] = CL if P == "Cam" else os.path.join(ROOT, "server/client" + P[3:])      # T-041: a second bot (Cam2) at the same time
    rc.run(f"gamemode survival {P}"); rc.run(f"effect give {P} minecraft:saturation infinite 1 true"); rc.run(f"effect give {P} minecraft:resistance infinite 4 true")
    sx, sy, sz = route["start"]; rc.run(f"tp {P} {sx} {sy} {sz}"); time.sleep(2)
    for _ in range(20):                       # far routes: wait until the client is really there (chunks loaded, the tp applied)
        x, y, z = pos(P)
        if math.hypot(x - sx, z - sz) < 1.5 and abs(y - sy) < 2: break
        rc.run(f"tp {P} {sx} {sy} {sz}"); time.sleep(0.5)
    problems = []; jumps = [0]; marked = creep = False; i = 0; top = -999; pts = route["points"]; held = False; jst = 0; jt = 0     # jst: a jump in flight (1 pressed, 2 released, answer due), kept across points
    while i < len(pts):
        tx, tz, ey = pts[i][:3]; prev_ey = pts[i - 1][2] if i else min(ey, sy); x, y, z = pos(P)
        want_jump = len(pts[i]) > 3 and pts[i][3] == 1
        if len(pts[i]) > 3 and pts[i][3] == 2:            # a ladder up: face the wall, forward held until the top
            rc.run(f"rotate {P} {pts[i][4]:.1f} -30")
            if not held: agent("!fwd_on"); held = True
            t0 = time.time(); best = y; opened = False; turn = pts[i][4]
            while y < ey - 0.02:
                time.sleep(0.12); x, y, z = pos(P)
                la = math.radians(pts[i][4]); off = (tx - x) * -math.cos(la) + (tz - z) * -math.sin(la)      # T-048: beside the middle of the ladder: turned a little to it, as a player does (a hatch one block wide leaves 0.2)
                if abs(off) < 0.12: off = 0
                lw = pts[i][4] + max(-45, min(45, 120 * off))
                if abs(lw - turn) > 8: rc.run(f"rotate {P} {lw:.1f} -30"); turn = lw
                if y > best + 0.05: best = y; t0 = time.time()
                if not opened and time.time() - t0 > 1.2:       # a hatch over the ladder: look up, open it, on
                    rc.run(f"rotate {P} {pts[i][4]:.1f} -90"); time.sleep(0.3); agent("!use"); time.sleep(0.4)
                    rc.run(f"rotate {P} {pts[i][4]:.1f} -30"); opened = True; t0 = time.time()
                if time.time() - t0 > 4.0: break
            if y < ey - 0.02:
                agent("!fwd_off"); held = False; problems.append(("ladder", i, round(x, 1), round(y, 1), round(z, 1), ey))
                agent(f"walk_{len(problems)}_ladder 0"); print("PROBLEM", problems[-1], flush=True); rc.run(f"tp {P} {tx} {ey} {tz}"); time.sleep(0.5)
            i += 1; continue
        down = len(pts[i]) > 3 and pts[i][3] == 3; nj = i + 1 < len(pts) and len(pts[i + 1]) > 3 and pts[i + 1][3] == 1
        yaw = math.degrees(math.atan2(-(tx - x), tz - z))
        rc.run(f"rotate {P} {yaw:.1f} 20"); cur = yaw
        go_jump = want_jump and jst == 0
        if not held and not go_jump: agent("!fwd_on"); held = True          # forward stays held from point to point (a slow agent: a release and a new press run the bot on past the turn)
        used = False; side = False; last_jump = 0; pj = 0; t0 = time.time(); best = math.hypot(tx - x, tz - z); last_improve = t0
        edge = False
        if go_jump:                                      # stop, then creep (sneaking) to the edge: the run-up would carry the bot off a small tussock
            if held and not creep: agent("!fwd_off"); time.sleep(0.25)
            if not creep or not held: agent("!sneak_on"); agent("!fwd_on"); held = True
            creep = False; edge = True; edge_t = last_improve = time.time()
        while True:
            time.sleep(0.12); x, y, z = pos(P); d = math.hypot(tx - x, tz - z)
            if edge and time.time() - last_improve > 0.45 and time.time() - edge_t > 0.6:      # at the edge: stand up and jump
                marked = True; agent("!hop")                   # at the edge, forward held: stand up and jump in one tick (the agent's !hop)
                jt = time.time(); jst = 1; jumps[0] += 1; pj += 1; edge = False; last_improve = time.time(); continue
            if a.clear: rc.run(f"execute at {P} run tp @e[distance=..6,{NOT}] ~ -200 ~")
            if down and (y < prev_ey - 0.6 or time.time() - last_improve > 0.8):
                # walked onto the hatch's cell up to the wall: it stands on the edge of the open lid's panel (3/16 by the wall); a player
                # takes a small step back and drops - the bot is moved (tx, tz) (0.25 off the panel) by tp, the only tp of a route
                agent("!fwd_off"); held = False; td = time.time()
                if y >= prev_ey - 0.6: rc.run(f"tp {P} {tx} {y} {tz}"); print("NUDGE onto the hatch", round(x, 2), round(z, 2), "->", tx, tz, flush=True)
                while y > ey + 0.1 and time.time() - td < 10: time.sleep(0.15); x, y, z = pos(P)
                if y > ey + 0.1: problems.append(("ladder", i, round(x, 1), round(y, 1), round(z, 1), ey))
                break
            if nj and not creep and not jst and not edge and not down:                    # T-040: the next point is a jump: come to its edge sneaking (at a walk the bot ran off the last cell)
                if y > ey + 0.3 and d < 1.3:                                 # a step down first (sneaking does not go down it): short taps until it is down
                    agent("!fwd_off"); time.sleep(0.35)
                    for _ in range(10):
                        x, y, z = pos(P)
                        if y <= ey + 0.3: break
                        rc.run(f"rotate {P} {math.degrees(math.atan2(-(tx - x), tz - z)):.1f} 20"); agent("!fwd_on\n!fwd_off"); time.sleep(0.4)
                    agent("!sneak_on"); agent("!fwd_on"); held = creep = True; last_improve = time.time(); continue
                if y <= ey + 0.3 and d < 2.0: agent("!sneak_on"); creep = True
            if d < 0.6 and not down and not (marked and jst): break          # T-040: a jump over a gap is finished (landed) first
            if d < best - 0.05: best = d; last_improve = time.time()
            if y < min(ey, prev_ey) - 1.6:
                problems.append(("fall", i, round(x, 1), round(y, 1), round(z, 1), ey)); break
            if jst == 1 and ready() and time.time() - jt > (0.05 if marked else 0.4): send("!jump_off"); jst = 2       # T-040: a jump over a gap - the key off in the air (held to the landing it jumps again)
            if jst == 2 and ready():
                jst = 0; last_jump = time.time()
                if marked:                                                     # over the gap: let go of forward in the air (after the landing the run-on crosses a small target)
                    tg = time.time(); gr = lambda: "1b" in rc.run(f"data get entity {P} OnGround")
                    while time.time() - tg < 1.2 and math.hypot(tx - x, tz - z) > 0.95 and not gr(): time.sleep(0.03); x, y, z = pos(P)
                    agent("!sneak_on\n!fwd_off" if nj else "!fwd_off"); creep = nj; marked = False     # the next jump starts from this target: creep on it (sneaking does not step off)
                    while time.time() - tg < 1.5 and not gr(): time.sleep(0.03)
                    time.sleep(0.25); agent("!fwd_on"); x, y, z = pos(P); d = math.hypot(tx - x, tz - z)
                if pj <= 3: best = d; last_improve = time.time()        # the jump may carry the bot past the point: let it walk back
            if edge: continue
            if a.jump and jst == 0 and time.time() - last_improve > 0.5 and time.time() - last_jump > 0.8:
                send("!jump_on"); jt = time.time(); jst = 1; jumps[0] += 1; pj += 1   # not waiting: a slow agent (low client fps) answers late
            if jst: continue
            if not used and time.time() - last_improve > 1.0: agent("!use"); used = True   # a closed door in the way: open it
            if not side and time.time() - last_improve > 1.6:              # try a short sidestep (corners, posts) before giving up
                for off in (50, -50):
                    rc.run(f"rotate {P} {cur + off:.1f} 20"); time.sleep(0.35)
                rc.run(f"rotate {P} {cur:.1f} 20"); side = True
            if time.time() - last_improve > 3.5:
                problems.append(("stuck", i, round(x, 1), round(y, 1), round(z, 1), ey)); break
            yaw = math.degrees(math.atan2(-(tx - x), tz - z))
            if abs((yaw - cur + 180) % 360 - 180) > 4: rc.run(f"rotate {P} {yaw:.1f} 20"); cur = yaw   # rotate only: a tp would cancel step-ups
        if edge or creep and (problems and problems[-1][1] == i or i + 1 == len(pts)): agent("!sneak_off"); creep = False
        if problems and problems[-1][1] == i:
            if jst == 1: agent("!jump_off")
            jst = 0; agent("!fwd_off"); held = False
            pr = problems[-1]; agent(f"walk_{len(problems)}_{pr[0]} 0"); print("PROBLEM", pr, flush=True)
            if len(problems) >= 6: break
            rc.run(f"tp {P} {tx} {ey} {tz}"); time.sleep(0.5); top = ey           # put the bot back on the route and go on
        i += 1
    if jst == 1: agent("!jump_off")
    if held: agent("!fwd_off")
    x, y, z = pos(P); print("END at", round(x, 1), round(y, 1), round(z, 1), "problems:", len(problems), "jumps:", jumps[0])
    rc.run(f"gamemode spectator {P}"); rc.run(f"effect clear {P}")
    json.dump(problems, open(os.path.join(a.out, "problems.json"), "w"))
if __name__ == "__main__":
    try: main()
    except Exception as e:                       # T-040: a crash of the bot is a problem of the run, not an empty line (the walk scripts grep PROBLEM|END); the trace goes to a log
        import traceback
        os.makedirs(os.path.join(ROOT, "server/debug"), exist_ok=True)
        with open(os.path.join(ROOT, "server/debug/walkbot_crash.log"), "a") as f: f.write(time.strftime("%H:%M:%S ") + " ".join(sys.argv[1:]) + "\n" + traceback.format_exc() + "\n")
        try: agent("!jump_off"); agent("!fwd_off"); agent("!sneak_off")
        except Exception: pass
        print("PROBLEM", ("crash", type(e).__name__, str(e)[:120]), flush=True); sys.exit(1)
