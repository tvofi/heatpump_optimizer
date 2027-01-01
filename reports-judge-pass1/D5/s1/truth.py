"""D5-s1 truth of every comment unit (M4) and document sentence (M3): runs each unit's code anchors and writes the two ledgers.

Metric: units rowed false = units of claims_<step>.jsonl judged false that the enumerator still prints and whose every anchor still holds against code (C1).
Run (baseline export root): PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/truth.py [--perturb FILE]
Expected: the RESULT values in REPORT.md, tolerance 0 (counts). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux cloud container.
Hooks: tools/audit/text_ledger.py:units_of and seat_files; the anchors read each production file with its comments and docstrings blanked (blank.py),
so no anchor can be met by a comment.
Key: the unit id (a hash of the comment's delivered text) and the code beneath it: a fix that rewrites the comment or the code moves the count.
Perturbation: --perturb FILE (or --perturb-finding ID) drops the false units' text of FILE in memory, as a rewrite would; false_in_<FILE> goes to 0. The null control is every other file's count, which stays.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k,"1")
import sys,re,json,time,collections,functools
from pathlib import Path
H=Path(__file__).resolve().parent; sys.path[:0]=[str(H),'tools/audit']
import text_ledger as T
from blank import blank
REF="9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"; REPO=os.environ.get("REPO",".")
PF=sys.argv[sys.argv.index("--perturb")+1] if "--perturb" in sys.argv else None
GR=json.loads((H/"groups.json").read_text()) if (H/"groups.json").exists() else {}
PG=set(GR[sys.argv[sys.argv.index("--perturb-finding")+1]]) if "--perturb-finding" in sys.argv else set()
FALSE=set()
t0,c0=time.process_time(),time.thread_time()
@functools.lru_cache(None)
def src(f):
    p=Path(f); return blank(f,p.read_text(encoding='utf-8')) if p.is_file() else None
def holds(c):
    s=src(c['f'])
    return False if s is None else bool(re.search(c['re'],s,re.M|re.S))==c.get('has',True)
files=T.seat_files("D5-s1",REPO,REF); per=collections.Counter()
for step,dim in (("m4","D5"),("m3","D6")):
    p=H/f'claims_{step}.jsonl'
    if not p.exists(): continue
    J={r['unit']:r for r in map(json.loads,p.read_text().splitlines())}
    fs=files if step=="m4" else [f for f in files if f.endswith('.md')]
    U=T.enumerate_units('.',fs,dim); C=collections.Counter(); rows=[]
    for u,ln,k,t in U:
        r=J.get(u)
        if r is None: C['unjudged']+=1; continue
        if r.get('v')=='false' and (u in PG or PF and u.startswith(PF+'#')): continue
        if r['kind']!='claim': rows.append((u,ln,'no-claim','read','states nothing about the code','-',''));C['no_claim']+=1;continue
        res=[holds(c) for c in r.get('checks',[])]; v=r['v']
        if v!='unverifiable' and not(res and all(res)): C['anchor_failed']+=1; v='unverifiable'; r['truth']='anchor no longer holds: '+r.get('truth','')
        C[v]+=1
        if v=='false': per[step,u.split('#')[0]]+=1; FALSE.add(u)
        cl=lambda x:' '.join(str(x).split())
        rows.append((u,ln,'claim','truth.py: '+cl(json.dumps(r.get('checks',[]))) ,f'{sum(res)}/{len(res)} anchors hold',v,cl(r.get('truth',''))))
    if not PF and not PG:
        with open(H/f'LEDGER_{step.upper()}.tsv','w') as o:
            o.write('unit\tline\tkind\tcommand\tresult\tverdict\ttruth\n')
            for r in rows:o.write('\t'.join(map(str,r))+'\n')
    print(f"RESULT {step}_units={len(U)} units")
    for k in ('true','false','unverifiable','no_claim','anchor_failed','unjudged'): print(f"RESULT {step}_{k}={C[k]} units")
for (s,f),n in sorted(per.items()): print(f"RESULT {s}_false_in_{f}={n} units")
for g,us in sorted(GR.items()): print(f"RESULT finding_{g}={len(FALSE&set(us))} units")
print(f"RESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-c0,1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=%s"%[l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin ')][0])
