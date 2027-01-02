import yaml,json,sys,subprocess,difflib
def files(ref):
    o=subprocess.run(['git','ls-tree','-r','--name-only',ref,'.github'],capture_output=True,text=True).stdout.split()
    return {f:yaml.safe_load(subprocess.run(['git','show',f'{ref}:{f}'],capture_output=True,text=True).stdout) for f in o if f.endswith('.yml') and '/workflows/' in f}
def flat(ref):
    out=[]
    for f,d in files(ref).items():
        out.append((f,'on',json.dumps(d.get(True,d.get('on')),sort_keys=True))); 
        for k in d:
            if k not in (True,'on','jobs'): out.append((f,k,json.dumps(d[k],sort_keys=True)))
        for j,b in (d.get('jobs') or {}).items():
            for k,v in b.items():
                if k!='steps': out.append((f,j,k,json.dumps(v,sort_keys=True)))
            for i,s in enumerate(b.get('steps') or []):
                out.append((f,j,'step',i,json.dumps(s,sort_keys=True)))
    return out
a,b,c=[flat(x) for x in sys.argv[1:4]]
def cnt(x): return len({(r[0],r[1]) for r in x if len(r)>3}), sum(1 for r in x if r[2]=='step')
print('jobs,steps base/p1/p2',cnt(a),cnt(b),cnt(c))
for n,x,y in(('p1',a,b),('p2',b,c)):
    print('==',n)
    A,B=set(x),set(y)
    for r in sorted(map(str,A-B)): print('-',r[:60], len(r))
    for r in sorted(map(str,B-A)): print('+',r[:60], len(r))
