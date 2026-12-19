"""Enumerator for the annotation hole: module-level functions (12-60 lines, no nested defs) whose annotated copy shares no
structure.py window with the original and holds no internal repeat. Run (WT root): PYTHONPATH=tests/hastub python3 harnesses/m1_dup_search.py
Prints the first 13 such functions and exits."""
import importlib.util, ast, sys
from pathlib import Path
spec=importlib.util.spec_from_file_location('s','tests/structure.py');S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
class Annotate(ast.NodeTransformer):
    def visit_Assign(self, n):
        self.generic_visit(n)
        if len(n.targets)==1 and isinstance(n.targets[0], ast.Name):
            return ast.copy_location(ast.AnnAssign(target=ast.Name(id=n.targets[0].id, ctx=ast.Store()), annotation=ast.Name(id="float", ctx=ast.Load()), value=n.value, simple=1), n)
        return n
def wins(src):
    t=ast.parse(src); p=S.PACKAGE_DIR/"zz.py"
    return [(d,sp) for _o,d,sp in S.function_windows([(p,t)])]
found=0
for p,t in S.module_trees():
    for fn in t.body:
        if not isinstance(fn, ast.FunctionDef) or any(isinstance(x,(ast.FunctionDef,ast.Lambda)) for x in ast.walk(fn) if x is not fn): continue
        if not (12 <= S.span_loc(fn) <= 60): continue
        a=wins(ast.unparse(fn))
        if len(a)<3: continue
        fn2=ast.fix_missing_locations(Annotate().visit(ast.parse(ast.unparse(fn)).body[0]))
        b=wins(ast.unparse(fn2))
        da={d for d,_ in a}; db=[d for d,_ in b]
        if da & set(db) or len(db)!=len(set(db)) or len(da)!=len(a): continue
        found+=1; print(p.name, fn.name, fn.lineno, S.span_loc(fn), "windows", len(a), "annotated windows", len(b))
        if found>12: sys.exit()
