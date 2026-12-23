"""docpert.py s5|s7 <tree>: judge's perturbations for the document findings.
For every document: base count; `edit` = one counted sentence rewritten on disk (a private hard copy of the tree) -> must fall by >=1 and not to 0 unless n=1;
`fact` = the files the deciding commands read are blanked, the document left alone -> how many rows stop reading contradicted.
One RESULT line per document."""
import os,re,sys,subprocess,shutil,tempfile,inspect
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
which,tree=sys.argv[1:3]
H='dev/audit/rounds/round12/D6/'+which+'/'
env=dict(os.environ,PYTHONPATH='tests/hastub',REPO=tree,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
rx=lambda s: r'[\s>|*#-]+'.join(re.escape(w) for w in s.split())
def copy():
    d=tempfile.mkdtemp(prefix='dp'); subprocess.run(f'cd {tree} && tar cf - --exclude=./.git --exclude=./dev/audit/rounds/round[1-9] --exclude=./dev/audit/rounds/round1[01] . | tar xf - -C {d}; cp {tree}/.git {d}/.git',shell=True,check=True); return d
if which=='s5':
    R=[l.rstrip('\n').split('\t') for l in open(tree+'/'+H+'LEDGER.tsv')]; R=[r for r in R if r[5] in('false','stale')]
    sys.path[:0]=[tree+'/tools/audit']; import text_ledger
    docs={}
    for r in R: docs.setdefault(r[0].split('#')[0],[]).append(r)
    cmdsrc={d:' '.join(r[3] for r in rs) for d,rs in docs.items()}
    sent={d:[u[-1] for r in rs for u in text_ledger.units_of(d,Path(tree,d).read_text(),'D6') if u[0]==r[0]] for d,rs in docs.items()}
    cmd=lambda d:['python3',H+'stale_rows.py','--file',d]; pat=r'contradicted_sentences=(\d+)'
else:
    os.chdir(tree); sys.path[:0]=[tree+'/'+H,tree+'/tools/audit']
    import probes
    docs={}
    for p in probes.PROBES:
        if not p.get('control'): docs.setdefault(p['doc'],[]).append(p)
    cmdsrc={d:' '.join(inspect.getsource(p['contradicted'])+str([c.cell_contents for c in (p['contradicted'].__closure__ or [])]) for p in ps) for d,ps in docs.items()}
    sent={d:[p['claim'] for p in ps] for d,ps in docs.items()}
    cmd=lambda d:['python3',H+'false_claims.py','--file',d]; pat=r'false_total=(\d+)'
def count(root,d):
    p=subprocess.run(cmd(d),cwd=root,env=env,capture_output=True,text=True,timeout=600)
    m=re.search(pat,p.stdout); return int(m[1]) if m else 'ERR:'+((p.stderr or p.stdout).strip().splitlines() or ['?'])[-1][:90]
def one(d):
    c=copy()
    try:
        n=count(c,d); f=Path(c,d); t=f.read_text(); e='nomatch'
        for s in sent[d]:
            t2,k=re.subn(rx(s.strip('`')),'This sentence was corrected by the judge.',t,count=1)
            if k: f.write_text(t2); e=count(c,d); break
        f.write_text(t)
        fs=[x for x in sorted(set(re.findall(r'[\w./-]+\.(?:py|sh|mjs|js|json|yml|yaml|md|txt|mdc)',cmdsrc[d]))) if x!=d and 'round12' not in x and Path(c,x).is_file()]
        for x in fs: Path(c,x).write_text('')
        a=count(c,d) if fs else 'nofiles'
        return f'RESULT {d} base={n} edit={e} fact={a} blanked={len(fs)}'
    finally: shutil.rmtree(c,True)
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one,docs): print(r,flush=True)
