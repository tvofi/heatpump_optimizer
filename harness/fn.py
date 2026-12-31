import ast,subprocess,difflib
g=lambda *a:subprocess.run(['git','-C','TREE',*a],capture_output=True,text=True).stdout
H,F,L,B='a924c3d201867e011103d85e1d71e06a612e1f5f','948da55b12','91c379088d','a5b4956115'
def fns(r,f):
    s=g('show',f'{r}:{f}');t=ast.parse(s);return {n.name:ast.unparse(n) for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))},t
f='tests/guard_pins.py'
(h,t),(a,_),(b,_),(o,_)=[fns(r,f) for r in (H,F,L,B)]
used={n.id for n in ast.walk(t) if isinstance(n,ast.Name)}|{n.attr for n in ast.walk(t) if isinstance(n,ast.Attribute)}
print('defs H',len(h),'F',len(a),'L',len(b));print('UNCALLED',[n for n in h if n not in used and n!='main'])
print('in F not H',[n for n in a if n not in h]);print('in L not H, new since base',[n for n in b if n not in h and n not in o])
print('in L not H, was in base; in F?',[(n,n in a) for n in b if n not in h and n in o])
for n,x in h.items():
    if n=='main' or x in(a.get(n),b.get(n)):continue
    p=a.get(n) or b.get(n)
    if not p: print('\n#### NEW',n,len(x.splitlines()),'lines');continue
    d=[l[:260] for l in difflib.unified_diff(p.splitlines(),x.splitlines(),lineterm='',n=0) if l[0] in '+-' and l[:3] not in('+++','---')]
    print('\n#### CHANGED',n,'vs','F' if n in a else 'L',len(d));print('\n'.join(d[:45]))
# kept one side though the other side changed it
for n,x in h.items():
    if n in a and n in b and a[n]!=b[n] and b[n]!=o.get(n) and a[n]!=o.get(n) and x in(a[n],b[n]):print('BOTH SIDES CHANGED, took',n,'F' if x==a[n] else 'L')
