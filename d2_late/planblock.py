import sys
T=sys.argv[1]; sys.path[:0]=[T+"/tests/hastub",T+"/tests",T+"/custom_components"]
src=open(T+"/tests/features_plan.py").read().split("\n")
c=next(i for i,l in enumerate(src) if l.startswith("def _cbs_solve")); d=next(i for i,l in enumerate(src) if l.startswith("# A plan without a miss exists in every"))
head=[l for l in src[:c] if l.startswith(("import ","from ")) and "(" not in l]
pre=["from unittest import mock as _sa_mk","from heatpump_optimizer import optimizer as _dsp_om",'R=Results("t")']
body=src[c:d] if len(sys.argv)<3 else src[c:next(i for i,l in enumerate(src) if l.startswith("def _cbs_house"))]
exec(compile("\n".join(head+pre+body),"ft","exec"))
if len(sys.argv)>2:
    import time
    for cell in [(c,px,o) for px in ((0.1,6.0),(0.5,1.5)) for c in (21.2,23.0) for o in (None,55.0)]:
        t=time.process_time(); r,k=_cbs_solve(*cell); print(cell,k,round(r.dhw_breach_cost,2),round(time.process_time()-t,1),flush=True)
