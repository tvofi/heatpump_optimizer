#!/usr/bin/env python3
"""run_group.py <finding id>: every site of the finding (groups.tsv) through ab.py, and its control.
Metric: sites whose harness prints a different result with the ledger's mutant than without it.
Control (the perturbation): the same harness with the mutant the ledger's reason argues about (third column of
groups.tsv) or, where there is none, the original line with one more space; it must print no difference.
Env: HPO_TREE, a checkout of the baseline. Threads pinned to 1 by ab.py; temp trees are private and removed.
Prints one line a site and `RESULT sites=<n> differ=<n> control_differ=<n>`."""
import csv,os,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
here=os.path.dirname(os.path.abspath(__file__))
rows={r["id"]:r for r in csv.DictReader(open(os.path.join(here,"SITES_IN.tsv")),delimiter="\t",quoting=csv.QUOTE_NONE)}
G=[l.rstrip("\n").split("\t") for l in open(os.path.join(here,"groups.tsv"))]
def ab(i,*new):
    q=subprocess.run([sys.executable,os.path.join(here,"ab.py"),i,os.path.join(here,f"h_{i}.py"),*new],capture_output=True,text=True)
    last=(q.stdout.strip().split("\n") or [""])[-1]
    if not last.startswith("RESULT differs="): raise SystemExit(f"{i}: no result: {q.stderr[-300:]}")
    return int(last[-1])
def one(g):
    i,alt=g[1],g[2]; null=rows[i]["original"].split(" # ")[0].strip().replace(" ","  ",1)
    return i,ab(i),ab(i,"--new",alt or null),"argued mutant" if alt else "null"
with ThreadPoolExecutor(2) as p: R=list(p.map(one,[g for g in G if g[0]==sys.argv[1]]))
for i,a,b,w in R: print(i,f"differs={a}",f"control({w})={b}")
print(f"RESULT sites={len(R)} differ={sum(r[1] for r in R)} control_differ={sum(r[2] for r in R)}")
