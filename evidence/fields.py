import ast,sys,subprocess
def fields(rev,path,cls):
    src=subprocess.run(['git','show',f'{rev}:{path}'],capture_output=True,text=True).stdout
    for n in ast.walk(ast.parse(src)):
        if isinstance(n,ast.ClassDef) and n.name==cls:
            return {s.target.id: ast.unparse(s) for s in n.body if isinstance(s,ast.AnnAssign)}
    return None
M='origin/main'; H=sys.argv[1]; MB=sys.argv[2]
p='custom_components/heatpump_optimizer/'
for cls in ['ArbiterState','FeedbackRun']:
    m=fields(M,p+'pump_arbiter.py',cls) or fields(M,p+'arbiter_record.py',cls)
    h=fields(H,p+'arbiter_record.py',cls)
    b=fields(MB,p+'pump_arbiter.py',cls)
    print(cls,'main-only:',sorted(set(m)-set(h)),'head-only:',sorted(set(h)-set(m)))
    for k in set(m)&set(h):
        if m[k]!=h[k]: print('  differs',k,'|',m[k],'|',h[k])
