import ast,subprocess,sys
H='a924c3d201867e011103d85e1d71e06a612e1f5f'
P={'freeze':'948da55b12','late':'91c379088d','claims':'3d54748ca9','last5':'b4297b96ab','hold':'cf0a003d54','seven':'543e81aec6','three':'3754bdc440','tests-last':'4fed66ae6f'}
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True).stdout
def names(rev):
    out={}
    for f in g('ls-tree','-r','--name-only',rev,'tests').split():
        if not f.endswith('.py'):continue
        try:t=ast.parse(g('show',f'{rev}:{f}'))
        except SyntaxError as e:print('SYNTAX',rev,f,e);continue
        for n in ast.walk(t):
            if isinstance(n,ast.Call) and n.args:
                fn=n.func.attr if isinstance(n.func,ast.Attribute) else getattr(n.func,'id','')
                if fn in('check','ok','_check','expect','pin'):
                    a=n.args[0]
                    s=a.value if isinstance(a,ast.Constant) else ''.join(v.value if isinstance(v,ast.Constant) else '{}' for v in a.values) if isinstance(a,ast.JoinedStr) else None
                    if isinstance(s,str):out.setdefault(s,f)
            if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.col_offset==0:out.setdefault('def '+n.name,f)
    return out
h=names(H);seen=set()
print('head',len(h))
for k,r in P.items():
    n=names(r);m=[(f,s) for s,f in n.items() if s not in h and s not in seen];seen|={s for _,s in m}
    print(f'== {k} {len(n)} missing {len(m)}')
    for f,s in sorted(m):print('  ',f,'|',s[:230])
