"""Mutants of the diff's own lines against its two new checks, cut out of tests/entities.py and run alone."""
import sys,os,re,tempfile,shutil,importlib.util
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
W=Path.cwd(); src=(W/'tests/mutation_table.py').read_text(); ent=(W/'tests/entities.py').read_text(); yml=(W/'.github/workflows/tests.yml').read_text()
a=ent.index('_MUT_ST_DIR = Path('); b=ent.index('_mut_shutil.rmtree(_MUT_ST_DIR'); st=ent[a:b]
x=ent.index('_MUT_AN = "custom'); z=ent.index('_MUT_AN_WRONG = ',x); an='\nimport copy as _pv_copy, contextlib as _pv_ctx\n'+ent[x:z]
a=ent.index('_PT_COV = _PT_DOCS'); b=ent.index('R.check(\n    "and the arm fires on exactly'); pt=ent[a:b]
ca=ent.index("_PT_JOB_CANON = _yaml"); cb=ent.index("''')",ca)+4; canon=ent[ca:cb]
M=[('none',None,None,None),
('drop own-R test','m','self is vars(sys.modules["__main__"]).get("R")','True'),
('drop main-pid test','m','os.getpid() == main','True'),
('drop descendant kill','m','os.kill(int(pid), signal.SIGKILL)','pass'),
('drop own kill','m','            os.kill(main, signal.SIGKILL)\n','            pass\n'),
('EXTRA children only, no grandchildren','m','while more := {p for p, up in rows if up in tree} - tree:','if more := {p for p, up in rows if up in tree} - tree:'),
('EXTRA drop flushes','m','            sys.__stdout__.flush()\n            sys.__stderr__.flush()\n',''),
('stop=True first gone','S',0,None),('stop=True second gone','S',1,None),
('admit every driver','m','return bool(exits) and all(exits)','return True'),
('stopped not a kill','m','    if run.stopped:\n        return True\n',''),
('drop marker return','m','if marker and marker.exists():','if False:'),
('stop off in run_script','m','stop = (stop and script','stop = (False and script'),
('1c: arm waits again','y','  graders-head-copy:\n    if:','  graders-head-copy:\n    needs: [coverage]\n    if:'),
('1c: new job always skipped','y',"needs.graders-head-copy.outputs.coverage_ratchet == 'true'","needs.graders-head-copy.outputs.coverage_ratchet == 'yes'"),
('1c: output dropped','y','    outputs:\n      coverage_ratchet: ${{ steps.changed.outputs.coverage_ratchet }}\n',''),
('1c: run made harmless','y','          python3 tests/coverage_ratchet.py \\\n            --coverage "$RUNNER_TEMP/coverage/coverage.json"\n\n  # The closures','          python3 tests/coverage_ratchet.py --help\n\n  # The closures')]
def go(x):
    n,w,o,r=x; d=Path(tempfile.mkdtemp()); s,y=src,yml
    if w=='m': assert s.count(o)==1,(n,s.count(o)); s=s.replace(o,r)
    if w=='y': assert y.count(o)==1,(n,y.count(o)); y=y.replace(o,r)
    if w=='S':
        at=[i.start() for i in re.finditer(r',\s*stop=True\)',s)]; assert len(at)==2,at
        j=s.index('stop=True',at[o]); s=s[:at[o]]+s[j+9:]; w='m'
    (d/'mt.py').write_text(s); (d/'t.yml').write_text(y)
    (d/'go.py').write_text(f'''import sys,tempfile,subprocess
sys.path[:0]=[{str(W/"tests")!r},{str(W/"tests/hastub")!r}]
from pathlib import Path
import yaml as _yaml, importlib.util
from harness import Results
R=Results('m')
sp=importlib.util.spec_from_file_location('mt',{str(d/"mt.py")!r}); _mut=importlib.util.module_from_spec(sp); sys.modules['mt']=_mut; _mut.__file__={str(W/"tests/mutation_table.py")!r}; exec(compile(open({str(d/"mt.py")!r}).read(),_mut.__file__,'exec'),_mut.__dict__)
_mut.ROOT=Path({str(W)!r})
''' + (st+an if w!='y' else '') + '\n' + (f"_PT_DOCS={{'tests.yml':_yaml.safe_load(open({str(d/'t.yml')!r}).read())}}\n"+canon+"\nR.check('canon',_PT_DOCS['tests.yml']['jobs']['graders-head-copy']==_PT_JOB_CANON or n if False else {k:v for k,v in _PT_DOCS['tests.yml']['jobs']['graders-head-copy'].items()}==_PT_JOB_CANON)\n"+pt if w!='m' else ''))
    p=subprocess.run([sys.executable,str(d/'go.py')],capture_output=True,text=True,cwd=W,timeout=150); shutil.rmtree(d)
    f=[l.strip()[:150] for l in p.stdout.splitlines() if l.startswith('  FAIL')]
    e='' if 'Traceback' not in p.stderr else ' CRASH '+p.stderr.strip().splitlines()[-1][:120]
    return n,f,e
with ThreadPoolExecutor(4) as ex:
    for n,f,e in ex.map(go,M): print(('KILLED ' if f or e else 'LIVES  ') if n!='none' else 'CONTROL',n,f[:2],e)
