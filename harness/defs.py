"""Definitions present on either parent of a merge, absent from the merge and from main, though not deleted on the other parent."""
import ast,subprocess,sys
def git(*a): return subprocess.run(["git",*a],capture_output=True,text=True).stdout
def defs(c):
    out={}
    for f in git("ls-tree","-r","--name-only",c,"custom_components/heatpump_optimizer").split():
        if f.endswith(".py"):
            for n in ast.walk(ast.parse(git("show",f"{c}:{f}"))):
                if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)): out.setdefault(n.name,f.split("/")[-1])
                elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name): out.setdefault(n.target.id,f.split("/")[-1])
    return out
M=defs("5f85c2f174")
for m in sys.argv[1:]:
    a,b=git("log","-1","--format=%P",m).split(); base=git("merge-base",a,b).strip()
    A,B,X,R=map(defs,(a,b,base,m))
    for tag,s,o in (("p1",A,B),("p2",B,A)):
        lost=[f"{s[n]}:{n}" for n in s if n not in R and n not in M and not (n in X and n not in o)]
        print(m[:10],tag,"lost definitions:",lost)
