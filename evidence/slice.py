# reviewer's slicer: tests/entities.py reduced to this PR's checks plus every top-level statement they depend on
import ast,sys
p=sys.argv[1]+"/tests/entities.py"; src=open(p).read(); L=src.splitlines(); T=ast.parse(src).body
def seg(n): return "\n".join(L[n.lineno-1:n.end_lineno])
def idx(s,after=0): return next(i for i,n in enumerate(T) if i>=after and s in seg(n))
a=idx("def _predictive_mk"); b=idx('stays bare: it',a)
c=idx("R12-SEAM-entity-metadata: #4740"); d=idx("R12-SEAM-dead-state (#4674)",c)
spread=idx('_room_by_key["room_temperature_spread"].native_unit')
tgt=set(range(a,b+1))|set(range(c,d))
def loads(n): return {x.id for x in ast.walk(n) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Load)}
def binds(n):
    if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)): return {n.name}
    if isinstance(n,(ast.Import,ast.ImportFrom)): return {(x.asname or x.name).split(".")[0] for x in n.names}
    return {x.id for x in ast.walk(n) if isinstance(x,ast.Name) and isinstance(x.ctx,ast.Store)}
def muts(n):
    r=set()
    for x in ast.walk(n):
        if isinstance(x,(ast.Attribute,ast.Subscript)) and isinstance(x.ctx,ast.Store):
            y=x
            while isinstance(y,(ast.Attribute,ast.Subscript)): y=y.value
            if isinstance(y,ast.Name): r.add(y.id)
    return r
import builtins
F=(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)
def local(n):
    r=set()
    for x in ast.walk(n):
        if isinstance(x,ast.comprehension): r|={y.id for y in ast.walk(x.target) if isinstance(y,ast.Name)}
        if isinstance(x,(ast.FunctionDef,ast.Lambda,ast.AsyncFunctionDef)):
            r|={y.arg for y in ast.walk(x.args) if isinstance(y,ast.arg)}
            if not isinstance(x,ast.Lambda): r|={y.id for b in x.body for y in ast.walk(b) if isinstance(y,ast.Name) and isinstance(y.ctx,ast.Store)}
    return r
B=[binds(n) for n in T]
MU=[muts(n) if isinstance(n,(ast.Assign,ast.AugAssign)) else set() for n in T]
keep=set(tgt)
keep|={i for i,n in enumerate(T[:40])}
q=list(keep); seen=set()
while q:
    i=q.pop()
    for nm in (loads(T[i])-local(T[i]))|{x.target.id for x in ast.walk(T[i]) if isinstance(x,ast.AugAssign) and isinstance(x.target,ast.Name) and not isinstance(T[i],F)}:
        if hasattr(builtins,nm) or (nm,i) in seen: continue
        seen.add((nm,i))
        prev=[j for j in range(i) if nm in B[j]]
        if not prev and isinstance(T[i],F): prev=[j for j in range(i,d) if nm in B[j]][:1]
        near=[]
        for j in reversed(prev):
            near.insert(0,j)
            aug={x.target.id for x in ast.walk(T[j]) if isinstance(x,ast.AugAssign) and isinstance(x.target,ast.Name)}
            if nm not in aug: break
        if near: near=near+[j for j in range(near[0]+1,i) if nm in MU[j]]
        for j in near:
            if j not in keep: keep.add(j); q.append(j)
print("statements",len(T),"kept",len(keep),"targets",len(tgt))
run=f"""import ast,sys,os
p=os.path.abspath('tests/entities.py'); T=ast.parse(open(p).read()).body
g=globals(); g['__file__']=p; tgt=set({sorted(tgt)}); bad=0
for i in {sorted(keep)}:
    try: exec(compile(ast.Module([T[i]],[]),p,'exec'),g)
    except Exception as e:
        print(('FAIL TARGET' if i in tgt else 'SKIP')+f' line {{T[i].lineno}} {{type(e).__name__}}: {{str(e)[:200]}}'); bad+= i in tgt
rc=R.close('SLICE CHECKS'); print('target exceptions',bad); sys.exit(rc or bad>0)
"""
open(sys.argv[1]+"/tests/entities_slice.py","w").write(run)
