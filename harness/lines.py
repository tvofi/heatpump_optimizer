import subprocess,sys,collections
def git(*a): return subprocess.run(["git",*a],capture_output=True,text=True).stdout
C=collections.Counter
MAIN="5f85c2f174"
for spec in sys.argv[1:]:
    m,side,names=spec.split(":")
    ps=git("log","-1","--format=%P",m).split(); base=git("merge-base",*ps).strip(); p=ps[int(side)-1]
    for n in names.split(","):
        f="custom_components/heatpump_optimizer/"+n
        S=lambda c:git("show",f"{c}:{f}").splitlines()
        sl=S(p); b,s,r,t=(C(x.strip() for x in S(c)) for c in (base,p,m,MAIN))
        print(f"### {m} p{side} {n}: added on that parent, missing in merge AND on main")
        seen=set()
        for i,l in enumerate(sl,1):
            k=l.strip()
            if len(k)>12 and s[k]>b[k] and r[k]<s[k] and t[k]<s[k] and k not in seen: seen.add(k); print(i,l[:230])
        print("   -- removed on that parent, back in merge:")
        for l in b:
            if len(l)>12 and s[l]==0 and r[l]>0: print("   +",l[:200], "| on main:",t[l])
