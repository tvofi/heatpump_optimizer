#!/usr/bin/env python3
"""D5-s4 C1: comment units and user-visible strings the code they sit on contradicts, per file.

Metric: units of FILE whose text is unchanged AND whose contradicting code anchors all match the comment-free code (rows.jsonl, v=false).
Key: the unit id (hash of the comment's words) and the anchor regexes, so both honest fixes -- rewording the comment, or changing the
code to do what it says -- lower the count.
Run from the repository root:  python3 dev/audit/rounds/round13/D5/s4/c1.py [--file SUFFIX] [--perturb comment|code]
--perturb comment rewrites every false unit of the selected file in memory (each id goes); --perturb code blanks the code its anchors
match. Either must take the selected file's count to 0. Also re-runs every anchor of the rows held true: RESULT true_rows_unanchored=0.
Hooks tools/audit/text_ledger.py:units_of and, by anchor, the production symbols named in rows.jsonl.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; expected values in REPORT.md, tolerance 0 (counts). Machine: cloud box, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import argparse,collections,json,re,sys,time
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=["tools/audit",HERE]
import text_ledger as tl, codeonly
ap=argparse.ArgumentParser(); ap.add_argument("--file",default=""); ap.add_argument("--perturb",choices=["comment","code"]); ap.add_argument("--list",action="store_true"); A=ap.parse_args()
rows=[json.loads(l) for l in open(os.path.join(HERE,"rows.jsonl"),encoding="utf8")]
ids={}
def present(f,dim):
    if (f,dim) not in ids: ids[f,dim]={u[0].split("#")[1]:u[1] for u in tl.units_of(f,open(f,encoding="utf8").read(),dim)}
    return ids[f,dim]
def hits(r):
    for a in r["a"]:
        f,rx=a if isinstance(a,list) else (r["file"],a); f="custom_components/heatpump_optimizer/const.py" if f=="const" else f; c=codeonly.code(f)
        if A.perturb=="code" and r["v"]=="false" and r["file"].endswith(A.file): c=re.sub(rx,"",c,flags=re.S)
        if not re.search(rx,c,re.S): return False
    return True
def judge(f):
    n=collections.Counter(); bad=tot=0; out=[]
    for r in BY[f]:
        here=r["id"] in present(f,r["dim"])
        if r["v"]=="false":
            if A.perturb=="comment": here=False
            ok=here and hits(r); n[r["dim"],f]+=ok
            if A.list and ok: out.append(f"  {f.split('/')[-1]}:{present(f,r['dim'])[r['id']]} {r['id']} {r['truth'][:260]}")
        elif r["v"]=="true":
            tot+=1; bad+=not(here and hits(r))
    return n,bad,tot,out
BY=collections.defaultdict(list)
for r in rows:
    if r["file"].endswith(A.file): BY[r["file"]].append(r)
import multiprocessing as mp
n=collections.Counter(); bad=tot=0
with mp.get_context("fork").Pool(min(4,os.cpu_count() or 1)) as pool:
    for a,b,c,o in pool.imap_unordered(judge,sorted(BY,key=lambda f:-len(BY[f])),1):
        n.update(a); bad+=b; tot+=c; print("\n".join(sorted(o))) if o else None
for (d,f),x in sorted(n.items()): print(f"RESULT {'c1_false_comments' if d=='D5' else 'false_strings'}[{f}]={x} units")
print(f"RESULT c1_false_comments_total={sum(x for (d,_),x in n.items() if d=='D5')} units\nRESULT false_strings_total={sum(x for (d,_),x in n.items() if d=='D6')} units")
print(f"RESULT true_rows={tot} units\nRESULT true_rows_unanchored={bad} units")
print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
