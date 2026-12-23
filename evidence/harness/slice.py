"""Reviewer's own instrument: run only features.py's R12-SEAM-cycle section with the
top-level statements it depends on (free globals by symtable). usage: slice.py <features.py> <out.py>"""
import ast,sys,symtable
src=open(sys.argv[1]).read(); L=src.splitlines(keepends=True); T=ast.parse(src).body
start=next(i for i,s in enumerate(T) if 'R12-SEAM-cycle: cycle timing' in ast.unparse(s))
seg=lambda s:''.join(L[(min([s.lineno]+[d.lineno for d in getattr(s,'decorator_list',[])])-1):s.end_lineno])
def tab(s):
    t=symtable.symtable(seg(s),'x','exec'); st=set(); us=set()
    for y in t.get_symbols():
        if y.is_assigned() or y.is_imported() or y.is_namespace(): st.add(y.get_name())
        if y.is_referenced(): us.add(y.get_name())
    def rec(c):
        for y in c.get_symbols():
            if y.is_global(): us.add(y.get_name())
        for k in c.get_children(): rec(k)
    for c in t.get_children(): rec(c)
    return st,us-st
I=[tab(s) for s in T]
B={}
for i in range(start):
    if not isinstance(T[i],(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef,ast.Import,ast.ImportFrom,ast.Assign,ast.AnnAssign)): continue
    if 'R.check(' in seg(T[i]): continue
    for b in I[i][0]: B.setdefault(b,[]).append(i)
keep=set(); q=[]
def need(names,before):
    for n in names:
        c=[i for i in B.get(n,[]) if i<before]
        if c and c[-1] not in keep: keep.add(c[-1]); q.append(c[-1])
own=set().union(*[I[i][0] for i in range(start,len(T))])
for i in range(start,len(T)): need(I[i][1]-own,start); print(sorted(n for n in I[i][1]-own if n in B)) if I[i][1]-own else None
for i in range(60):
    if 'sys.path' in seg(T[i]): keep.add(i); q.append(i)
while q:
    i=q.pop()
    # a function body runs late: its globals may bind anywhere before the section
    need(I[i][1], start if isinstance(T[i],(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)) else i)
def tol(i):   # a dependency that cannot run out of context is dropped; the section itself still raises
    if isinstance(T[i],(ast.Assign,ast.AnnAssign)): return 'try:\n    '+ast.unparse(T[i]).replace('\n','\n    ')+'\nexcept Exception: pass\n'
    return seg(T[i])
extra=[] if "_FakeState" in B and any(i in keep for i in B["_FakeState"]) else ["_FakeState = FakeState\n"]
open(sys.argv[2],'w').write('import sys, os\n'+''.join(tol(i) for i in sorted(keep))+"".join(extra)+''.join(seg(s) for s in T[start:]))
print('kept',len(keep),'statements')
