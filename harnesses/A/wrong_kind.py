"""D4-k2 A non-finding harness: a value of the wrong physical kind typed into each numeric option.

Measures: for every NumberSelector on every numeric config page and every options
page, the default posted as negative, below min, above max, x1000 (W into kW), x0.001
and, on degC fields, the degC default converted to degF; outcome counted as
("schema" = the page's own selector refuses it, "error" = step error key, "accepted").
Count's key: the page data_schema / step result.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D4-k2/A/wrong_kind.py
Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. RESULT lines: numeric_fields, <case>_<outcome> counts.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _drive import *  # noqa: E402,F403
pages=[('config',s) for s in ('temperature','building_extras','thermal','zones','dhw','weather_sensitivity','building_describe','quick_setup')]+[('options',p.step) for p in cf._OPTION_PAGES]
from collections import Counter
C=Counter(); acc=[]
nf=0
for tag,st in pages:
    fl=new_config() if tag=='config' else new_options()
    r=run(getattr(fl,'async_step_'+st)(None)); sch=r.get('data_schema')
    for sec,k,m,v in fields(sch):
        if kind(v)!='NumberSelector': continue
        nf+=1
        c=v.config; d=default_of(m) or c.get('min',0) or 1; u=c.get('unit_of_measurement')
        cases={'neg':-abs(d) if d else -1,'below_min':c.get('min',0)-1,'above_max':c.get('max',1e6)+1,'x1000':d*1000 if d else 1000,'x0.001':d/1000}
        if u in ('°C',): cases['fahrenheit']=d*9/5+32
        for name,val in cases.items():
            fl=new_config() if tag=='config' else new_options()
            o=submit(fl,st,{k:val})
            C[(name,o[0])]+=1
            if o[0]=='accepted' and name not in ('x0.001',): acc.append((tag,st,k,u,name,val,c.get('min'),c.get('max')))
print(f'RESULT numeric_fields={nf} count')
for k,v in sorted(C.items()): print(f'RESULT {k[0]}_{k[1]}={v} count')
for a in acc: print(a)
footer(0, 0)
