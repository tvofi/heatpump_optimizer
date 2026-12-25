import sys,json,asyncio,logging,inspect,subprocess
sys.path.insert(0,'tests')
def seed(hass):
    from datetime import timedelta
    from harness import FakeState
    from homeassistant.util import dt as dt_util
    now=dt_util.now().replace(minute=0,second=0,microsecond=0)
    hass.states.set("sensor.prices",FakeState("0.5",attributes={"raw_today":[{"start":(now+timedelta(hours=h)).isoformat(),"value":round(0.5+0.1*(h%4),3)} for h in range(48)]}))
def run(arm):
    logging.basicConfig(level=logging.CRITICAL)
    import custom_components.heatpump_optimizer as integ
    import custom_components.heatpump_optimizer.coordinator as co
    import custom_components.heatpump_optimizer.store as st
    import custom_components.heatpump_optimizer.ledger as lg
    import custom_components.heatpump_optimizer.price_tiles as pt
    from harness import FakeHass,FakeEntry,ha_setup_entry
    from homeassistant.helpers import storage
    from homeassistant.util import dt as dt_util
    if arm!="in": st._incomplete=lambda node,value:False
    if arm=="out+skip":
        for mod,fn,old,new in ((lg,"billed_total","if name in lines]",'if "sek" in lines.get(name, ())]'),
            (pt,"restore","if isinstance(d, dict) and admit",'if isinstance(d, dict) and d.keys() >= {"day", "sum", "count"} and admit')):
            src=inspect.getsource(getattr(mod,fn)); assert src.count(old)==1; exec(src.replace(old,new),mod.__dict__)
    spawned=[]
    def create(self,coro,name=None,eager_start=True):
        t=asyncio.get_running_loop().create_task(coro); spawned.append(t); return t
    FakeHass.async_create_task=create
    today=dt_util.now().date().isoformat()
    spec=pt.TILE_NAMES[0]; assert "spot" in lg.BILLED_LINES
    def doc(line={"kwh":5.0,"sek":6.0},day={"day":today,"sum":10.0,"count":1}):
        return {"ledger":{"months":{}},"operation_score":77.0,
          "month_reports":{"2026-11":{"month":"2026-11","lines":{"spot":line},"reasons":{},"total_kwh":5.0,"compressor_starts":3}},
          "price_tiles":{spec:{"overrides":{},"days":[day],"computed_at":dt_util.now().isoformat()}}}
    cases={"NULL valid":doc(),"line without sek":doc(line={"kwh":5.0}),"line {}":doc(line={}),"line is 5":doc(line=5),
      "day without sum":doc(day={"day":today,"count":1}),"day without count":doc(day={"day":today,"sum":1.0}),"day without day":doc(day={"sum":1.0,"count":1})}
    async def one(payload):
        storage._reset_store_disk()
        entry=FakeEntry(data={"price_tiles_enabled":True,"price_source":"entity","price_entity":"sensor.prices","weather_entity":"weather.home"}); hass=FakeHass(); seed(hass)
        key=f"heatpump_optimizer_{entry.entry_id}_ledger"
        storage._DISK[key]=json.dumps(payload); 
        spawned.clear()
        try: ok=await ha_setup_entry(integ,hass,entry); setup=f"setup={ok}"
        except Exception as e: return f"SETUP RAISES {type(e).__name__} cause={e.__cause__!r}"
        c=entry.runtime_data
        for _ in range(200): await asyncio.sleep(0)
        errs=sorted({repr(t.exception()) for t in spawned if t.done() and not t.cancelled() and t.exception()})
        try: c._build_data_dict(); build="ok"
        except Exception as e: build=f"{type(e).__name__} {e}"
        await c.async_refresh(); cyc=f"{c.last_update_success}"+("" if c.last_update_success else f"({type(c.last_exception).__name__}: {str(c.last_exception)[:60]})")
        r=c._month_reports
        loaded=f"receipts={len(r)} total_sek={[v.get('total_sek') for v in r.values()]} score={c._operation_score} tiles={ {k:len(v['days']) for k,v in pt.book(c).items()} }"
        try: pt.record(pt.book(c),spec,{},{"monthly_cost_delta":1.0},dt_util.now()); rec="ok"
        except Exception as e: rec=f"{type(e).__name__} {e}"
        await c._async_save_ledger()
        saved=json.loads(storage._DISK.get(key,"{}"))
        return f"{setup}; build={build}; cycle_ok={cyc}; {loaded}; load_task_errors={errs}; record={rec}; next save: receipts={len(saved.get('month_reports') or {})} score={saved.get('operation_score')}"
    async def main():
        out={}
        for n,p in cases.items(): out[n]=await one(p)
        print("RESULT "+json.dumps(out))
    asyncio.run(main())
if len(sys.argv)>1: run(sys.argv[1])
else:
    for a in ("in","out","out+skip"):
        p=subprocess.run([sys.executable,__file__,a],capture_output=True,text=True)
        lines=[l for l in p.stdout.splitlines() if l.startswith("RESULT ")]
        if not lines: print(a,"FAILED",p.stdout[-1000:],p.stderr[-3000:]); continue
        print("== arm",a); [print(f"  {n:20s}{v}") for n,v in json.loads(lines[0][7:]).items()]
