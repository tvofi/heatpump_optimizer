import ast,subprocess,re
g=lambda *a:subprocess.run(['git','-C','TREE',*a],capture_output=True,text=True).stdout
H,F,L,B='a924c3d201867e011103d85e1d71e06a612e1f5f','948da55b12','91c379088d','a5b4956115'
def keys(r):
    t=ast.parse(g('show',f'{r}:tests/guard_pins.py'));o={}
    for fn in t.body:
        for n in ast.walk(fn):
            ks=[k for k in n.keys] if isinstance(n,ast.Dict) else [n.slice] if isinstance(n,ast.Subscript) and isinstance(n.ctx,ast.Store) else [n.args[0]] if isinstance(n,ast.Call) and getattr(n.func,'attr','')=='check' and n.args else []
            for k in ks:
                s=ast.unparse(k) if k is not None else ''
                if len(s)>22 and isinstance(k,(ast.Constant,ast.JoinedStr)):o[s]=getattr(fn,'name','?')
    return o
h,f,l,b=map(keys,(H,F,L,B));print(len(h),len(f),len(l),len(b))
print('F lost in H');[print('  ',v,k[:200],'| inL',k in l,'inB',k in b) for k,v in f.items() if k not in h]
print('L new lost in H');[print('  ',v,k[:200]) for k,v in l.items() if k not in h and k not in b]
m=[(v,k) for k,v in l.items() if k not in h and k in b];print('L old, gone in H',len(m),'of which still in F',sum(k in f for _,k in m))
for v,k in m:print('   ',v,k[:150])
