"""Lines the branch's own commits added that neither the merge nor main today holds, per commit and file."""
import subprocess,re,collections
g=lambda *a: subprocess.run(["git",*a],capture_output=True,text=True,errors="replace").stdout
M="55c2b7f0"; cs=g("rev-list","--no-merges",f"{M}^1..{M}").split()
cache={}
def has(ref,f):
    k=(ref,f)
    if k not in cache: cache[k]=set(l.strip() for l in g("show",f"{ref}:{f}").splitlines())
    return cache[k]
for c in cs:
    print("##",c[:10],g("log","-1","--format=%s",c).strip())
    for f in g("diff-tree","-r","--no-commit-id","--name-only",c).split():
        add=[l[1:].strip() for l in g("show","--format=","-U0","-w",c,"--",f).splitlines() if l.startswith("+") and not l.startswith("+++")]
        add=[l for l in add if len(l)>12]; lost=[l for l in add if l not in has(M,f)]; now=[l for l in lost if l not in has("origin/main",f)]
        if lost: 
            print(f"  {f}: added {len(add)}, absent at merge {len(lost)}, absent now {len(now)}")
            for l in now[:4]: print("      ",l[:230])
