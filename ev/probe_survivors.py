"""Reviewer-built: which survivors at head ad1ea5dc9aa9ef8a6fb6d5d612b25447dd576d97 change behaviour.
Run from a checkout: PYTHONPATH=tests/hastub:custom_components:tests python3 probe_survivors.py"""
import re,types,sys,importlib
from datetime import datetime,timedelta,timezone
from heatpump_optimizer import dhw_learning as d, pump_signals as p
from pathlib import Path
def mut(mod,old,new):
    s=Path(mod.__file__).read_text(); assert s.count(old)==1,(s.count(old),old)
    m=types.ModuleType(mod.__name__+'_m'); m.__package__=mod.__package__; m.__file__=mod.__file__
    sys.modules[m.__name__]=m; exec(compile(s.replace(old,new),'m','exec'),m.__dict__); return m
T=datetime(2026,1,14,6,30,tzinfo=timezone.utc)
def cl(m,mins,falling):
    s=m.ChargeSettle(); s.classify(T,True,False); s.advance(True,False,[50.,0.,.25,6,False])
    return s.classify(T+timedelta(minutes=mins),False,False,falling=falling)
F='return 0.02 < dt_h <= DHW_COOLING_MAX_SAMPLE_HOURS and drop >= 0.15 and drop / dt_h - standby_at(prev_temp) > 0.05'
def fall(m,h,drop,sb): return m._is_falling(T+timedelta(hours=h),50.-drop,50.,T,lambda t:sb)
rows=[('dhw_learning.py:124 CMP_BOUND','elapsed_h <= DHW_CHARGE_SETTLE_HOURS or','elapsed_h < DHW_CHARGE_SETTLE_HOURS or',lambda m:cl(m,15,False)),
('dhw_learning.py:125 CMP_BOUND','elapsed_h <= 2.0 *','elapsed_h < 2.0 *',lambda m:cl(m,30,True)),
('dhw_learning.py:168 CMP_BOUND dt_h<=MAX',F,F.replace('<= DHW','< DHW'),lambda m:fall(m,d.DHW_COOLING_MAX_SAMPLE_HOURS,5.,0.)),
('dhw_learning.py:168 CMP_BOUND 0.02<',F,F.replace('0.02 <','0.02 <='),lambda m:fall(m,0.02,5.,0.)),
('dhw_learning.py:168 CMP_BOUND drop>=0.15',F,F.replace('drop >= 0.15','drop > 0.15'),lambda m:m._is_falling(T+timedelta(hours=.25),0.,0.15,T,lambda t:0.)),
('dhw_learning.py:168 CMP_BOUND >0.05',F,F.replace('> 0.05','>= 0.05'),lambda m:m._is_falling(T+timedelta(hours=4) if d.DHW_COOLING_MAX_SAMPLE_HOURS>=4 else T+timedelta(hours=1),0.,0.25,T,lambda t:0.25/(4 if d.DHW_COOLING_MAX_SAMPLE_HOURS>=4 else 1)-0.05))]
print('DHW_COOLING_MAX_SAMPLE_HOURS',d.DHW_COOLING_MAX_SAMPLE_HOURS)
for n,o,w,f in rows: a,b=f(d),f(mut(d,o,w)); print('RESULT',n,'base',a,'mutant',b,'DIFFERS' if a!=b else 'same')
m=mut(p,'if raw is None or str(raw).lower() in ("unknown", "unavailable"):','if False:')
V=[None,'unknown','unavailable','UNKNOWN','Unavailable','on','off','ON','True','false','1','0','',' unknown ',True,False,1,0]
print('RESULT pump_signals.py:644 GUARD_OFF differs on',[v for v in V if p._booster_flag(v)!=m._booster_flag(v)])
