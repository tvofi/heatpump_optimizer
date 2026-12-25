import ast,subprocess,sys
B,H=sys.argv[1:3]
show=lambda r,f: subprocess.run(['git','show',f'{r}:{f}'],capture_output=True,text=True,check=True).stdout
files=subprocess.run(['git','diff','--name-only',B,H],capture_output=True,text=True).stdout.split()
def strip(t,docs):
    t=ast.parse(t)
    for n in ast.walk(t):
        if isinstance(n,(ast.Module,ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str):
            docs.append(n.body[0].value.value); n.body[0].value.value='DOC'
    return t
for f in files:
    if not f.endswith('.py'): continue
    a,b=show(B,f),show(H,f); da,db=[],[]; ta,tb=strip(a,da),strip(b,db)
    print(f,'same code' if ast.dump(ta)==ast.dump(tb) else 'CODE DIFFERS','docs changed',sum(x!=y for x,y in zip(da,db)),'uses __doc__','__doc__' in b,'lines',a.count('\n'),b.count('\n'))
    if ast.dump(ta)!=ast.dump(tb):
        ca=[n.value for n in ast.walk(ta) if isinstance(n,ast.Constant)]; cb=[n.value for n in ast.walk(tb) if isinstance(n,ast.Constant)]
        for x,y in zip(ca,cb):
            if x!=y: print('   -',repr(x)[:400]); print('   +',repr(y)[:400])
        if len(ca)!=len(cb): print('   constants',len(ca),len(cb))
