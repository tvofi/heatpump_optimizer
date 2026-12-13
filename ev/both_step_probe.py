import sys,re
sys.argv=["block_duty"]
import block_duty as bd
src=open("tests/block_duty.py").read()
# locate the enclosing function that defines step(); exec it with a patched check to capture step
import inspect
fn=None
for name,obj in vars(bd).items():
    if callable(obj) and getattr(obj,"__name__","")=="_dhw_evidence": fn=obj
res={}
def fake_check(label, pred):
    pass
code=inspect.getsource(fn)
code=code.replace("def _dhw_evidence(","def _probe_dhw_evidence(",1)
code+="\n    for d in (None,'hot_water','heating','defrost'):\n        for e in ({},{'assumed':True}):\n            for sel in ('Heating + DHW','DHW (Hot Water)'):\n                r=step('both',select=sel,duty=d,**e); print('RESULT planned=both select=%s assumed=%s duty=%s actual=%s verdict=%s dhw_min=%s'%(sel.replace(' ','_'),bool(e),d,r['actual'],r['verdict'],r['dhw_min']))\n"
g=dict(vars(bd)); g["check"]=fake_check
exec(code,g); g["_probe_dhw_evidence"]()
