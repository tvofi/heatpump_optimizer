#!/usr/bin/env python3
"""D6-s2-01, -04, -05, -06, -07, -08, -09, -10: my own drives.
Metric: named per RESULT. Templates are rendered by jinja2 from the blueprint files; state sequences follow Home Assistant's `attribute:` state trigger (fires when the attribute differs).
Run from the tree root: PYTHONPATH=tests/hastub:tools/audit:<dir with jinja2+pyyaml> python3 $HOME/verify-D6-1/v_s2.py"""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'): os.environ.setdefault(v,'1')
import datetime as dt, itertools, json, re, sys, time, traceback
sys.path[:0]=['tests','custom_components','dev/audit/rounds/round13/D6/s2']
from types import SimpleNamespace as NS
import numpy as np, jinja2, yaml
def out(n,v,u=''): print(f'RESULT {n}={v} {u}',flush=True)
class L(yaml.SafeLoader): pass
L.add_constructor('!input',lambda l,n:'INPUT:'+n.value)
bp=lambda n: yaml.load(open(f'blueprints/automation/{n}.yaml'),L)
from harness import FakeEntry, FakeHass
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
def coord(**k): return C(FakeHass(),FakeEntry(data={'tibber_token':'x','weather_entity':'weather.home',**k}))
def headroom():
    for amps in (16,20,25):
        c=coord(main_fuse_amperes=amps); over=[]
        for house in np.arange(2.,13.,1.):
            c._measured_power=2.; c._measured_house_power=None; a=c._power_headroom(); c._measured_house_power=float(house); b=c._power_headroom()
            over.append((house,round(a['headroom_kw']-b['headroom_kw'],1),a['headroom_kw']>=5 and b['headroom_kw']<2))
        out(f'{amps}A_start_offered_though_under_stop_line', f"{sum(o[2] for o in over)} of {len(over)}", f"limit {b['limit_kw']} kW; max overstatement {max(o[1] for o in over)} kW; source text {a['baseline_source']!r}")
    out('blueprint_mentions_house_meter', len(re.findall(r'(?i)house(?: power)? meter|whole-house|baseline_source',open('blueprints/automation/charge_ev_from_grid_headroom.yaml').read())))
def receipt():
    from heatpump_optimizer import notifier as N
    env=jinja2.Environment(); d=bp('notifications'); tpl=next(c['sequence'][0]['data']['message'] for a in d['action'] for c in a.get('choose',[]) if c['alias']=='Monthly receipt')
    rows=[]
    for wood,save,cost,floor in itertools.product((False,True),(None,120.),(None,'estimated','not_counted'),(False,True)):
        if (cost is None)==wood or (save is not None and (cost=='not_counted' or floor)): continue   # ledger.py: unpriced or below floor states no saving; cost label only with wood
        row={'month':'2026-12','savings_sek':save,'savings_pct':None if save is None else 12.,'below_meter_floor':floor}
        if cost: row['saving_wood_cost']=cost
        occ=N._monthly_receipt({'currency':'SEK','wood_fuel':{'show_whatif':wood},'insight':{'monthly_report':{'month':'2026-12','total_sek':900.}},'savings_months':[row]})['receipt']
        t=' '.join(env.from_string(tpl).render(data=occ.data).split()); rows.append((wood,save,cost,floor,'The saving' in t and 'less than' not in t))
    out('producible_receipts_naming_an_unstated_saving', f'{sum(r[-1] for r in rows)} of {len(rows)}', str([r for r in rows if r[-1]]))
def replay():
    now=[dt.datetime(2027,1,12,8)]; env=jinja2.Environment(); ts=lambda s:(dt.datetime.fromisoformat(s) if isinstance(s,str) else s).timestamp()
    env.globals.update(as_timestamp=ts,now=lambda:now[0],today_at=lambda t:dt.datetime.combine(now[0].date(),dt.time.fromisoformat(t)))
    def holds(c,x):
        if isinstance(c,str): return env.from_string(c).render(x).strip()=='True'
        r=[holds(k,x) for k in c['conditions']]; return any(r) if c['condition']=='or' else all(r)
    def run(doc,attr,seq):
        inp={k:v.get('default') for k,v in doc['blueprint']['input'].items()}; sent=[]
        for i,(a,b) in enumerate(zip(seq,seq[1:])):
            if a.attributes.get(attr)==b.attributes.get(attr): continue
            x={**inp,'state_attr':lambda e,k,b=b:b.attributes.get(k),'windows':b.attributes.get('cheaper_windows') or [],'trigger':NS(id='replan',from_state=a,to_state=b)}
            if all(holds(c,x) for c in doc['condition']): sent.append(i)
        return len(sent)
    m,w=bp('notify_on_manual_plan'),bp('notify_wood_cheaper_window'); st=lambda s,**a:NS(state=s,attributes=a); E='2027-01-13T03:00:00+00:00'; on=lambda **k:st('1',manual_override={'expires_at':E,**k}); off=st('1',manual_override=None)
    for n in (0,1,2,3): out(f'manual_notices_one_override_{n}_reloads', run(m,'manual_override',[off,on()]+[st('unavailable'),on()]*n))
    out('manual_notices_replacement_same_expiry', run(m,'manual_override',[off,on(space=[1,2]),on(space=[5,6])])-1)
    out('manual_notices_restart_blank_payload_first', run(m,'manual_override',[on(),st('unavailable'),off,on()]))
    W=lambda *h:st('on',lighting_start='x',cheaper_windows=[{'start':f'2027-01-12T{a:02d}:00:00','end':f'2027-01-12T{b:02d}:00:00'} for a,b in h])
    rng=np.random.default_rng(13); hist={}
    for _ in range(2000):   # a day of 24 half-hour replans from 08:00; the cheapest window start drifts by a random step
        h=12; seq=[W((h,h+2))]
        for _k in range(24):
            if rng.random()<.25: h=int(np.clip(h+rng.integers(-2,3),9,21))
            seq.append(W((h,h+2)))
        n=run(w,'cheaper_windows',seq); hist[n]=hist.get(n,0)+1
    out('wood_followups_per_day_drifting_window', dict(sorted(hist.items())))
    out('wood_followup_for_window_seen_gone_and_back', run(w,'cheaper_windows',[W((12,14)),W(),W((12,14))]))
def price():
    from heatpump_optimizer import currency, services
    top={c:10000*float(currency.money_scale(c)) for c in currency._UNITS_PER_SEK}
    out('currencies_whose_options_page_allows_more_than_the_form', {c:v for c,v in top.items() if v>10000}); out('sek_eur_allowed', [10000*float(currency.money_scale(c)) for c in ('SEK','EUR')])
    services.SERVICE_SCHEMA_SIMULATE_PLAN({'wood_price_sek_m3':30000}); out('huf_30000_per_m3_accepted_by_action', 1)
def floors():
    import probes_b as B
    from heatpump_optimizer.coordinator import ForecastArrays
    def run(pmax,spike):
        c=B._coord(heat_pump_max_power=pmax,heat_pump_min_power=.5,dhw_enabled=True,dhw_tank_volume=300.,house_heat_loss_coefficient=.15); z=np.zeros(96); c._ctx._current_state.dhw_temperature=46.
        h=(12+np.arange(96)*.25)%24; pr=np.where((h>=15)&(h<22),spike,1.)
        r=B._opt(c).optimize(inputs=c._solve_record(B.NOW,ForecastArrays(pr,np.full(96,-5.),z,z,z,np.ones(96,dtype=bool),z)).inputs)
        k=next(k for k in vars(r) if 'dhw' in k and 'temp' in k and getattr(r,k) is not None and len(np.atleast_1d(getattr(r,k)))>50); d=np.array(getattr(r,k)); hh=(12+np.arange(len(d))*.25)%24
        return round(float(d[(hh>=17)&(hh<22)].min()),2)
    out('min_in_frame_C_sized_pump_by_price_spike', {s:run(8.,s) for s in (1.,5.,50.)}); out('min_in_frame_C_by_pump_kW', {p:run(p,1.) for p in (1.,2.,3.,5.)})
def band():
    from heatpump_optimizer import accuracy as A; from heatpump_optimizer.const import LEAD_BUCKETS; from heatpump_optimizer.published_plan import dhw_confidence_band
    T=dt.datetime(2026,1,20,6,tzinfo=dt.timezone.utc); rng=np.random.default_rng(13)
    def narrow(err):
        t=A.AccuracyTracker()
        for d in range(40):
            for k in LEAD_BUCKETS: t.note_lead_prediction(T+dt.timedelta(days=d,hours=k),k,50.+rng.normal(0,err(k)))
            for k in LEAD_BUCKETS: t.score_lead_predictions(T+dt.timedelta(days=d,hours=k),50.)
        b=dhw_confidence_band(t,[50.]*48,.5)
        if not b: return None
        w=[x-y for y,x in zip(*b)]; return any(q<p-1e-9 for p,q in zip(w,w[1:]))
    for n,f in (('growing_error',lambda k:.5+.08*k),('equal_error_every_lead',lambda k:1.)):
        r=[narrow(f) for _ in range(50)]; out(f'bands_that_narrow_somewhere_{n}', f'{sum(bool(x) for x in r)} of 50', f'none published: {r.count(None)}')
def texts():
    s=json.load(open('custom_components/heatpump_optimizer/strings.json')); leaves=[]
    def walk(o,p=()):
        if isinstance(o,dict): [walk(v,p+(k,)) for k,v in o.items()]
        else: leaves.append((p,o))
    walk(s); out('short_labels_reading_house_and_heating_system', sum(len(v)<60 and 'house and heating system' in v.lower() for _,v in leaves)); out('short_labels_reading_control_Savings', sum(len(v)<60 and 'saving' in v.lower() for _,v in leaves))
    import glob
    src=''.join(open(f).read() for f in glob.glob('custom_components/heatpump_optimizer/*.py')); out('config_keys_named_internal_gains_value', re.findall(r'CONF_\w*INTERNAL_GAINS?\w*\s*(?::[^=]+)?=\s*"[^"]+"',src))
for f in ([globals()[a] for a in sys.argv[1:]] or (headroom,receipt,replay,price,floors,band,texts)):
    try: f()
    except Exception as e: traceback.print_exc(); print('FAILED',f.__name__,repr(e)[:300])
out('thread_factor',round(time.process_time()/max(time.thread_time(),1e-9),2)); out('load1',os.getloadavg()[0])
