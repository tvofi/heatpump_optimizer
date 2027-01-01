#!/usr/bin/env python3
"""D3-s1 round 13: which mutants of a red disk group are caught, one by one, in the sections that went red.

METRIC  killed = group members with which a check of a red section fails on its own.
RUN     PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1/settle_red.py DISK/features.jsonl INV.json REACH.json OUT.sec.jsonl [--jobs N]
        (a second start skips what OUT holds; sections not named by any red row were green with the group in force)
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux
HOOKS   suffix_drive.py --section, which swaps the mutated functions.  PERTURB the mutant; each section forks a null control.
"""
import collections, concurrent.futures as cf, json, os, subprocess, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); disk, inv, reach, out = sys.argv[1:5]; J = int(sys.argv[6]) if len(sys.argv) > 6 else 1
ids = [u[0] for u in json.load(open(reach))["units"]]; script = json.load(open(reach))["script"]
todo = collections.defaultdict(set)
ALIAS = {"worker read timeout": "#524"}  # tests/worker_deadlines.py opens its own section inside this one
for l in open(disk):
    r = json.loads(l)
    for sec, _name in r.get("fails") or ():
        sec = next((v for k, v in ALIAS.items() if sec and sec.startswith(k)), sec)
        m = [u for u in ids if u == sec] or [u for u in ids if sec and u.startswith(sec)]
        if m: todo[m[0]] |= set(r["g"])
        else: print("no section for", sec, _name[:80])
dead = {q["i"] for q in map(json.loads, open(out))if q["v"] == "killed"} if os.path.exists(out) else set()


def one(u):
    f = tempfile.NamedTemporaryFile("w", suffix=".ids", delete=False); f.write(" ".join(map(str, sorted(todo[u] - dead)))); f.close()
    r = subprocess.run([sys.executable, H + "/suffix_drive.py", script, inv, out, "--jobs", "1", "--section", u, "--reach", reach, "--only", f.name], capture_output=True, text=True)
    return f"{u[:70]}: {len(todo[u])} mutants rc={r.returncode} " + " ".join(l for l in r.stdout.splitlines() if "null" in l) + (r.stderr[-300:] if r.returncode else "")


with cf.ThreadPoolExecutor(J) as ex:
    for x in ex.map(one, todo): print(x, flush=True)
