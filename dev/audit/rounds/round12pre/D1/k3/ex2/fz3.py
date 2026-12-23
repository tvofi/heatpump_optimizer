#!/usr/bin/env python3
"""D1 R12-pre k3 ex2 non-finding sweep fz3: drives the real parsers/loaders with hostile inputs and prints every
exception type that escapes (dict printed last; {} or only unsanitized/unreachable rows = no finding).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/ex2/fz3.py
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674
"""
import os
for _t in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
import random, sys, math, traceback
sys.path.insert(0,"custom_components")
from datetime import datetime, timezone
from heatpump_optimizer import debugger, fault_log, grid_fee, drift, entry_config
rnd=random.Random(3)
S=["on","off","unknown","unavailable","nan","NaN","inf","-inf","1e400","-1e400","0","1","3.0","65535","65536","1e10","0x10","true","false","1"*5000,"9"*400,"\x00","é","a,b","-0","  1 ","1_000","१२",""]
bad={}
for s in S+[None]:
    for eid in ("sensor.x","binary_sensor.x","input_text.x","switch.x"):
        for n,f in (("trace_cell",debugger.trace_cell),("flag_text",fault_log.flag_text)):
            try:
                r=f(eid,s)
                if n=="trace_cell" and isinstance(r,str) and r.lower() in ("nan","inf","-inf"): bad.setdefault((n,"nonfinite"),(eid,s,r))
            except Exception as e: bad.setdefault((n,type(e).__name__),(eid,repr(s)[:40],str(e)[:80]))
for v in [None,"60","60.0",60.0,15,"x",float("nan"),float("inf"),10**400,"1e400",True,[60],{"a":1},"15"]:
    try: grid_fee.peak_window_shown({"peak_tariff_window":v} if True else {})
    except Exception as e: bad.setdefault(("peak_window_shown",type(e).__name__),(repr(v)[:40],str(e)[:60]))
from heatpump_optimizer.const import CONF_PEAK_TARIFF_WINDOW
for v in [10**400, float("nan"), "abc"]:
    try: print("pws",repr(v)[:20], grid_fee.peak_window_shown({CONF_PEAK_TARIFF_WINDOW:v}))
    except Exception as e: print("pws raise",repr(v)[:20],type(e).__name__)
alpha="0123456789:-=,;. \nJanFebMonTueSatSunmajokt-öå"
seeds=["Nov-Mar Mon-Fri 06:00-22:00 = 0.5","= 0.2","Jul 22-06 = 1,5","Sat-Sun=0.1; Mon 07:00-09:00=0.9"]
for i in range(30000):
    l=list(rnd.choice(seeds))
    for _ in range(rnd.randint(1,4)):
        p=rnd.randrange(len(l)+1); r=rnd.random()
        if r<.4: l.insert(p,rnd.choice(alpha))
        elif l: l[min(p,len(l)-1)]=rnd.choice(alpha)
    s="".join(l)
    for n,f in (("parse_rules",grid_fee.parse_rules),("valid_months",grid_fee.valid_months_spec)):
        try: f(s)
        except grid_fee.GridFeeError: pass
        except Exception as e: bad.setdefault((n,type(e).__name__),(s,str(e)[:80]))
ref=datetime(2026,1,1,tzinfo=timezone.utc)
for raw in [None,1,1.5,"x","2026-01-01","2026-01-01T00:00","2026-01-01T00:00+01:00","9"*5000,"2026-01-01T25:00",[1],{"a":1},b"x","\x00"]:
    for r in (ref, ref.replace(tzinfo=None)):
        try: drift.comparable_ts(raw, r)
        except Exception as e: bad.setdefault(("comparable_ts",type(e).__name__),(repr(raw)[:40],str(e)[:60]))
for v in [None,"1",1.9,float("nan"),float("inf"),"1"*5000,True,[1],"1.5",10**400]:
    try: entry_config._whole(v,None)
    except Exception as e: bad.setdefault(("_whole",type(e).__name__),repr(v)[:30])
for k,v in bad.items(): print(k,v)
