"""Reviewer-built: behaviour of the five sites left to features.py, head ad1ea5dc9aa9ef8a6fb6d5d612b25447dd576d97.
Run: PYTHONPATH=tests/hastub:custom_components:tests python3 probe_survivors2.py"""
import types,sys
from pathlib import Path
from heatpump_optimizer import pump_signals as p, heat_energy as h, draw_range as d
def mut(mod,old,new):
    s=Path(mod.__file__).read_text(); assert s.count(old)==1,(s.count(old),old)
    m=types.ModuleType(mod.__name__+'_n'); m.__package__=mod.__package__; m.__file__=mod.__file__
    sys.modules[m.__name__]=m; exec(compile(s.replace(old,new),'m','exec'),m.__dict__); return m
class E: pass
def seq(m,steps):
    e=E(); m._BOOSTER_UNSUBS[e]=[None,False]; out=[]
    for latch,flag,started in steps:
        if latch is not None: m._BOOSTER_UNSUBS[e][1]=latch
        out.append(m.claim_cycle_booster_edge(e,flag,started))
    return out
S=[(True,True,True),(None,False,False),(None,True,True)]   # listener booked a run, its off event was missed, the next run is seen only by the cycle
G='    if dhw_booster is False:\n        slot[1] = False\n        return False\n'
print('RESULT pump_signals.py:688 GUARD_OFF base',seq(p,S),'mutant',seq(mut(p,G,G.replace('dhw_booster is False','False')),S))
x=mut(p,G,G.replace('return False','pass'))
print('RESULT pump_signals.py:690 RETURN_DEL differs on',[(b,s,l) for b in (True,False,None) for s in (True,False) for l in (True,False) if not(b is False and s) and seq(p,[(l,b,s)])!=seq(x,[(l,b,s)])],'(started implies booster on)')
r=d.DrawRange(); [r.observe_ceiling(k,1.7e9+900*i) for i,k in enumerate([1.5]*10+[5.]*2)]
y=mut(d,'if d > bound) >= CEILING_OVERDRAWS','if d > bound) > CEILING_OVERDRAWS')
print('RESULT draw_range.py:979 >=N to >N base',d.ceiling_contradicted(r),'mutant',y.ceiling_contradicted(r))
A=h.Attribution(2.,0.,False); z=mut(h,'tank_rise_k > unplanned','tank_rise_k >= unplanned')
print('RESULT heat_energy.py:381 base',h.unplanned_charge(A,1.0),'mutant',z.unplanned_charge(A,1.0))
