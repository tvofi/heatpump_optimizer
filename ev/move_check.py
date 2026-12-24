"""Move check: every function body moved, compared as normalised AST text between base coordinator and new module."""
import ast,subprocess,difflib,sys
g=lambda r,f:subprocess.run(["git","show",f"{r}:custom_components/heatpump_optimizer/{f}"],capture_output=True,text=True).stdout
B,H="324ee832","837d6856"
def funcs(src):
    out={}
    def w(n,p):
        for c in ast.iter_child_nodes(n):
            if isinstance(c,(ast.FunctionDef,ast.AsyncFunctionDef)): out[(p+c.name)]=c; 
            elif isinstance(c,ast.ClassDef): w(c,p+c.name+".")
    w(ast.parse(src),""); return out
b=funcs(g(B,"coordinator.py")); h=funcs(g(H,"coordinator.py")); n=funcs(g(H,"published_plan.py"))
print("left coordinator:",sorted(set(b)-set(h))); print("new there:",sorted(set(h)-set(b))); print("module:",list(n))
print("changed in coordinator:",[k for k in h if k in b and ast.dump(h[k])!=ast.dump(b[k])])
def src(node): return ast.unparse(node).splitlines()
pairs=[(a,c) for c in n for a in b if a.split(".")[-1].lstrip("_").replace("apply_","")==c.lstrip("_") or a.split(".")[-1].lstrip("_")==c]
for a,c in pairs:
    d=[l for l in difflib.unified_diff(src(b[a]),src(n[c]),lineterm="",n=0) if not l.startswith(("---","+++","@@"))]
    print("=====",a,"->",c,len(d)); print("\n".join(x[:220] for x in d[:120]))
