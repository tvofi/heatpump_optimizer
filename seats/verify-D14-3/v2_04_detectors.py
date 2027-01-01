"""V2 for D14-s2-04. Runs EVERY distinct command recorded as a class detector, in a committed copy, as written.
Run: python3 $HOME/verify-D14-3/v2_04_detectors.py   Metric: recorded commands that end in a usage error, a refusal for a missing input, or a traceback."""
import json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
h = os.environ["HOME"]; C = h + "/work/cp04"
subprocess.run(["bash", "-c", f". {h}/verify-D14-3/lib.sh; mk {C}"], check=True)
b = json.load(open(C + "/dev/audit/config/bugclasses.json")); cmds = {}
for k, v in b.items():
    t = v.get("detector") if isinstance(v, dict) and v.get("status") else None
    if not t: continue
    m = re.search(r"((?:PYTHONPATH=\S+ )?(?:python3|node|bash)(?: -I)? \S+(?: (?:--[\w-]+|check|[A-Z]\w*-[\w-]+|[A-Z]\d+)(?=[ ,.;:)`]|$))*)", t)
    cmds.setdefault(m[1].rstrip(":,;`") if m else "NO COMMAND: " + t[:90], []).append(k)
def go(c):
    if c.startswith("NO") or "--fetch" in c or "--cache" in c: return c, "not run", ""
    e = {x: y for x, y in os.environ.items() if x != "PYTHONPATH"}
    try: r = subprocess.run(["bash", "-c", "exec env " + c if c.startswith("PYTHONPATH") else "exec " + c], cwd=C, env=e, capture_output=True, text=True, timeout=75, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired: return c, "running at 75 s", ""
    o = r.stdout + r.stderr
    dead = r.returncode and re.search(r"^usage|Traceback|ModuleNotFound|REFUSED|No such file", o, re.M | re.I)
    return c, ("DEAD" if dead else "ok") + f" rc={r.returncode}", " | ".join(o.strip().splitlines()[-2:])[:260]
with ThreadPoolExecutor(2) as ex: out = list(ex.map(go, cmds))
n = 0
for c, s, t in out:
    n += len(cmds[c]) * s.startswith("DEAD"); print(s, cmds[c], "::", c, "::", t if not s.startswith("ok rc=0") else "")
print("RESULT dead_classes=", n, "commands", len(cmds), "classes", sum(map(len, cmds.values())))
