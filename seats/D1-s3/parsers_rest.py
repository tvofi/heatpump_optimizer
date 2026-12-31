#!/usr/bin/env python3
"""D1-s3 parsers_rest (D1.M6): the parser lines the cycle and the loader fuzz do not call.

Metric: escapes = calls that raise; accepted = hostile values that came back as an accepted
suggestion with a non-finite number in it. Assistant answers, Tibber token check, store files read
for the debug bundle, snapshot capture, ISO domain check, manual-plan channels.
Run (export root): PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3/parsers_rest.py
Perturbation: --no-guard (assistant._reject_constant returns the constant): constants_parsed goes from 0 to 42
(every such value is still refused by the kind validators, so nonfinite_accepted stays 0).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: linux cloud container, 4 cpu.
"""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k,"1")
import asyncio, json, math, pathlib, sys, tempfile
from datetime import datetime, timedelta, timezone
sys.path[:0]=["tests","custom_components","tests/hastub"]
from harness import FakeHass
from heatpump_optimizer import assistant as A, config_flow as cf, debugger, snapshots, store_schema, manual_plan
if "--no-guard" in sys.argv: A._reject_constant=lambda t: float(t.replace("Infinity","inf"))
esc=[]; n=0; bad=0; const_ok=0
def t(name,f,*a,ok=()):
    global n; n+=1
    try: return f(*a)
    except ok: return None
    except Exception as e: esc.append((name,type(e).__name__,str(e)[:80]))
def nf(x): return isinstance(x,float) and not math.isfinite(x) or isinstance(x,(list,tuple)) and any(map(nf,x)) or isinstance(x,dict) and any(map(nf,x.values()))
V=["null","true","-1","1e308","1"+"0"*400,"NaN","Infinity","-Infinity","1e999",'"x"','""','"\\ud800"',"[]","[[]]","{}",'{"a":1}','"'+"x"*10**5+'"',"["*3000+"]"*3000]
env=lambda items:'{"format":"hpo-suggest/1","items":['+items+']}'
for k in list(A._SETUP_CATALOG)+["zone_groups","nope",""]:
    for v in V:
        r=t(f"setup {k}={v[:12]}",A.parse_setup_answer,env('{"key":%s,"value":%s,"reason":"r"}'%(json.dumps(k),v)))
        if r is not None:
            bad+=sum(nf(x.value) for x in r.accepted)
            if v in ("NaN","Infinity","-Infinity") and getattr(r,"error",None) is None: const_ok+=1
for raw in ["","x","null","[]","1","{}",env("null"),env("5"),env('"x"'),env('{"key":5,"value":1,"reason":1}'),env(",".join(['{"key":"a","value":1,"reason":"r"}']*5000)),'{"format":"hpo-suggest/1","items":{}}','{"format":5,"items":[]}',"[" *10**5,"\ud800","```json\n{}\n```"]: t("envelope",A.parse_setup_answer,raw)
class R:
    def __init__(s,d,st): s.d,s.status=d,st
    async def __aenter__(s): return s
    async def __aexit__(s,*a): return False
    async def json(s,**k):
        if isinstance(s.d,Exception): raise s.d
        return s.d
out={}
for name,d,st in [("ok",{"data":{"viewer":{"name":"x"}}},200),("errors",{"errors":[1]},200),("none",None,200),("list",[],200),("empty",{},200),("int",5,200),("html",ValueError("x"),200),("401",{},401),("500",{},500)]:
    cf.async_get_clientsession=lambda h,d=d,st=st:type("S",(),{"post":lambda s,*a,**k:R(d,st)})()
    out[name]=t("token "+name,lambda:asyncio.run(cf.validate_tibber_token(FakeHass(),"t")))
with tempfile.TemporaryDirectory() as td:
    p=pathlib.Path(td); D={"a":b"","b":b"\xff\xfe","c":b"[]","d":b"{","e":b"["*200000,"f":b'{"version":NaN,"data":NaN}',"g":b'{"version":1,"data":{"x":1}}'}
    for k,b in D.items(): (p/k).write_bytes(b)
    found=t("read_stores",debugger._read_stores,p,list(D)+["missing"])
for s in ["","x","NaN",'{"a":NaN}',"["*200000,"1"*5000]: t("_parsed",debugger._parsed,s)
T=datetime(2026,1,15,tzinfo=timezone.utc); ring=snapshots.SnapshotRing(); t("take",ring.take,T,{"a":[1.0]},{"m":1.0},True)
for v in (None,5,"","2026-13-01T00:00:00","9999-99-99T99:99:99","2026-01-15T00:00:00"): t("_parses",store_schema._parses,v,datetime.fromisoformat,16)
for raw in (5,"x",[5],[{}],[{"start":5,"end":6}],[{"start":"x","end":"y"}],[{"start":"0001-01-01T00:00:00+14:00","end":"9999-12-31T23:59:59-14:00"}],[{"start":T.isoformat(),"end":(T-timedelta(hours=1)).isoformat()}]): t("channel",manual_plan.parse_channel,raw,T,ok=(manual_plan.ManualPlanError,))
print("token verdicts",out); print("stores read",sorted(found or {})); print("escapes",esc[:8])
print(f"RESULT calls={n}"); print(f"RESULT escapes={len(esc)}"); print(f"RESULT nonfinite_accepted={bad}"); print(f"RESULT constants_parsed={const_ok}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
import time as _t, resource as _r
print(f"RESULT thread_factor={_t.process_time()/max(_t.thread_time(),1e-9):.3f}"); print(f"RESULT swapins={_r.getrusage(_r.RUSAGE_SELF).ru_nswap}")
