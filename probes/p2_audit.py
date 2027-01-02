"""What a replay opens for writing, connects to or starts, from the interpreter's own audit events, each with the code that did it."""
import sys, json, os, tempfile, traceback
from pathlib import Path
ev, who = {}, {}
ON = [False]
def hook(name, args):
    if not ON[0]: return
    key = None
    if name == "open":
        path, mode, flags = args
        w = (isinstance(mode, str) and any(c in mode for c in "wax+")) or (isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT))
        if w: key = ("write", str(path))
    elif name.startswith(("socket.connect", "socket.getaddrinfo", "socket.bind", "subprocess.", "os.system", "os.posix_spawn", "os.exec", "os.fork", "os.remove", "os.rename", "os.mkdir", "shutil.")):
        key = (name, str(args)[:160])
    if key:
        ev[key] = ev.get(key, 0) + 1
        if key not in who:
            ON[0] = False
            who[key] = [f"{Path(f.filename).name}:{f.lineno} {f.name}" for f in traceback.extract_stack()[:-1]][-7:]
            ON[0] = True
sys.addaudithook(hook)
import debug_replay, replay
from datetime import datetime, timedelta
name, hours = sys.argv[1], float(sys.argv[2])
doc = json.loads(Path("tests/replay", name).read_text())
start = datetime.fromisoformat(doc["window"]["start"])
doc = debug_replay.trim_replay(doc, start, start + timedelta(hours=hours))
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / name; path.write_text(json.dumps(doc))
    ON[0] = True
    out = replay.run_fixture(path, None, None)
    ON[0] = False
print("RESULT", name, "cycles", out["cycles"], "spawned", out["spawned"], "counts", out["counts"])
for k, v in sorted(ev.items()): print("RESULT event", k, v, "by", " < ".join(reversed(who[k])))
if not ev: print("RESULT event none")
