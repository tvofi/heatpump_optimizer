#!/usr/bin/env python3
"""V2 own measurements for D6-s5-01..04 (not derived from the finder's probes).
01 false_denials: HA flow units u for which a 3.0 u reading returns a value and the same call logs "no reader converts"
   (control: units outside the table, where the log line is true)
02 writes_made: writes production really sends in one day (service calls counted) before the refusal line prints N
03 capacity the default main fuse arms; radiation the coordinator adopts at each solar source setting
04 wrong answers of the CLI itself, as a subprocess, script name vs a file listing it
run: cd <tree>; PYTHONPATH=tests/hastub python3 v2_code.py
"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import ast,asyncio,inspect,logging,subprocess,sys,tempfile,traceback
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from types import SimpleNamespace as NS
sys.path[:0]=["tests","custom_components"]
from harness import FakeHass,FakeState,FakeEntry
from heatpump_optimizer import const as C,heat_curve as HC,inputs as I,entry_config as E
rows=[]
class Tap(logging.Handler):
    def emit(self,r): rows.append((r.levelname,r.getMessage()))
logging.getLogger("heatpump_optimizer").addHandler(Tap()); logging.getLogger("heatpump_optimizer").setLevel(10)
def one():
    now=datetime.now(timezone.utc); known=0; unk=0
    for u in ["L/min","L/s","L/h","m³/h","m³/s","kg/s","kg/min","kg/h","gal/min","ft³/min","gal/h","°C"]:
        rows.clear(); h=FakeHass({"sensor.f":FakeState("3.0",last_updated=now,unit=u)})
        r=I.InputReader(h,{C.CONF_FLOW_METER_ENTITY:"sensor.f"},now=lambda:now).read_flow_kg_s(C.CONF_FLOW_METER_ENTITY)
        said=[x for x in rows if "no reader converts" in x[1]]
        print("  ",u,"value",r.value,"logged",[x[0] for x in said]); known+=bool(said) and r.value is not None; unk+=bool(said) and r.value is None
    print("RESULT 01_false_denials=",known,"RESULT 01_control_true_denials=",unk)
def two():
    for n in (2,4,6,10):
        h=FakeHass({"number.c":FakeState("0",unit="°C")}); calls=[]; orig=h.services.async_call
        async def call(*a,**k): calls.append(a); return None
        h.services.async_call=call
        import dataclasses
        base=E.EntryConfig.from_mapping({}); 
        cfg=type("Cfg",(),{"__getattr__":lambda s,k:getattr(base,k)})()
        cfg.heat_curve_displace_entity="number.c";cfg.heat_curve_persistent_min_dwell_minutes=0;cfg.heat_curve_persistent_writes_per_day=n
        st={}; en=FakeEntry(data={}); rows.clear()
        for i in range(n+3):
            try: asyncio.run(HC._write_persistent_target(h,en,cfg,st,0.0,5.0+i%2,"ours"))
            except Exception: traceback.print_exc(limit=-3); break
            hit=[x for x in rows if "writes a day reached" in x[1]]
            if hit: print(f"RESULT 02 budget={n} writes_sent={len(calls)} recorded={HC.writes_today(st,HC.dt_util.utcnow())} log={hit[0]}"); break
        else: print("   no refusal",n,len(calls),st)
def three():
    for k,v in E._WIRING.items():
        if k in (C.CONF_MAIN_FUSE_A,C.CONF_SOLAR_FORECAST_SOURCE) or "radiation" in str(v): print("  ",k,"=>",v)
    print("RESULT 03_default_fuse_kw=",E.EntryConfig.from_mapping({}).fuse_kw(),"default A",C.DEFAULT_MAIN_FUSE_A)
    from heatpump_optimizer import coordinator as K
    t=ast.parse(inspect.getsource(K)); fn=None
    for c in ast.walk(t):
        if isinstance(c,(ast.FunctionDef,ast.AsyncFunctionDef)) and "reader.read(CONF_SOLAR_RADIATION_ENTITY)" in (ast.unparse(c)): fn=c
    print("   enclosing",fn.name,ast.unparse(fn.args))
    for src in (None,"weather","open_meteo"):
        cfg={C.CONF_SOLAR_RADIATION_ENTITY:"sensor.r"}
        if src: cfg[C.CONF_SOLAR_FORECAST_SOURCE]=src
        co=K.HeatPumpOptimizerCoordinator(FakeHass({"sensor.r":FakeState("321",last_updated=datetime.now(timezone.utc),unit="W/m²")}),FakeEntry(data=cfg))
        f=getattr(co,fn.name); r=None
        try:
            r=f(); r=asyncio.run(r) if inspect.isawaitable(r) else r
        except TypeError as e: print("   signature:",e)
        print("RESULT 03_radiation_adopted source=",src,co._solar_radiation)
def four():
    import closure; S=closure.test_scripts(); d=tempfile.mkdtemp()
    def q(a): return subprocess.run([sys.executable,"tests/gate_lock.py","needs-lease",a],capture_output=True,text=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE="1")).stdout.strip()
    def p(iv):
        i,s=iv; f=f"{d}/{i}"; open(f,"w").write(s+"\n"); return s,q(s),q(f)
    with ThreadPoolExecutor(3) as ex: R=list(ex.map(p,enumerate(S)))
    print("RESULT 04_wrong=",sum(a!=b for _,a,b in R),"of",len(R),"| understated (name says less than the gate):",[x for x in R if ["none","slot","lease"].index(x[1])<["none","slot","lease"].index(x[2])])
for f in ([globals()[sys.argv[1]]] if sys.argv[1:] else (one,two,three,four)):
    try: f()
    except Exception: traceback.print_exc()
print("RESULT load1=",os.getloadavg()[0],"thread_factor n/a: counts")
