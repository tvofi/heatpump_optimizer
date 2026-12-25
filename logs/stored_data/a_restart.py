import sys,json,asyncio,logging,inspect,textwrap,subprocess
sys.path.insert(0,'tests'); sys.path.insert(0,'<box>/w48')
logging.disable(logging.CRITICAL)
from a_cases import CASES
ARMS={ # name: (where, old, new)
 "in":None,
 "G1_type":("mp","if not isinstance(value, (datetime, str)):","if False:"),
 "G2_parsed_none":("mp","if parsed is None:","if False:"),
 "G3_list":("mp","if not isinstance(raw, (list, tuple)):","if False:"),
 "G4_shape":("mp",'if not isinstance(item, dict) or "start" not in item or "end" not in item:',"if False:"),
 "G5_end_after":("mp","if end <= start:","if False:"),
 "G6_overlap":("mp","if next_start < prev_end:","if False:"),
 "G7_expiry_str":("mp","if not isinstance(raw_expiry, str):","if False:"),
 "G8_expiry_none":("mp","if expires_at is None:\n            raise","if False:\n            raise"),
 "G9_created_str":("mp","if isinstance(raw_created, str) else None","if True else None"),
 "G10_coerce_off":("mp","    res = comparable_ts(value, reference, local_fn=utc_instant, naive_zone=reference.tzinfo)\n","    return value\n"),
 "G11_parse_plain":("mp","    parsed = comparable_ts(value, reference, local_fn=utc_instant, naive_zone=reference.tzinfo)\n","    parsed = datetime.fromisoformat(value)\n"),
 "G12_loader_except":("co","except (ManualPlanError, AttributeError, TypeError) as err:","except ZeroDivisionError as err:"),
 "G13_expired_drop":("co","if override.is_expired(dt_util.now()):","if False:"),
}
def run(arm):
    import custom_components.heatpump_optimizer.manual_plan as mp
    import custom_components.heatpump_optimizer.coordinator as co
    from harness import FakeHass,FakeEntry
    from homeassistant.helpers import storage
    from homeassistant.util import dt as dt_util
    spec=ARMS[arm]
    if spec and spec[0]=="mp":
        src=inspect.getsource(mp); assert src.count(spec[1])==1,(arm,src.count(spec[1]))
        exec(compile(src.replace(spec[1],spec[2]),mp.__file__,"exec"),mp.__dict__)
        for n in ("ManualOverride","ManualPlanError"): setattr(co,n,getattr(mp,n))
    if spec and spec[0]=="co":
        src=textwrap.dedent(inspect.getsource(co.HeatPumpOptimizerCoordinator._async_load_manual_plan)); assert src.count(spec[1])==1
        ns={}; exec(src.replace(spec[1],spec[2]),co.__dict__,ns)
        co.HeatPumpOptimizerCoordinator._async_load_manual_plan=ns["_async_load_manual_plan"]
    async def one(name,payload):
        storage._reset_store_disk()
        c=co.HeatPumpOptimizerCoordinator(FakeHass(),FakeEntry(data={"tibber_token":"x","weather_entity":"weather.home"}))
        key=c._manual_plan_store._store_key
        storage._DISK[key]=payload if isinstance(payload,str) and payload.startswith("{") else json.dumps(payload)
        storage._VERSIONS[key]=c._manual_plan_store._major
        try: await c._async_load_manual_plan()
        except Exception as e: return f"LOAD RAISES {type(e).__name__}"
        o=c._manual_override
        if o is None:
            return "no plan; disk=" + ("{}" if storage._DISK.get(key)=="{}" else "absent" if key not in storage._DISK else "kept")
        try:
            from a_cases import NOW,timedelta
            t=NOW+timedelta(hours=1.75)
            sp,dh=c._manual_pins(t,6)
            c._manual_plan_state()
            o.to_dict()
        except Exception as e: return f"restored; FIRST USE RAISES {type(e).__name__}"
        f=lambda a:"auto" if a is None else "".join('-' if x!=x else str(int(x)) for x in a)
        return f"restored space={f(sp)} dhw={f(dh)}"
    async def main():
        print(json.dumps({n:await one(n,p) for n,p in CASES.items()}))
    asyncio.run(main())
if len(sys.argv)>1: run(sys.argv[1])
else:
    res={}
    for a in ARMS:
        p=subprocess.run([sys.executable,__file__,a],capture_output=True,text=True)
        if p.returncode: print(a,p.stderr[-2000:]); continue
        res[a]=json.loads(p.stdout.strip().splitlines()[-1])
    print("== item in"); [print(f"{n:24s}{v}") for n,v in res["in"].items()]
    for a,r in res.items():
        if a=="in": continue
        d={n:v for n,v in r.items() if v!=res["in"][n]}
        print(f"== {a}: {len(d)} rows differ; null_valid equal={r['null_valid']==res['in']['null_valid']}")
        for n,v in d.items(): print(f"   {n:22s}{v}")
