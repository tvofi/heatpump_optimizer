import ast,sys,json
sys.path.insert(0,'tests'); import mutation_table as m
sec=m.recorded_seconds()
for s in m.DEFAULT_SCRIPTS.split(','):
    if not s.endswith('.py'): continue
    t=ast.parse(open(s).read())
    if m.stops_at_first_fail(ast.unparse(t)): print('STOP',s,round(sec.get(s,0))); continue
    top=any(isinstance(n,ast.Assign) and any(getattr(x,'id','')=='R' for x in n.targets) and 'Results(' in ast.unparse(n.value) for n in t.body)
    fn=None
    for n in t.body:
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name in('main','_main'): fn=n
    rets=sorted({ast.unparse(r.value)[:60] for r in ast.walk(fn) if isinstance(r,ast.Return) and r.value}) if fn else []
    loc=bool(fn) and any(isinstance(n,ast.Assign) and any(getattr(x,'id','')=='R' for x in n.targets) for n in ast.walk(fn))
    print('out ',s,round(sec.get(s,0)),'s module R' if top else 's no module R','| local R' if loc else '','| main returns',rets)
