#!/usr/bin/env python3
"""D3-s1 round 13: which mutants of a red disk group are caught, one by one, in the sections that went red.

METRIC  killed = group members with which a check of a red section fails on its own.
RUN     PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s1/settle_red.py DISK/features.jsonl INV.json REACH.json OUT.sec.jsonl [--jobs N] [--done FILES]
        (a second start skips what OUT holds; sections not named by any red row were green with the group in force)
BASE    9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux
HOOKS   suffix_drive.py --each-section --pairs (one walk of the whole script), which swaps the mutated functions.  PERTURB the mutant; each section forks a null control.
"""
import collections, json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); disk, inv, reach, out = sys.argv[1:5]; J = sys.argv[6] if len(sys.argv) > 6 else "1"
ids = [u[0] for u in json.load(open(reach))["units"]]; script = json.load(open(reach))["script"]
todo, names = collections.defaultdict(set), collections.defaultdict(set)
ALIAS = {"worker read timeout": "#524"}  # tests/worker_deadlines.py opens its own section inside this one
for l in open(disk):
    r = json.loads(l)
    for sec, _name in r.get("fails") or ():
        sec = next((v for k, v in ALIAS.items() if sec and sec.startswith(k)), sec)
        m = [u for u in ids if u == sec] or [u for u in ids if sec and u.startswith(sec)]
        if m: todo[m[0]] |= set(r["g"]); names[m[0]].add(_name.split("  [")[0])
        else: print("no section for", sec, _name[:80])
json.dump({u: {"ids": sorted(m), "until": sorted(names[u])} for u, m in todo.items()}, open(out + ".pairs", "w"))
done = sys.argv[sys.argv.index("--done") + 1:] if "--done" in sys.argv else []
sys.exit(subprocess.run([sys.executable, H + "/suffix_drive.py", script, inv, out, "--jobs", J, "--group", "1", "--each-section", "--reach", reach,
                         "--pairs", out + ".pairs", "--done", *done]).returncode if todo else 0)
