"""debug_replay.py itself, run as a person runs it on a download, and everything it opens for writing, connects to or starts."""
import sys, os, traceback
from pathlib import Path
ev, who = {}, {}
ON = [False]
def hook(name, args):
    if not ON[0]: return
    key = None
    if name == "open":
        path, mode, flags = args
        if (isinstance(mode, str) and any(c in mode for c in "wax+")) or (isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT)):
            key = ("write", str(path))
    elif name.startswith(("socket.connect", "socket.getaddrinfo", "socket.bind", "subprocess.", "os.system", "os.posix_spawn", "os.exec", "os.fork", "os.remove", "os.rename", "os.mkdir", "os.rmdir", "shutil.")):
        key = (name, str(args)[:120])
    if key:
        ev[key] = ev.get(key, 0) + 1
        if key not in who:
            ON[0] = False
            who[key] = [f"{Path(f.filename).name}:{f.lineno} {f.name}" for f in traceback.extract_stack()[:-1]][-6:]
            ON[0] = True
sys.addaudithook(hook)
import debug_replay
sys.argv = ["debug_replay.py", *sys.argv[1:]]
ON[0] = True
try: rc = debug_replay.main()
except SystemExit as err: rc = err.code
ON[0] = False
print("AUDIT rc", rc, "events", len(ev))
for k, v in sorted(ev.items()): print("AUDIT", k, v, "by", " < ".join(reversed(who[k])))
