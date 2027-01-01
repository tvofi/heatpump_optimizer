"""Judge pass 1: D14-s2-75, whose harness p2_stale_plants.py is not in the tree. metric: plant anchors of p2_fact_twice.py that match 0 times in the file they name.
run (repository root): PYTHONPATH=tests/hastub python3 p2_anchors.py ; expected 3 of 5, exact; perturbation: anchors searched in the whole package
"""
import sys,pathlib,subprocess
sys.path[:0]=['tools/audit/classes','tools/audit','tests','tests/hastub','custom_components']
import p2_fact_twice as p
P=pathlib.Path('custom_components/heatpump_optimizer');st=0;n=0;gone=0
allt=''.join(x.read_text() for x in P.glob('*.py'))
it=p.PLANTS.items() if isinstance(p.PLANTS,dict) else enumerate(p.PLANTS)
for k,v in it:
    v=v if isinstance(v,(list,tuple)) else [v];s=[x for x in v if isinstance(x,str)]
    f=next((x for x in s if x.endswith('.py')),None);a=max((x for x in s if x!=f),key=len,default='') if not f else next(x for x in s if x!=f and len(x)>12)
    c=(P/pathlib.Path(f).name).read_text().count(a) if f else -1;n+=1;st+=c==0;gone+=allt.count(a)==0;print('  ',k,f,c,repr(a[:60]))
print(f'RESULT stale_anchors={st} of {n}');print(f'RESULT perturbed_absent_from_the_package={gone} of {n}')
r=subprocess.run([sys.executable,'tools/audit/classes/p2_fact_twice.py','--control'],capture_output=True,text=True);print('RESULT control_rc=%d %s'%(r.returncode,(r.stderr.strip().splitlines() or [''])[-1][:140]))
