"""How often, and how long, tests/entities.py ran in the OTHER tests jobs of the replay's newest full runs. usage: where_entities.py <cache> <run id>..."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
C = Path(sys.argv[1]); R = "repos/tvofi/heatpump_optimizer"; T = lambda s: datetime.fromisoformat(s[:26].rstrip("Z")+"+00:00").timestamp()/60
def get(j):
    p = C/f"log-{j['id']}.txt"
    if not p.exists():
        r = subprocess.run(["gh","api",f"{R}/actions/jobs/{j['id']}/logs"],capture_output=True,text=True); p.write_text(r.stdout if r.returncode==0 else "ERR"+r.stderr[:99])
    return j["name"], p.read_text()
for rid in sys.argv[2:]:
    js = [j for j in json.loads((C/f"a1-{rid}.json").read_text())["jobs"] if j["name"].startswith(("tests / fast","tests / coverage","tests / closures","tests / graders","tests / lane")) and j["conclusion"] in ("success","failure")]
    print("run", rid)
    for name, log in ThreadPoolExecutor(8).map(get, js):
        hit = [l[:28]+l[28:150] for l in log.splitlines() if "tests/entities.py" in l and re.search(r"record|done|===|run |PASS|FAIL|CASES|\d s|\ds", l) and "##" not in l]
        if hit: print("  ", name, len(hit)); [print("      ", h[11:140]) for h in hit[:5]]
