"""CI's recent `closures` jobs that recorded tests/entities.py, and what their check said. usage: ci_rec.py <repo dir>"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = "repos/tvofi/heatpump_optimizer/"
def api(p): return subprocess.run(["gh", "api", R + p], capture_output=True, text=True, errors="replace").stdout
log = subprocess.run(["git", "-C", sys.argv[1], "log", "--first-parent", "-14", "--format=%H %P", "origin/main"], capture_output=True, text=True).stdout.split("\n")
shas = [s for l in log if l for s in (l.split()[0], l.split()[2] if len(l.split()) > 2 else None) if s]
def one(s):
    out = []
    for n in (1, 2):
        d = json.loads(api(f"commits/{s}/check-runs?per_page=100&page={n}") or "{}").get("check_runs", [])
        out += [(s[:10], c["name"], c["conclusion"], c["id"]) for c in d if "closures" in c["name"] and "autofix" not in c["name"] and c["conclusion"] not in ("skipped", None)]
        if len(d) < 100: break
    return out
with ThreadPoolExecutor(4) as ex: jobs = [j for l in ex.map(one, shas) for j in l]
def read(j):
    t = api(f"actions/jobs/{j[3]}/logs")
    return j, bool(re.search(r"done +tests/entities\.py \(exit 0\)", t)), [l[29:150] for l in t.splitlines() if re.search(r"Z (INERT READS UNDER|UNDER-SCOPED|closure: committed closures|    tests/entities\.py: )", l)][:6]
with ThreadPoolExecutor(4) as ex:
    for j, rec, said in ex.map(read, jobs): print(*j, "| recorded entities.py:", rec, "|", said)
