#!/usr/bin/env python3
"""Minimal RCON client. Usage: rcon.py <command...>  (host/port/password from server/server.properties)"""
import fcntl, os, socket, struct, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def props():
    p = {}
    with open(os.path.join(ROOT, "server", "server.properties")) as f:
        for line in f:
            if "=" in line and not line.startswith("#"):
                k, v = line.rstrip("\n").split("=", 1)
                p[k] = v
    return p

def pkt(sock, rid, typ, body):
    data = struct.pack("<ii", rid, typ) + body.encode() + b"\0\0"
    sock.sendall(struct.pack("<i", len(data)) + data)

def read(sock):
    raw = b""
    while len(raw) < 4:
        raw += sock.recv(4 - len(raw))
    n = struct.unpack("<i", raw)[0]
    buf = b""
    while len(buf) < n:
        buf += sock.recv(n - len(buf))
    rid, typ = struct.unpack("<ii", buf[:8])
    return rid, typ, buf[8:-2].decode(errors="replace")

def exchange(s, cmd):
    """Send one command, return the full reply. Replies >= ~4 KB arrive split into several packets; only then a bogus packet
    (type 200, id 3) is sent as an end marker (the server echoes it after the last fragment)."""
    pkt(s, 2, 2, cmd)
    _, _, out = read(s)
    if len(out.encode()) >= 4000:
        pkt(s, 3, 200, "")
        while True:
            rid, _, body = read(s)
            if rid == 3: break
            out += body
    return out

def quiet(cmd):
    """LE_QUIET_PERF=1 (T-040): the dev clients stand still (SIGSTOP) from `perf start` to `perf stop`, 12 s at most: on a small cloud machine
    their software rendering takes the server's CPU and the times of the functions come out too high; the players stay in the world
    (the server waits 15 s for a client)"""
    import subprocess
    go = "pkill -CONT -f 'net.minecraft.client.main.[M]ain'"      # [M]: the shell that runs pkill has the name in its own line, it must not stop itself
    if cmd == "perf start":
        subprocess.run(go.replace("-CONT", "-STOP"), shell=True, timeout=5)
        subprocess.Popen("sleep 12; " + go, shell=True, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    elif cmd == "perf stop": subprocess.run(go, shell=True)

def run(cmd, host="127.0.0.1"):
    if cmd.startswith("perf ") and os.environ.get("LE_QUIET_PERF"): quiet(cmd)
    p = props()
    s = socket.create_connection((host, int(p.get("rcon.port", 25575))), timeout=30)
    pkt(s, 1, 3, p["rcon.password"])
    if read(s)[0] == -1:
        raise SystemExit("RCON auth failed")
    # T-041: one command at a time over all processes: the server answers every connection from one buffer, two bots at once got each other's answers
    with open(os.path.join(tempfile.gettempdir(), "le-rcon.lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX); out = exchange(s, cmd)
    s.close()
    return out

if __name__ == "__main__":
    print(run(" ".join(sys.argv[1:])))
