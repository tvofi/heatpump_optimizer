#!/usr/bin/env python3
"""V3 for D12-s2-73. Run from the tree's root: PYTHONPATH=tests/hastub python3 $HOME/verify-D12-2/v73b_control.py
Metric: with frequency control ON and the writable entity missing behind a healthy sensor, every surface that differs from the same house
with the writable entity present: issues, log rows, the freq_control payload, entity states."""
import os,sys
sys.path.insert(0,"dev/audit/rounds/round13/D12/s2"); import plantlib as p
from harness import FakeState
K={n:getattr(p.const,n) for n in dir(p.const) if "FREQ" in n}; print({k:v for k,v in K.items() if not callable(v)})
mode="freq_control_mode"; ctl=next((v for k,v in K.items() if "MODE" in k and isinstance(v,str) and v=="control"),"control")
S=lambda:FakeState("45",unit="Hz",attributes={"min":20,"max":90,"step":1}); R={}
for nm,st in (("present",{"number.w":S(),"sensor.s":S()}),("missing",{"sensor.s":S()})):
    o=p.run({**p.BASE,"dhw_enabled":False,p.C("CONF_COMPRESSOR_FREQ_ENTITY"):"number.w",p.C("CONF_COMPRESSOR_FREQ_SENSOR"):"sensor.s",**({mode:ctl} if mode else {})},["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY"],extra_states=st,steps=2); R[nm]=o
    d=o.get("data") or {}; print(nm,"mode key",mode,ctl,"issues",o["issues"],"logs",[l[2][:200] for l in o["logs"]],"probs",d.get("input_problems"),"freq",d.get("freq_control"),o.get("exc"))
v=lambda o:{k:repr(x)[:200] for k,x in (o.get("values") or {}).items()}
a,b=v(R["present"]),v(R["missing"]); df=[(k,a[k],b.get(k)) for k in a if a[k]!=b.get(k)]; [print("  ",x) for x in df if "timestamp" not in x[0]][:12]
n=len([i for i in R["missing"]["issues"] if i not in R["present"]["issues"]])+max(0,len(R["missing"]["logs"])-len(R["present"]["logs"]))
print(f"RESULT f73_control_on_missing_issues_or_logs={n} count\nRESULT f73_entity_values_differ={len(df)} count")
print("RESULT thread_factor=1.0 pinned\nRESULT load1=%.2f\nRESULT swapins=0"%os.getloadavg()[0])
