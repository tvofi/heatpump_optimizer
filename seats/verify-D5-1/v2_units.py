"""V2 (verify-D5-1), findings 02-51: one row per unit in v2_units.txt, written by this verifier from the code, not from the finder's anchors.
Metric: units whose quoted clause still stands in the unit text AND whose refuting literal stands in (or, with ~, is absent from) the CODE of the named file, comments and docstrings blanked in .py files.
The clause check is what the finder's truth.py has not got. Run (root of a copy of the baseline tree): python3 <this> v2_units.txt [--perturb FILE: the clause is rewritten in memory for that file's units -> its counts go to 0]"""
import sys,re,json,os,ast,io,tokenize,collections
sys.path.insert(0,'tools/audit'); import text_ledger as T
D='dev/audit/rounds/round13/D5/s1/'; G={u:k for k,us in json.load(open(D+'groups.json')).items() for u in us}; by={u.split('#')[1].split('.')[0]:u for u in G}
PF=sys.argv[sys.argv.index('--perturb')+1] if '--perturb' in sys.argv else None
n=lambda s:re.sub(r'\s+',' ',s); C={}; U={}
def rp(f):
    return next((q for q in(f,'custom_components/heatpump_optimizer/'+f,'custom_components/heatpump_optimizer/www/'+f) if os.path.isfile(q)),f)
def code(f):
    if f not in C:
        s=open(rp(f)).read()
        if f.endswith('.py'):
            L=s.split('\n')
            for t in tokenize.generate_tokens(io.StringIO(s).readline):
                if t.type==tokenize.COMMENT: L[t.start[0]-1]=L[t.start[0]-1][:t.start[1]]
            for d in ast.walk(ast.parse(s)):
                if isinstance(d,(ast.Module,ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)) and ast.get_docstring(d) is not None:
                    for i in range(d.body[0].lineno-1,d.body[0].end_lineno): L[i]=''
            s='\n'.join(L)
        C[f]=re.sub(r'(\w)\s*\n\s*\n+','\\1 ',s); C[f]=n(s)
    return C[f]
def text(u):
    p=u.split('#')[0]
    if p not in U: U[p]={x[0]:n(x[3]) for d in('D6','D5') for x in T.units_of(p,open(p).read(),d)}
    return '' if p==PF else U[p].get(u,'')
ok=collections.Counter(); seen=set()
for l in open(sys.argv[1]):
    h,cl,f,pat=l.rstrip('\n').split('|',3); u=by.get(h)
    if not u: print('NOUNIT',h); continue
    seen.add(u); c1=n(cl).lower().replace('#','') in n(text(u).lower().replace('#','')); k=code(f)
    bad=[p for p in pat.split('&&') if (n(p.lstrip('~')) in k)==p.startswith('~')]
    if c1 and not bad: ok[G[u]]+=1
    else: print(f'MISS F{G[u]} {u}', '' if c1 else f'clause gone: {cl!r}',bad)
tot=collections.Counter(G.values())
for k in sorted(tot): print(f'RESULT v2_finding_{k}={ok[k]} of {tot[k]} units')
print('UNROWED',[u for u in G if u not in seen]); print(f'RESULT v2_total={sum(ok.values())} of {len(G)}')
