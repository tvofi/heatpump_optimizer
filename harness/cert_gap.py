"""cert_gap.py K N: cells K, K+N, ... of tests/optimality.py's certificate, by that file's own functions: gap against bar or claim. cwd = tree."""
import ast, sys
sys.path[:0]=["tests","tests/hastub","custom_components"]
src=open("tests/optimality.py").read(); tree=ast.parse(src); last=max(i for i,n in enumerate(tree.body) if isinstance(n,ast.FunctionDef) and n.name=="_cert_gaps")
def keep(n):
    if isinstance(n,(ast.Import,ast.ImportFrom,ast.FunctionDef,ast.AnnAssign)): return True
    if isinstance(n,ast.Assign): return getattr(n.targets[0],"id","") in("_kb_start","DT") or getattr(n.targets[0],"id","").startswith("_CERT")
    return isinstance(n,ast.Expr) and "sys.path" in (ast.get_source_segment(src,n) or "")
ns={"__file__":"tests/optimality.py","__name__":"c"}; exec(compile(ast.Module([n for n in tree.body[:last+1] if keep(n)],[]),"opt","exec"),ns)
import numpy as np
cells=[(False,*c) for c in ns["_CERT_CELLS"]]+[(True,*c) for c in ns["_CERT_DHW_CELLS"]]
for dhw,tz,pp,wp in cells[int(sys.argv[1])::int(sys.argv[2])]:
    name=f"{'dhw|' if dhw else ''}{'two' if tz else 'one'}|{pp}|{wp}"; o,m,pr,ot,wi,ra,so,st=ns["_cert_inputs"](tz,pp,wp,dhw=dhw)
    r,cap=ns["_cert_capture"](o,pr,ot,wi,ra,so,st); f0,gp,gl=ns["_cert_gaps"](r,cap,pr,np.array(cap["bounds"],float)[:,1],name,dhw=dhw)
    g=max(gp,gl); claimed=name in ns["_CERT_CLAIMS"]; bar=ns["_cert_bar"](name)
    print(f"{name:38s} obj {f0:10.5f} polish {100*gp:+.4f}% ladder {100*gl:+.4f}% money {g*abs(f0):.4f} bar {100*bar:.2f}% {'CLAIMED, no bound' if claimed else 'held'} breach {float(r.dhw_breach_cost or 0):.0f} -> {'red' if (claimed and g<=bar) or (not claimed and g>bar) else 'green'}",flush=True)
