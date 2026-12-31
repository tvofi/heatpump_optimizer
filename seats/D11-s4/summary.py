#!/usr/bin/env python3
"""D11-s4: tabulate mutants.py / control.py output.  python3 summary.py MUT.jsonl[,MORE.jsonl] CONTROL.jsonl [survivors|unreached|bad]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sites import sites
L = lambda ps: [json.loads(l) for p in ps.split(",") if os.path.exists(p) for l in open(p)]   # comma-joined files, later rows win
m, c = L(sys.argv[1]), L(sys.argv[2]); mode = sys.argv[3] if len(sys.argv) > 3 else ""
b = os.path.basename
R = {r["cell"]: r for r in m if r["phase"] == "reach"}; M = list({(r["cell"], r["n"]): r for r in m if r["phase"] == "mutate"}.values())
if mode == "survivors":
    for r in sorted(M, key=lambda r: (r["cell"], r["line"])):
        if not r["killed"]: print(f"{'R' if r['n'] in R[r['cell']]['hit'] else 'U'} {b(r['cell'])}:{r['line']} [{r['kind']}] {r['text'][:170]}")
elif mode == "unreached":
    for f, r in sorted(R.items()):
        S = sites(f); T = open(f).read().split("\n")
        for n, s in enumerate(S):
            if r["ok"] and n not in r["hit"]: print(f"{b(f)}:{s[0]} [{s[4]}] {T[s[0]-1].strip()[:170]}")
elif mode == "bad":
    for r in m:
        if r["phase"] == "reach" and not r["ok"]: print(r["cell"], r["control"], r["rc"], r["tail"][-600:])
else:
    print("control rows", len(c), "nonzero", [(b(r["cell"]), r["rc"]) for r in c if r["rc"] != 0])
    print("slow >20s", [(b(r["cell"]), r["seconds"]) for r in c if r["seconds"] > 20])
    print("reach rows", len(R), "not ok", [b(f) for f, r in R.items() if not r["ok"]])
    for f, r in sorted(R.items()):
        k = [x for x in M if x["cell"] == f]
        print(f"{b(f):32} sites={r['sites']:3} unreached={r['sites']-len(r['hit']):3} mutated={len(k):3} survived={sum(not x['killed'] for x in k)}")
