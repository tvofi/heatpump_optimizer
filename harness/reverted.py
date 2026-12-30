"""Lines main had before the merge that the merge removed, by the commit that wrote them; and the same for lines each branch parent held."""
import subprocess, re, collections, sys
g=lambda *a: subprocess.run(["git",*a],capture_output=True,text=True).stdout
base,new=sys.argv[1:3]
own=set(g("rev-list",base).split())
fork=g("merge-base","d4e38a0b2d",base).strip()
recent=set(g("rev-list",f"{fork}..{base}").split())
tot=collections.Counter(); ex=collections.defaultdict(list)
for f in g("diff","--name-only","--diff-filter=MD",base,new).split():
    if f.endswith((".json",)) and "survivor" in f: continue
    rng=[]
    for m in re.finditer(r"^@@ -(\d+)(?:,(\d+))? \+",g("diff","-w","-U0",base,new,"--",f),re.M):
        n=int(m[2]) if m[2] is not None else 1
        if n: rng+=["-L",f"{m[1]},+{n}"]
    if not rng: continue
    c=None
    for l in g("blame","-p",*rng,base,"--",f).splitlines():
        h=re.match(r"^([0-9a-f]{40}) \d+ (\d+)",l)
        if h: c=h[1]; ln=h[2]
        elif l.startswith("\t") and c in recent: tot[(f,c[:10])]+=1; ex[(f,c[:10])].append((ln,l[1:].strip()[:170]))
print("fork",fork[:10],"recent commits",len(recent))
for k,v in sorted(tot.items(),key=lambda x:-x[1]): 
    print(v,*k,g("log","-1","--format=%s",k[1]).strip()[:90])
    for ln,t in ex[k][:6]: print("     ",ln,t)
