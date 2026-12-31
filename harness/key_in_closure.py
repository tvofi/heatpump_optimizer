"""Are all files the wrapper's key opens in the committed closure of tests/entities.py? usage: key_in_closure.py <tree>"""
import json, subprocess, sys
from pathlib import Path
W = Path(sys.argv[1]).resolve(); t = json.loads((W/"tests/closures.json").read_text())
def find(o):   # the table's shape is not assumed: any value under the script's name
    if isinstance(o, dict):
        for k, v in o.items():
            if k == "tests/entities.py": yield v
            else: yield from find(v)
def strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for k, v in o.items(): yield k; yield from strings(v)
    elif isinstance(o, list):
        for v in o: yield from strings(v)
own = set(s for v in find(t) for s in strings(v))
trk = subprocess.check_output(["git","ls-files","custom_components/heatpump_optimizer","tests/structure.py","tools/audit/archscore"], cwd=W, text=True).split("\n")
key = [f for f in trk if f and (not f.startswith("tools/") or f.endswith(".py"))]
print(W.name, "top keys", list(t)[:8], "| key opens", len(key), "| closure lists", len(own), "| missing", [f for f in key if f not in own][:20])
