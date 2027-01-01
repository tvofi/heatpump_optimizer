"""v06_lane_end_to_end.py (D11-s3-06). METRIC: exit status of the lane's whole command (mutation_table.main with the arguments tests.yml's `mutation` job passes)
over a real commit that adds unpinned production sites, when every driver run is (a) timed out, (b) failing a check, (c) green so that every mutant survives.
Also prints the condition under which mutation-pins runs. Only run_script is replaced. RUN: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 v06_lane_end_to_end.py
Arms *-pinned: the same with the added sites taken as having a disposition (unpinned_sites returns []).
EXPECTED: while the sites have no disposition every arm exits 1 before any baseline runs; once they have one, a and b exit 0."""
import contextlib, inspect, io, tempfile
from common import *
d=tempfile.mkdtemp(); c=d+'/c'; g=lambda *a: subprocess.run(['git',*a],cwd=c,check=True,capture_output=True,text=True).stdout.strip()
subprocess.run(['git','clone','-q',R,c],check=True); g('checkout','-q','-B','main'); g('config','user.name','x'); g('config','user.email','x@example.invalid')
base=g('rev-parse','HEAD'); g('update-ref','refs/remotes/origin/main',base); g('checkout','-q','-b','b')
p=sys.argv[1] if len(sys.argv)>1 else 'custom_components/heatpump_optimizer/thermal_model.py'
open(f'{c}/{p}','a').write('\n\ndef _planted_limit(a: float, b: float) -> float:\n    """Planted by v06."""\n    if a > b + 3.0:\n        return a * 2.0\n    return b - 1.0\n'); g('commit','-qam','plant')
os.chdir(c); sys.path[:0]=[c+'/tests',c+'/tests/hastub']; import mutation_table as mt
P=inspect.signature(mt.ScriptRun).parameters
def fake(kind):
    def f(script,cwd,timeout,extra_args=None,extra_env=None):
        kw=dict(rc={'timeout':mt.TIMEOUT_RC,'failing':1,'green':0}[kind],failed=int(kind=='failing'),seconds=5.0,stdout='FAIL a check\n' if kind=='failing' else '',stderr='',timed_out=kind=='timeout'); kw={k:v for k,v in kw.items() if k in P}
        return mt.ScriptRun(**kw)
    return f
real=mt.run_script; res={}
ups=mt.unpinned_sites
for k in ('timeout','failing','green','timeout-pinned','failing-pinned','green-pinned'):
    mt.unpinned_sites=(lambda *a,**kw: []) if k.endswith('pinned') else ups
    mt.run_script=fake(k.split('-')[0]); o=io.TextIOWrapper(io.BytesIO(),encoding="utf-8",write_through=True)
    with contextlib.redirect_stdout(o): 
        try: rc=mt.main(['--scope','changed','--base','origin/main','--max','10','--jobs','3','--budget-minutes','120'])
        except SystemExit as e: rc=e.code
    t=o.buffer.getvalue().decode(); res[k]=rc; print(f'## {k}: lane exit {rc}; INCONCLUSIVE {"INCONCLUSIVE" in t}; planted sites named {t.count("_planted_limit")}'); print(t[-700:])
y=__import__('yaml').safe_load(open('.github/workflows/tests.yml'))['jobs']; print('mutation-pins if:',' '.join(y['mutation-pins']['if'].split()))
print(f'RESULT green_exit_unpinned_sites_added={sum(res[k]==0 for k in ("timeout","failing"))} of 2'); print(f'RESULT green_exit_once_pinned={sum(res[k+"-pinned"]==0 for k in ("timeout","failing"))} of 2'); print(f'RESULT null_surviving_exit={res["green"]}'); tail()
