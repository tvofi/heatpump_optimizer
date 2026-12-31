import json,os,pathlib,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
W=pathlib.Path(os.environ['HOME'])/'w'; R=pathlib.Path('<repo>'); S=json.loads((W/'sites.json').read_text())
rel='custom_components/heatpump_optimizer'; text=(R/rel/'zone_physics.py').read_text().split('\n')
def var(i):
    d=W/'v'/str(i)
    if not d.exists():
        d.mkdir(parents=True); shutil.copytree(R/rel,d/'heatpump_optimizer',ignore=shutil.ignore_patterns('__pycache__'))
        if i!='base':
            L=list(text); s=S[int(i)]; assert L[s['line']-1]==s['old']; L[s['line']-1]=s['new']; (d/'heatpump_optimizer/zone_physics.py').write_text('\n'.join(L))
    return d
if __name__=='__main__':
    a,b=sys.argv[1:3]; ids=['base']+[x for x in sys.argv[3:]]; core=os.environ.get('OPENBLAS_CORETYPE','')
    def go(i):
        return i,subprocess.run([sys.executable,str(W/'eq.py'),a,b],env={**os.environ,'PKG':str(var(i))},capture_output=True,text=True)
    with ThreadPoolExecutor(2) as ex: res=dict(ex.map(go,ids))
    base=res['base'].stdout.splitlines(); print('base',len(base),'exc',sum('EXC' in x for x in base),[x for x in base if 'EXC' in x][:3],res['base'].stderr[-300:])
    for i in ids[1:]:
        o=res[i].stdout.splitlines(); d=[x.split()[0] for x,y in zip(o,base) if x!=y]; print(i,S[int(i)]['line'],S[int(i)]['kind'],core,'differ',len(d),'of',len(base),d[:8])
