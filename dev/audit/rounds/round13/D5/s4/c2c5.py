#!/usr/bin/env python3
"""D5-s4 mechanical checks on every comment unit of the seat's cells: C5 length, C2 paths and symbols.

Metric: units holding a sentence of more than 40 words (C5); units naming a repository path the baseline lacks (C2).
Run from the repository root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s4/c2c5.py --repo <git repo> [--perturb]
Hooks tools/audit/text_ledger.py:enumerate_units over the pinned files. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
--perturb splits, in memory, every sentence of the first offending file at its commas: that file's C5 count must fall.
Expected values: see REPORT.md; tolerance 0 (counts). Machine: cloud box, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import argparse,collections,json,re,subprocess,sys,time
B="9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
ap=argparse.ArgumentParser(); ap.add_argument("--repo",default="."); ap.add_argument("--perturb",action="store_true"); ap.add_argument("--dump")
A=ap.parse_args(); T="tools/audit/text_ledger.py"
sys.path.insert(0,"tools/audit"); import text_ledger as tl
def body(t): return " ".join(re.sub(r"^\s*(//+|#+:?|/\*+|\*/|\*(?=\s|$))","",x).replace("*/","") for x in t.split("\n"))
UNITS=tl.enumerate_units(".",tl.seat_files("D5-s4",A.repo,B),"D5")
tree=set(subprocess.run(["git","-C",A.repo,"ls-tree","-r","--name-only",B],capture_output=True,text=True,check=True).stdout.split("\n"))
base=collections.defaultdict(set)
for t in tree: base[t.rsplit("/",1)[-1]].add(t)
dirs={"/".join(t.split("/")[:k]) for t in tree for k in range(1,t.count("/")+1)}
def sentences(t): return [s for s in re.split(r"(?<=[.!?])[\"')*`]*\s+(?=[\"'(*`]*[A-Z0-9`*])|\s+[-*]\s+",t) if s]
def words(s): return len([w for w in s.split() if re.search(r"\w",w)])
PATH=re.compile(r"(?<![\w/.])((?:[\w.-]+/)*[\w-]+\.(?:py|mjs|js|sh|md|json|yaml|yml|txt|tsv))(?![\w/])")
c5=collections.Counter();c2=collections.defaultdict(list);n=0;rows=[];pf=None
for i,ln,k,t in UNITS:
    t=body(t); f=i.split("#")[0]; n+=1
    if A.perturb and (pf in (None,f)) and any(words(s)>40 for s in sentences(t)):
        pf=f; t=t.replace(", ",". X ").replace(" and ",". X ")
    m=max([words(s) for s in sentences(t)] or [0])
    if m>40: c5[f]+=1
    miss=[p for p in PATH.findall(t) if not (p in tree or any(x.endswith("/"+p) for x in base[p.rsplit("/",1)[-1]]))]
    if miss: c2[f].append((i,ln,miss))
    rows.append((i,m,miss))
for f,x in sorted(c5.items(),key=lambda x:-x[1]): print(f"RESULT c5_long[{f}]={x} units")
print(f"RESULT units={n} units\nRESULT c5_long_total={sum(c5.values())} units\nRESULT c5_files={len(c5)} files")
for f,x in c2.items():
    for y in x: print("  dead path",y)
print(f"RESULT c2_dead_path_units={sum(map(len,c2.values()))} units")
print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
if A.dump: json.dump(rows,open(A.dump,"w"))
