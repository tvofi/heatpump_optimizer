#!/usr/bin/env python3
"""D6 c_da_01 harness: the da.json curve_learning_enabled text's weekly creep limit against curve_learning.CurveLearner.
Usage (from tree root): PYTHONPATH=tests/hastub:. python3 curve_rate.py [ROOT]
Drives CurveLearner.record_day with a comfortable day every day for 70 days (and the weekly cap read from
the module), takes the largest bias drop in any 7-day window, and compares the stated limit parsed from each
da.json curve_learning_enabled leaf ("højst <n> tiendedele af en grad om ugen"). A row is false when the
stated limit differs from the code's cap MAX_DOWN_PER_WEEK. Prints RESULT false_rows=<n>."""
import sys,os,json,re,importlib
from datetime import datetime,timedelta,timezone
root=sys.argv[1] if len(sys.argv)>1 else '.'
sys.path.insert(0,root); sys.path.insert(0,os.path.join(root,'tests/hastub'))
cl=importlib.import_module('custom_components.heatpump_optimizer.curve_learning')
L=cl.CurveLearner(); t0=datetime(2026,1,1,12,tzinfo=timezone.utc); b=[]
for i in range(70):
    L.record_day(t0+timedelta(days=i),1.0); b.append(L.bias)
drop=max(b[i]-b[i+7] for i in range(len(b)-7))
print(f'measured max 7-day drop={drop:.3f} K; MAX_DOWN_PER_WEEK={cl.MAX_DOWN_PER_WEEK}')
W={'en':1,'to':2,'tre':3,'fire':4,'fem':5,'seks':6,'syv':7,'otte':8,'ni':9}
def leaves(v):
    if isinstance(v,dict):
        for k,x in v.items(): yield from ((k2,y) for k2,y in leaves(x)) if isinstance(x,dict) else [(k,x)]
da=json.load(open(os.path.join(root,'custom_components/heatpump_optimizer/translations/da.json')))
bad=n=0
for k,v in leaves(da):
    if k=='curve_learning_enabled' and isinstance(v,str):
        m=re.search(r'højst (\w+) tiendedele af en grad om ugen',v); n+=1
        stated=W.get(m.group(1))/10 if m else None
        ok = stated is not None and abs(stated-cl.MAX_DOWN_PER_WEEK)<1e-9 and drop<=stated+1e-9
        print(f'leaf stated={stated} code cap={cl.MAX_DOWN_PER_WEEK} -> {"true" if ok else "false"}'); bad+=not ok
print(f'RESULT checked={n}'); print(f'RESULT false_rows={bad}')
