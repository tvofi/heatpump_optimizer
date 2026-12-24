import ast,sys,io,contextlib
from pathlib import Path
root=Path(sys.argv[1]); p=root/'tools/release/stamp.py'
sys.path.insert(0,str(p.parent)); import stamp
hits=set(); o=stamp.Refuse.__init__
def rec(self,*a,**k):
    f=sys._getframe(1)
    if f.f_code.co_filename==str(p): hits.add(f.f_lineno)
    return o(self,*a,**k)
stamp.Refuse.__init__=rec
b=io.StringIO()
with contextlib.redirect_stdout(b): rc=stamp.self_test()
src=p.read_text(); t=ast.parse(src); sites=[]
for fn in t.body:
    if isinstance(fn,ast.FunctionDef) and fn.name not in('self_test','_stamp_run_rows'):
        for n in ast.walk(fn):
            if isinstance(n,ast.Raise) and isinstance(n.exc,ast.Call) and getattr(n.exc.func,'id','')=='Refuse': sites.append((n.lineno,n.end_lineno,fn.name))
miss=[s for s in sites if not any(s[0]<=h<=s[1] for h in hits)]
print(root.name,'rc',rc,'sites',len(sites),'unreached',len(miss),miss)
