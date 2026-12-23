import ast,os,sys
sys.path[:0]=["tests/hastub","tests","custom_components"]
from pathlib import Path
from heatpump_optimizer import store as _store
from heatpump_optimizer.store import QuarantiningStore
S=Path("tests/finite_boundary.py").read_text(); R=Path(".").resolve()
def run(s):
    g=dict(ast=ast,Path=Path,ROOT=R,PKG=R/"custom_components/heatpump_optimizer",_store=_store,QuarantiningStore=QuarantiningStore)
    b=[n for n in ast.parse(s).body if getattr(n,"name","") in("_boundary_sites","_check_boundary_spellings") or isinstance(n,ast.Assign) and getattr(n.targets[0],"id","")=="_QUARANTINE_CLASSES"]
    exec(compile(ast.Module(b,[]),"x","exec"),g); return g["_check_boundary_spellings"]()
print("null",run(S))
for n,o,r in [("attribute","return node.attr in raw_classes","return False"),("subscript","            node = node.value\n        if isinstance(node, ast.Attribute)","            pass\n        if isinstance(node, ast.Attribute)"),
 ("assignment","(ast.Assign, ast.AnnAssign, ast.NamedExpr)) and","()) and"),("import alias","return {a.asname or a.name for a in node.names if a.name in raw_classes}","return set()"),
 ("subclass name shared","raw_classes.add(node.name)\n","pass\n"),("fixpoint","while size != (size","while size == -1 and size != (size")]:
    assert S.count(o)==1,n; b=run(S.replace(o,r)); print("MUTANT",n,"KILLED" if b else "SURVIVED",b)
