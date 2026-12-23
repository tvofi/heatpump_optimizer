"""Reviewer-built. Re-derive each row from the REST API without the generator, regenerate with
the generator at the merge base, then drive the guard's row predicate with planted mutants."""
import json, subprocess, sys, tempfile
from pathlib import Path
head, base_wt, head_wt = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), None
sys.path.insert(0, str(head/"tools/audit/seat")); import record_row as R
api=lambda p: json.loads(subprocess.check_output(["gh","api","repos/tvofi/heatpump_optimizer/"+p]))
N=[4811,4825,4827,4829,4832,4833,4835,4836,4838,4847]; bad=0; facts={}; merges=[]
def row(n,r=head): return (r/f"dev/programme/delivery/{n}.md").read_text()
for n in N:
    p=facts[n]=api(f"pulls/{n}")
    want=f"- [#{n}](https://github.com/tvofi/heatpump_optimizer/pull/{n}) — **merged `{p['merge_commit_sha'][:7]}`**, {p['title']}.\n"
    anc=subprocess.run(["git","-C",str(base_wt),"merge-base","--is-ancestor",p["merge_commit_sha"],"HEAD"]).returncode==0
    ok=p["merged"] and p["base"]["ref"]=="main" and row(n)==want and anc; bad+=not ok
    print("ok  " if ok else "FAIL",n,"byte-equal to API facts, merge is an ancestor of the merge base")
    merges.append(dict(number=n,title=p["title"],state=p["state"],head_ref=p["head"]["ref"],merge_sha=p["merge_commit_sha"]))
mf=Path(tempfile.mkdtemp())/"m.json"; mf.write_text(json.dumps(merges))
for tag,extra in (("no roster",[]),("roster origin/main",["--roster-ref","origin/main"])):
    r=subprocess.run([sys.executable,"tools/audit/seat/record_row.py","--plan","--merges-file",str(mf),*extra],cwd=base_wt,capture_output=True,text=True)
    if r.returncode: print("plan",tag,"rc",r.returncode,r.stderr[-300:]); bad+=1; continue
    plan={x["number"]:x["line"] for x in json.loads(r.stdout)}
    d=[(n,plan.get(n)) for n in N if (plan.get(n) or "").rstrip("\n")+"\n"!=row(n)]
    print("plan at base,",tag,":",len(plan),"rows;",len(d),"differ from the head",d[:10])
print("null control: guard over real rows")
for n in N:
    w=R._row_refusal(n,row(n).rstrip("\n"),4846,facts[n]); bad+=bool(w); print("  ",n,repr(w))
sr=row(4846).rstrip("\n"); w=R._row_refusal(4846,sr,4846,None); bad+=bool(w); print("   4846 own",repr(w))
print("mutants (each must be refused)")
l=row(4811).rstrip("\n"); f=facts[4811]
M={"wrong sha":l.replace("a1e6856","a1e6857"),"wrong number":l.replace("4811","4812"),"title edited":l.replace("guards","guard"),
"still open":row(4811,base_wt).rstrip("\n"),"trailing text":l+" extra","own row edited":None}
for k,v in M.items():
    w=R._row_refusal(4846,sr+" x",4846,None) if v is None else R._row_refusal(4811,v,4846,f)
    bad+=not w; print("  ","refused " if w else "SURVIVED",k)
w=R._row_refusal(4811,l,4846,dict(f,merged=False)); bad+=not w; print("  ","refused " if w else "SURVIVED","unmerged pull")
print("RESULT", "FAIL %d"%bad if bad else "ok"); sys.exit(bool(bad))
