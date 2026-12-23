"""Reviewer-built. The repair's pump_signals simplification against the reviewed head's, over raw values and all latch states.
Usage: PYTHONPATH=tests/hastub:custom_components:tests python3 probe_equiv.py <checkout>"""
import sys, subprocess, itertools, types
from heatpump_optimizer import pump_signals as new
src = subprocess.check_output(["git","-C",sys.argv[1],"show","ad1ea5dc9aa9ef8a6fb6d5d612b25447dd576d97:custom_components/heatpump_optimizer/pump_signals.py"],text=True)
old = types.ModuleType("heatpump_optimizer.pump_signals_old"); old.__package__="heatpump_optimizer"; sys.modules[old.__name__]=old; exec(src, old.__dict__)
raws=[None,"unknown","unavailable","Unknown"," unknown ","UNAVAILABLE","on","off","ON"," off","",0,1,"0","1","0.0","2","nan","inf","1e309",True,False,"heat","idle","none","None","true","false","yes","no"]
bad=[r for r in raws if old._booster_flag(r) is not new.parse_bool(r)]
print("RESULT raw values",len(raws),"flag differs on",bad)
print("RESULT edge pairs",len(raws)**2,"differ",sum(old.booster_rising_edge(a,b)!=new.booster_rising_edge(a,b) for a in raws for b in raws))
class E: pass
def go(m,latch,b,s):
    e=E()
    if latch is not None: m._BOOSTER_UNSUBS[e]=[None,latch]
    r=m.claim_cycle_booster_edge(e,b,s); return r,(m._BOOSTER_UNSUBS.get(e) or [0,None])[1]
for latch,b,s in itertools.product((None,False,True),(None,False,True),(False,True)):
    o,n=go(old,latch,b,s),go(new,latch,b,s)
    if o!=n: print("RESULT claim differs latch=%s booster=%s started=%s old=%s new=%s"%(latch,b,s,o,n))
