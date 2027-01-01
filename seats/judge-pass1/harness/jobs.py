# builds job scripts: base arm and, where the finding names a harness flag, the perturbed arm
import re,random,sys
sys.path.insert(0,__import__('os').environ['HOME']+'/work')
from must import *
def sub(c):
    H=os.environ['HOME']
    c=c.replace('<plan.json>','/tmp/judgepd/plandata.json').replace('$TMPDIR/plandata.json','/tmp/judgepd/plandata.json').replace('<pwlane>','/opt/node22/lib').replace('$HOME/pwlane','/opt/node22/lib').replace('<git checkout>','$REPO').replace('<git repo>','$REPO').replace('<repo>','$REPO').replace('<jinja2+pyyaml>',H+'/work/jj').replace('HPO_PY=<python>','HPO_PY='+H+'/venv-ci/bin/python3')
    return re.sub(r'PLAYWRIGHT_BROWSERS_PATH=\S+ ','',c)
def jobs(ids,out):
    os.makedirs(out,exist_ok=True);FI={f['id']:f for f in F};L=[]
    for i in ids:
        f=FI[i];c=f['evidence']['command'];r=R.get(i) or {}
        seat='-'.join(i.split('-')[:2]);hp=f['evidence'].get('harness_path','')
        wd=H+'/work/base'
        if hp and not os.path.exists(f'{wd}/{hp}') and os.path.exists(f'{H}/audit-r13-{seat}/{hp}'): wd=f'{H}/audit-r13-{seat}'
        c=re.sub(r'\s*\[--[^\]]*\]','',c)
        c=sub(c);src=''
        try: src=open(f'{wd}/{hp}').read()
        except Exception: pass
        txt=f['perturbation']['change']+' '+str(r.get('command',''))
        fl=[x for x in dict.fromkeys(re.findall(r'--[a-z][\w-]*(?:[ =][\w./-]+)?',txt)) if x.split()[0].split('=')[0] in src and x.split()[0] not in c]
        arms={'base':c}
        for k,x in enumerate(fl[:2]):
            p=x
            if ' ' in x and f"'{x.split()[0]}', action='store_true'" in src.replace('"',"'"): p=x.split()[0]
            arms['pert%d'%k]=c+' '+p
        for a,cmd in arms.items():
            n=f'{out}/{i}.{a}'
            open(n+'.sh','w').write(f'''. $HOME/.boxcomms.env
export REPO={wd} OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PATH=$HOME/venv-ci/bin:$PATH
export TMPDIR=$(mktemp -d); export HPO_PLANDATA=/tmp/judgepd/plandata.json NODE_PATH=${{NODE_PATH:-/opt/node22/lib/node_modules}}
cd {wd}; s=$(date +%s); l=$(cut -d' ' -f1 /proc/loadavg)
( {cmd} ) > {n}.log 2>&1; rc=$?
echo "JUDGE rc=$rc secs=$(( $(date +%s)-s )) load1_start=$l" >> {n}.log
''');L.append(n+'.sh')
    open(out+'/list','w').write('\n'.join(L)+'\n');return L
if __name__=='__main__':
    A=[f['id'] for f in F if (w:=why(f)) and w!=['norow'] and f['id'][:3] not in('D5-','D6-')]
    clean=sorted(f['id'] for f in F if not why(f));S=random.Random(13).sample(clean,30)
    json.dump(S,open(H+'/work/sample.json','w'));print('sample',S)
    N=[f['id'] for f in F if why(f)==['norow'] and f['id'].split('-')[0] in('D0','D9','D14')]
    print(len(jobs(A,H+'/work/jA')),len(jobs(S,H+'/work/jS')),len(jobs(N,H+'/work/jN')))
