"""Judge pass 1, own probes: can production reach the state a refuted finding claims?
metric: one RESULT line per finding id, named in the line. run (repository root): PYTHONPATH=tests/hastub python3 probes.py [name...]
expected: exact counts; no timing is claimed. baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; linux x86_64
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ.setdefault(k,"1")
import sys,ast,json,re,time,math,pathlib,traceback
sys.path[:0]=['tests','tests/hastub','custom_components']
from unittest import mock
from datetime import datetime,timedelta,UTC
import numpy as np
P=pathlib.Path('custom_components/heatpump_optimizer')
def R(n,v,u): print(f"RESULT {n}={v} {u}",flush=True)
src={p.name:p.read_text() for p in P.glob('*.py')}

def clock():  # D1-s2-75
    from heatpump_optimizer import inputs
    import homeassistant.util.dt as dt
    a=dt.utcnow() if hasattr(dt,'utcnow') else dt.now(); b=datetime.now(UTC)
    R('D1-s2-75_clock_difference_s',round(abs((a-b).total_seconds()),3),'s (dt_util against the reader default)')
def horizon():  # D1-s3-84
    hits=[]
    for f,t in src.items():
        for n in ast.walk(ast.parse(t)):
            if isinstance(n,ast.keyword) and n.arg=='horizon_hours' and not(isinstance(n.value,ast.Constant) and n.value.value==24): hits.append((f,n.value.lineno,ast.unparse(n.value)[:60]))
    R('D1-s3-84_sites_setting_another_horizon',len(hits),f'count {hits}')
    R('D1-s3-84_horizon_in_strings',(P/'strings.json').read_text().count('"horizon_hours"'),'option fields')
def latch():  # D1-s3-81: an option change reloads the entry, so a second bad location meets a new coordinator and a new latch
    t=src['coordinator.py'];u=src['__init__.py']
    R('D1-s3-81_reload_on_options_change',len(re.findall(r'async_reload|add_update_listener',u)),'sites in __init__.py')
def nanjson():  # D4-s2-77
    try:
        import orjson
        try: orjson.loads(b'{"a": NaN}'); v=1
        except Exception: v=0
        R('D4-s2-77_orjson_accepts_nan',v,'flag')
    except ImportError: R('D4-s2-77_orjson','absent','')
    import subprocess
    R('D4-s2-77_browser_sends',subprocess.check_output(['node','-e','process.stdout.write(JSON.stringify({a:NaN,b:Infinity}))'],text=True),'text')
def sort():  # D8-s2-71
    bad=0
    for f in (P/'translations').glob('*.json'):
        e=json.loads(f.read_text())['entity'];dev='Heat Pump Optimizer'
        names=[dev]+[f"{dev} {x['name']}" for d in e.values() for x in d.values() if 'name' in x]
        bad+=sorted(names,key=str.casefold).index(dev)!=0
    R('D8-s2-71_languages_where_climate_is_not_first',bad,f"of {len(list((P/'translations').glob('*.json')))}")
def reader():  # D8-s3-74
    from heatpump_optimizer import inputs,const
    from harness import FakeHass
    class S:
        def __init__(s,v): s.state=v;s.attributes={'unit_of_measurement':'°C'};s.last_updated=s.last_changed=s.last_reported=datetime.now(UTC);s.entity_id='sensor.x';s.domain='sensor'
    n=0;seen={}
    for v in (True,False,'True','nan','inf','-inf','abc','','unknown','unavailable',None,'1e999'):
        h=mock.MagicMock();h.states.get=lambda e,v=v:S(v)
        r=inputs.InputReader(h,{const.CONF_INDOOR_TEMP_ENTITY:'sensor.x'}).read(const.CONF_INDOOR_TEMP_ENTITY)
        seen[str(v)]=(r.ok,r.value);n+=bool(r.ok and (isinstance(r.value,bool) or not isinstance(r.value,(int,float)) or not math.isfinite(r.value)))
    h=mock.MagicMock();h.states.get=lambda e:S('21.5');r=inputs.InputReader(h,{const.CONF_INDOOR_TEMP_ENTITY:'sensor.x'}).read(const.CONF_INDOOR_TEMP_ENTITY)
    R('D8-s3-74_bad_states_passed',n,f'of {len(seen)} (control 21.5 reads {r.ok},{r.value})')
def onoff():  # D8-s3-75, D8-s3-77: what the tree documents
    d=''.join(p.read_text() for p in [pathlib.Path('README.md'),*pathlib.Path('docs').glob('*.md')])
    R('D8-s3-77_docs_disabled_by_default',len(re.findall(r'disabled by default|off by default',d)),'sentences')
    t=src['coordinator.py'];i=t.index('def _dhw_view');R('D8-s3-75_view_gated_on_dhw_enabled',int('dhw_enabled' in t[i:i+1500]),'flag')
def shortfall():  # D2-s3-75: does the +1.0 change a hot-water step?
    import golden
    from heatpump_optimizer import dhw_planner as dp
    worst=0.;cells=0;orig=dp.shortfall_price
    def plan(name,spec):
        c=golden.capture(name,spec);return [np.asarray(v,float) for k,v in sorted(c.items()) if 'dhw' in k and isinstance(v,list) and v and all(isinstance(x,(int,float)) for x in v)]
    for n in ('winter_single_dhw','summer_dhw_only','negative_prices','flat_prices','dhw_cold_tank','legionella_due'):
        a=plan(n,golden.SCENARIOS[n])
        with mock.patch.object(dp,'shortfall_price',lambda p:1000.*(float(np.max(np.abs(p))) or 1.)): b=plan(n,golden.SCENARIOS[n])
        d=max((float(np.max(np.abs(x-y))) for x,y in zip(a,b) if x.shape==y.shape),default=0.);worst=max(worst,d);cells+=1;print('  ',n,len(a),round(d,6),flush=True)
    R('D2-s3-75_largest_change_of_a_dhw_series',round(worst,6),f'over {cells} golden scenarios (kW or C)')
def dwell():  # D2-s1-74: every live transition is dated
    t=src['pump_signals.py'];m=re.search(r'mode_changed_at=.*',t)
    R('D2-s1-74_date_source',repr(m[0][:140]),'text')
    import homeassistant.core as hc
    R('D2-s1-74_ha_state_always_dates','last_changed is set by State.__init__ in Home Assistant; the None arm needs source != live','note')
def faultlog():  # D1-s1-77
    import asyncio
    async def go():
        loop=asyncio.get_running_loop();n=0
        for _ in range(400):
            h=loop.call_later(0,lambda:hit.append(1));await asyncio.sleep(0) if _%2 else None;h.cancel()
        await asyncio.sleep(.01)
    hit=[]
    async def due():
        loop=asyncio.get_running_loop()
        for _ in range(400):
            fired=[];h=loop.call_soon(lambda:fired.append(1));h.cancel();await asyncio.sleep(0);hit.extend(fired)
    asyncio.run(due());R('D1-s1-77_cancelled_ready_handles_that_ran',len(hit),'of 400')
def teardown():  # D1-s1-71/76: the production callers, and who cancels the cycle
    for name,f in(('arm','early_cutoff'),('_sysid_step_off_loop',None)):
        h=[(k,i+1) for k,t in src.items() for i,l in enumerate(t.splitlines()) if re.search((r'early_cutoff\.arm\(' if f else r'(?<!def )_sysid_step_off_loop\('),l)]
        R(f'callers_{name}',len(h),f'count {h}')
ALL=dict(clock=clock,horizon=horizon,latch=latch,nanjson=nanjson,sort=sort,reader=reader,onoff=onoff,shortfall=shortfall,dwell=dwell,faultlog=faultlog,teardown=teardown)
for n in sys.argv[1:] or ALL:
    try: ALL[n]()
    except Exception as e: print('PROBE-FAIL',n,repr(e)[:200]);traceback.print_exc(limit=2)
print(f"RESULT load1={os.getloadavg()[0]:.2f} load");print(f"RESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f} ratio")
