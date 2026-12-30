"""Lines one parent of a merge added (against the merge base) that the merge lacks, and that main lacks today."""
import subprocess, sys, collections
REPO=sys.argv[1]; MAIN=sys.argv[2]
def git(*a): return subprocess.run(["git","-C",REPO,*a],capture_output=True,text=True).stdout
def show(c,f): return git("show",f"{c}:{f}").splitlines()
C=collections.Counter
for m in sys.argv[3:]:
    p1,p2=git("log","-1","--format=%P",m).split(); base=git("merge-base",p1,p2).strip()
    print(f"=== {m} p1={p1[:10]} p2={p2[:10]} base={base[:10]}")
    for side,p in (("p1",p1),("p2",p2)):
        for f in git("diff","--name-only",base,p,"--","custom_components").split():
            if not f.endswith((".py",".js")): continue
            b,s,r,t=(C(x.strip() for x in show(c,f)) for c in (base,p,m,MAIN))
            lost=[l for l in (s-b) if len(l)>12 and r[l]<s[l] and not l.startswith(("#",'"""'))]
            now=[l for l in lost if t[l]<s[l]]
            back=[l for l in (b-s) if len(l)>12 and s[l]==0 and r[l]>0]
            if lost or back: print(f"{side} {f}: added-but-missing {len(lost)} (still missing on main {len(now)}); removed-but-back {len(back)}")
