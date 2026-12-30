"""Run named stretches of tests/features_model.py: every import of the file, then the statements between two texts.
    python part.py <from text>=><to text> ...    from a tree"""
import ast, sys, os, types, __future__
path=os.path.abspath("tests/features_model.py"); src=open(path).read(); L=src.splitlines(); rng=sys.argv[1:]; sys.argv=[path]; sys.path.insert(0,os.path.dirname(path))
m=types.ModuleType("__main__"); m.__file__=path; sys.modules["__main__"]=m; g=m.__dict__; fl=__future__.annotations.compiler_flag
def at(t): 
    h=[i+1 for i,l in enumerate(L) if t in l]; assert h, t; return h[0]
spans=[(at(a),at(b)) for a,b in (x.split("=>") for x in rng)]
def seg(n): return "\n".join(L[n.lineno-1:n.end_lineno])
for n in ast.parse(src).body:
    imp=isinstance(n,(ast.Import,ast.ImportFrom)); inside=any(a<=n.lineno<b for a,b in spans)
    if isinstance(n,ast.ImportFrom) and n.module=="__future__": continue
    first=isinstance(n,ast.Assign) and seg(n).startswith("R = ")
    if imp or inside or first:
        try: exec(compile(ast.Module([n],[]),path,"exec",flags=fl,dont_inherit=True),g)
        except BaseException as e:
            if inside: print(f"CRASH {n.lineno} {type(e).__name__}: {str(e)[:200]}")
