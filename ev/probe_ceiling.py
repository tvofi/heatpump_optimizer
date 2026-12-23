"""Reviewer-built probe (#4670), head ad1ea5dc9aa9ef8a6fb6d5d612b25447dd576d97: a store censored throughout, no sample at the top.
Run from a checkout: PYTHONPATH=tests/hastub:custom_components:tests python3 probe_ceiling.py"""
import inspect
from types import SimpleNamespace as NS
from heatpump_optimizer import draw_range as dr
cap=NS(plan_writes_power=lambda: False)
three='cfg_min_kw' in inspect.signature(dr.at_running_floor).parameters
def arm(draws,cfg_min):
    d=dr.DrawRange(); p=NS(min_electrical_power=cfg_min,max_electrical_power=6.0); kept=0
    for i,kw in enumerate(draws):
        if dr.at_running_floor(*((d,kw,cfg_min) if three else (d,kw))): continue
        d.observe_ceiling(kw,1.7e9+900*i); kept+=1
    b=dr.solve_band(d,p,cap,1.7e9+900*30); return kept,b.max_kw,b.reason
for n,a in {'store_only_all_floor':([1.5]*12,1.5),'cfg_low_8of12':([1.5]*8+[5.]*4,1.0),'cfg_low_11of12':([1.5]*11+[5.],1.0),'cfg_low_all_floor':([1.5]*12,1.0),'partial_all_1.8':([1.8]*12,1.5),'uncensored':([5.]*12,1.5)}.items(): print('RESULT',n,'kept=%d max_kw=%.2f reason=%s'%arm(*a))
