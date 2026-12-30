"""notice4.py (cwd = tree): finding 3 of the brc3 review. Which limit is named to the owner when a cycle ends short, over store maximum x pump outlet limit x who runs the cycle x cause. Reads the tree's own _cycle_limit(s)_c and judge."""
import sys; sys.path[:0]=['tests/hastub','tests','custom_components']
import inspect, json
from types import SimpleNamespace as NS
from heatpump_optimizer import thermal_model as tm, legionella as lg, running_cycle as rc
two=hasattr(lg,'_cycle_limits_c')
for combi in (True,False):
  for store in (50.,55.,59.4,59.5,70.):
    for out in (None,50.,55.,65.):
      for own in (False,True):
        for cause in ('stopped','programme_off'):
          p=tm.ThermalParameters(one_store=combi,dhw_enabled=True,mixing_valve_mode='manual',buffer_max_temp=store,buffer_tank_volume=300.,pump_max_outlet_c=out)
          lim=lg._cycle_limits_c(p,NS(controlling=own,memo=own)) if two else (lg._cycle_limit_c(p,own),)
          kw=dict(outlet_limit_c=lim[0]); kw.update(store_max_c=lim[1]) if two else None
          caps=[(c,n) for c,n in ((None if own else out,'max_outlet'),(store if combi else None,'store_max')) if c is not None and c<59.5]
          want={n for c,n in caps if c==min(caps)[0]} if caps and cause!='programme_off' else {cause}
          v=rc.judge(peak=min([c for c,_ in caps]+[49.]),target=60.,why=None,cause=cause,unhonoured=False,probe=True,pending=False,attempt_peak=None,margin_k=.5,**kw)
          ok=v.notice in want
          if not ok: print('WRONG combi',combi,'store',store,'outlet',out,'own programme',own,cause,'-> told',v.notice,'should be',want)
          n=globals().get('n',0)+1; bad=globals().get('bad',0)+(not ok)
print('cases',n,'wrong',bad)
for f in ('strings.json','translations/en.json','translations/sv.json','translations/de.json','translations/fi.json','translations/nb.json','translations/da.json'):
    j=json.load(open('custom_components/heatpump_optimizer/'+f))['issues']; print(f,{k:sorted(set(__import__('re').findall(r'\{(\w+)\}',v.get('description','')))) for k,v in j.items() if 'store_max' in k})
