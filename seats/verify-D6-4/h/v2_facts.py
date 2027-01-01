"""V2 for D6-s8-01, s8-02, s9-01, s9-02, s9-03, s9-04, s10-01, s10-02, s10-06: my own check per stated fact, written from the sentence and
the production code. Metric: facts of my subset for which production, run or read as text, does not do what the sentence says (FALSE), of those
tried; a fact the code bears out prints HOLDS and counts against the finding.
Run from the tree: PYTHONPATH=tests/hastub:tests:custom_components python3 <this>     Expected: exact."""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
import sys,json,re,asyncio,itertools,dataclasses,subprocess,time,ast
from datetime import datetime,timedelta,timezone
from pathlib import Path
from types import SimpleNamespace as NS
from harness import FakeHass,FakeEntry,FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import (const,coordinator as cm,thermal_model as tm,entry_config as ec,curve_learning as cl,inputs,notifier,presets,
    accuracy,fault_log,price_model,boost,setup_check,off_restore,legionella as lg,price_tiles)
PK=Path("custom_components/heatpump_optimizer"); CARD=(PK/"www/heatpump-optimizer-card.js").read_text()
L={k:json.loads((PK/f"translations/{k}.json").read_text()) for k in ("sv","da","fi","en")}
ALL=[]
def fact(finding,name):
    return lambda f: ALL.append((finding,name,f)) or f
def strings(o): 
    return [o] if isinstance(o,str) else [s for v in o.values() for s in strings(v)] if isinstance(o,dict) else []
def labels(lang):
    out=set()
    def w(o):
        if isinstance(o,dict):
            for k,v in o.items():
                if k in("name","title") and isinstance(v,str): out.add(v)
                elif k=="data" and isinstance(v,dict): out.update(x for x in v.values() if isinstance(x,str))
                else: w(v)
    w(L[lang]); return out
T=datetime(2026,7,15,12,tzinfo=timezone.utc)
# ---- shared translation facts
def onoff_sweep():
    """combos of {switch,set-point,frequency} where 'switch AND set-point AND no frequency = on/off, else modulating' mispredicts"""
    bad=[]
    for s,p,f in itertools.product((0,1),repeat=3):
        c={}
        if s: c[const.CONF_HEAT_PUMP_SWITCH_ENTITY]="switch.p"
        if p: c[const.CONF_SPACE_SETPOINT_ENTITY]="number.p"
        if f: c["compressor_freq_sensor"]="sensor.f"
        if (not tm.probe_install(c).can_duty_cycle())!=bool(s and p and not f): bad.append((s,p,f))
    return bad
for fd in ("D6-s8-01","D6-s9-01","D6-s10-01"):
    fact(fd,"automatic modulation needs a set-point to read on/off")(lambda: bool(onoff_sweep()))
def combi_plan(kind):
    return tm.ThermalParameters.from_config({"dhw_enabled":True,"combi_store":kind,"dhw_combi_tank_enabled":True,"mixing_valve_mode":"manual","buffer_tank_volume":500.0})
def combi_fire():
    from heatpump_optimizer.tank_memory import tank_levels
    out=[]
    for kind in ("layered","uniform","tank_in_tank"):
        p=combi_plan(kind); assert p.one_store
        r=tank_levels(True,inputs.InputReading("d","sensor.d",50.0),inputs.InputReading("b",None),None,T,read_lower=p.combi_read_lower_probe)
        out.append(r[1])
    return all(x is None for x in out)
for fd in ("D6-s8-01","D6-s9-01","D6-s10-01"): fact(fd,"a combi hot-water probe alone gives the fire its credit")(combi_fire)
def absent(lang,said):
    """the sentence's name for a control, in no name/title/field caption of its own language"""
    return any(said.lower() in s.lower() for s in strings(L[lang])) and not any(said.lower() in x.lower() for x in labels(lang))
fact("D6-s8-01","switch called 'Optimerare aktiv'")(lambda: absent("sv","Optimerare aktiv"))
fact("D6-s8-01","sensor called 'Avtalsjämförelse' (case kept)")(lambda: not any("Avtalsjämförelse"==x for x in labels("sv")))
@fact("D6-s8-01","only the top wood probe turns the two-tank model on")
def _():
    b={"wood_furnace_enabled":True,"mixing_valve_mode":"manual","two_zone_enabled":True,"upper_floor_thermal_mass":3.0,"lower_floor_thermal_mass":8.0,"buffer_tank_volume":500.0,"wood_tank_volume":500.0}
    g=lambda **k: tm.ThermalParameters.from_config({**b,**k}).two_tank_modelled
    assert not g() and g(wood_tank_top_entity="sensor.t")
    return g(wood_tank_bottom_entity="sensor.b")
@fact("D6-s8-01","every text but OK, normal, idle is stored as a fault code")
def _(): return {"none","no fault","heating","running"} <= set(fault_log.NO_FAULT if hasattr(fault_log,"NO_FAULT") else next(v for v in vars(fault_log).values() if isinstance(v,frozenset) and "no fault" in v))
def manual_run_resets(peak):
    dt_util.freeze(T)
    try:
        c=cm.HeatPumpOptimizerCoordinator(FakeHass(),FakeEntry(data={"tibber_token":"x","weather_entity":"weather.h","dhw_enabled":True,"dhw_legionella_enabled":True}))
        g=c._legionella; asyncio.run(g.async_track(peak)); return g.last_cycle is not None
    finally: dt_util.freeze(None)
fact("D6-s8-01","any manual hot-water run resets the legionella timer")(lambda: not manual_run_resets(float(const.DEFAULT_DHW_SETPOINT)) and manual_run_resets(60.0))
@fact("D6-s8-01","'no mapping or no value' is the only cause of the pre-fill message")
def _(): raise NotImplementedError("finder's run taken over, not repeated")
# ---- danish
fact("D6-s9-01","sensor called 'frihøjde-sensoren'")(lambda: absent("da","frihøjde"))
fact("D6-s9-01","field called 'effekten i stille tilstand'")(lambda: absent("da","effekten i stille tilstand"))
fact("D6-s9-01","field called 'sensoren for den igangværende opgave'")(lambda: absent("da","igangværende opgave"))
fact("D6-s9-01","field called 'tilbagemelding fra elpatronen'")(lambda: absent("da","tilbagemelding fra elpatronen"))
fact("D6-s9-01","'fjerne posten' where HA refuses an unload (en: unload)")(lambda: [k for k in strings(L["da"]) if "afviste at fjerne posten" in k]!=[] and any("refused to unload" in s.lower() or "unload" in s.lower() for s in strings(L["en"]) if "{entry_id}" in s))
@fact("D6-s9-01","the disinfection write is retried at every update")
def _():
    from heatpump_optimizer import disinfection as d
    n=[0]
    async def svc(*a,**k): n[0]+=1; raise RuntimeError("no")
    s=d.DisinfectionSwitch({"dhw_disinfection_switch_entity":"switch.d","dhw_disinfection_mode":"control"},svc,{"switch.d":"off"}.get)
    async def go():
        for _ in range(10): await s.turn_on(dhw_blocked=False)
    asyncio.run(go()); print("   calls in 10 updates:",n[0]); return n[0]<10
@fact("D6-s9-01","floor rises by exactly the expected error")
def _():
    f=cm.HeatPumpOptimizerCoordinator._confidence_margins
    me=lambda t: NS(_config=NS(confidence_margins_enabled=True),_opt_config=NS(time_step_minutes=60),_accuracy=NS(trust=lambda:t,sigma=lambda h:0.4))
    v=[float(f(me(t),1)[0]) for t in (0.0,0.25,0.5)]; print("   margin at trust 0,.25,.5 for sigma .4:",v); return v[2]<0.4
@fact("D6-s9-01","0.6 typical of modern triple glazing, against 0.3 in the same file")
def _():
    s=strings(L["da"]); return any("0,6 er typisk" in x for x in s) and any(re.search(r"0,3\b.*(trelags|energi)|(trelags|energi).*0,3\b",x) for x in s)
@fact("D6-s9-01","the defaults fit a typical well-insulated house")
def _():
    d=const.DEFAULT_HOUSE_HEAT_LOSS_COEFFICIENT; r={}
    for era in ('pre_1960','1960_1980','1980_2005','post_2005','low_energy'): r[era]=presets.derive(presets.BuildingPreset(era=era))[const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT]
    print("   default",d,"by era",r); return d>1.3*r['post_2005']
# ---- curve
@fact("D6-s9-02","bias is clamped well inside the configured range")
def _():
    l=cl.CurveLearner()
    for k in range(600): l.record_day(T+timedelta(days=k),3.0)
    print("   bias",l.bias); return l.bias<=-3.9     # the range may be configured to -1
@fact("D6-s9-02","the peak guard can override off")
def _():
    def sent(mode):
        out=[]
        async def pub(**k): out.append(k)
        c=cm.HeatPumpOptimizerCoordinator(FakeHass(),FakeEntry(data={"tibber_token":"x","weather_entity":"weather.h"}))
        c._pipeline.hub.run_action({"displace_value":1.0}); c._mode=mode; c._peak_guard.suppressing=True; c.async_publish_ecl110_command=pub
        asyncio.run(c.async_publish_current_action()); return out
    a=sent(const.MODE_OFF); b=[s["displace_value"] for s in sent("comfort")]; print("   off:",a,"comfort:",b); return a==[] and b==[-1.0]
@fact("D6-s9-02","every write waits the dwell")
def _():
    src=(PK/"heat_curve.py").read_text(); t=ast.parse(src)
    users={n.name for n in ast.walk(t) if isinstance(n,(ast.AsyncFunctionDef,ast.FunctionDef)) and "heat_curve_persistent_min_dwell_minutes" in ast.get_source_segment(src,n)}
    other={p.name for p in PK.glob("[a-z]*.py") if p.name not in("heat_curve.py","entry_config.py","const.py","config_flow.py") and "persistent_min_dwell" in p.read_text()}
    print("   dwell read in",users,other); return "off_restore.py" not in other and users=={"_write_persistent_target"}
@fact("D6-s9-02","removing the integration writes nothing")
def _():
    src=(PK/"__init__.py").read_text(); f=next(n for n in ast.parse(src).body if getattr(n,"name","")=="async_remove_entry")
    s=ast.get_source_segment(src,f); u=next(n for n in ast.parse(src).body if getattr(n,"name","")=="async_unload_entry")
    return "async_let_go" in s and "async_expire" in s and "off_restore" in ast.get_source_segment(src,u)
# ---- automations
def headroom(month,hour=12):
    now=datetime(2026,month,15,hour,tzinfo=timezone.utc); dt_util.freeze(now)
    try:
        ks={k:v for k,v in vars(const).items() if k.startswith("CONF_") and "TARIFF" in k}
        e=ec.EntryConfig.from_mapping({}); names=[f for f in ks.values()]
        cfg={"tibber_token":"x","weather_entity":"weather.h"}
        for k in names:
            if k.endswith("enabled"): cfg[k]=True
            elif "month" in k: cfg[k]=["12","1","2","3"] if False else "12,1,2,3"
            elif "price" in k: cfg[k]=50.0
        c=cm.HeatPumpOptimizerCoordinator(FakeHass(),FakeEntry(data=cfg)); t=c._capacity_tariff(); assert t.enabled,names
        if not t.months: 
            c._capacity_tariff=lambda: dataclasses.replace(t,months=(12,1,2,3))
        return c._power_headroom()
    finally: dt_util.freeze(None)
@fact("D6-s9-03","a tariff-only install is unavailable only while nothing bounds the house / reads 0.0 kW (3 sentences)")
def _():
    r={m:headroom(m) for m in range(1,13)}; un=[m for m,v in r.items() if v.get("available") is False]; print("   months unavailable:",un,"January:",r[1].get("headroom_kw")); return un==[4,5,6,7,8,9,10,11] and r[1].get("headroom_kw")==0.0
@fact("D6-s9-03","the price sensor is spot plus transfer fee")
def _():
    rows=[{"start":(T+timedelta(hours=h)).isoformat(),"end":(T+timedelta(hours=h+1)).isoformat(),"value":1.0} for h in range(24)]
    r=price_model.prices_from_entity_state(NS(state="1",attributes={"raw_today":rows,"unit_of_measurement":"SEK/kWh"}),1.25,0.1,"SEK")
    m=max(float(v) for x in r for v in x.values() if isinstance(v,(int,float))); print("   spot 1.0 VAT 1.25 surcharge .1 ->",m); return m>1.05
@fact("D6-s9-03","the headroom number can be written to a current entity")
def _():
    from heatpump_optimizer import sensor; u=str(getattr(sensor.PowerHeadroomSensor._attr_native_unit_of_measurement,"value",sensor.PowerHeadroomSensor._attr_native_unit_of_measurement)); print("   unit",u); return u!="A"
@fact("D6-s9-03","every tracked input past its limit fires")
def _():
    h=inputs.InputHealth(); h.readings={q:inputs.InputReading(q,"sensor."+q,None,age_minutes=900.0,max_age_minutes=60.0,problem="stale",quiet=q=="quiet") for q in("quiet","loud")}
    k=[d["input"] for d in h.details()]; return k==["loud"]
@fact("D6-s9-03","one event per channel for each release")
def _():
    f=lambda st: notifier._manual({"manual_plan":{"expires_at":"T","released_space":[{"step":s,"reason":"safety"} for s in st],"released_dhw":[]}})["manual_plan:space"]
    a,b=f([1]),f([1,2,3]); key=lambda o:[x for x in (o if isinstance(o,tuple) else dataclasses.astuple(o)) if isinstance(x,str)]; return key(a)==key(b)
@fact("D6-s9-03","the example fires again only for another override (real Home Assistant's Jinja)")
def _():
    md=Path("docs/automations.md").read_text(); tpl=re.search(r"- >-\n(\s+\{\{ trigger\.from_state is none.*?\}\})",md,re.S).group(1)
    code="import sys,jinja2\nE=jinja2.Environment()\nclass S:\n  def __init__(s,a): s.attributes=type('A',(dict,),{'__getattr__':dict.get})(a)\nO=type('O',(dict,),{'__getattr__':dict.get})(expires_at='T1')\nf=lambda a,b:E.from_string(sys.argv[1]).render(trigger=type('X',(),dict(from_state=S(a),to_state=S(b)))).strip()\nprint(f({'manual_override':O},{'manual_override':O}),f({},{'manual_override':O}))"
    o=subprocess.run(["/opt/hpo/venv-ha/bin/python","-c",code,tpl],capture_output=True,text=True,cwd="/",env={"PATH":os.environ["PATH"]}); print("   same override held / back from unavailable:",o.stdout.strip(),o.stderr[-200:]); return o.stdout.split()==["False","True"]
# ---- index
for k,u in (("solar_aperture_learning_enabled","solar aperture"),("internal_gains_learning_enabled","internal gains"),("comfort_learning_enabled","comfort preference"),("curve_learning_enabled","curve correction"),("dhw_quantile_targets_enabled","heavy-day target")):
    fact("D6-s9-04","a new install learns "+u)(lambda k=k: getattr(ec.EntryConfig.from_mapping({}),k) is False)
@fact("D6-s9-04","a contract comparison settles the month three ways at the defaults")
def _(): return float(ec.EntryConfig.from_mapping({}).contract_fixed_price or 0)==0.0
# ---- finnish
@fact("D6-s10-01","the heat loss follows from area, era, foundation and structure")
def _():
    S=[v for k,v in vars(presets).items() if k.startswith("STRUCTURE_") and isinstance(v,str)]
    r={s:presets.derive(presets.BuildingPreset(structure=s)).get(const.CONF_HOUSE_HEAT_LOSS_COEFFICIENT) for s in S}; print("   loss by structure",r); return len(set(r.values()))==1 and len(r)>2
@fact("D6-s10-01","a target above the maximum leaves the plan in permanent violation of the band")
def _():
    from profiles import prices,weather,house,solve_inputs
    from heatpump_optimizer.optimizer import HeatPumpOptimizer,OptimizationConfig
    import numpy as np; s=datetime(2026,1,15); out=[]
    for tgt in ({"target_temp":24.0},{"comfort_temp_day":24.0}):
        p=tm.ThermalParameters.from_config(house()); p.dhw_enabled=False; o=HeatPumpOptimizer(tm.ThermalModel(p),OptimizationConfig(horizon_hours=24,time_step_minutes=15,min_temp=17.0,max_temp=23.0,**tgt))
        ot,w,ra,so=weather("winter_mild",s); st=tm.ThermalState(room_temperature=21.0,slab_temperature=23.0,outdoor_temperature=float(ot[0]))
        x=np.asarray(o.optimize(inputs=solve_inputs(initial_state=st,prices=prices("winter_typical",s),outdoor_temps=ot,wind_speeds=w,precipitation=ra,solar_radiation=so,start_time=s)).room_temp_trajectory); out.append(int(((x<17-1e-6)|(x>23+1e-6)).sum()))
    print("   steps outside the band",out); return out==[0,0]
@fact("D6-s10-01","buffer loss is learned whenever the probe is set")
def _(): raise NotImplementedError("taken over from the finder's probe")
# ---- architecture
def blocked(mod):
    c=f"import sys\nclass B:\n  def find_spec(s,n,p=None,t=None):\n    if n.split('.')[0]=='homeassistant': raise ImportError('blocked')\nsys.meta_path.insert(0,B())\nimport types,importlib\np=types.ModuleType('heatpump_optimizer');p.__path__=['{PK}'];sys.modules['heatpump_optimizer']=p\nimportlib.import_module('heatpump_optimizer.{mod}')"
    return subprocess.run([sys.executable,"-c",c],capture_output=True,text=True).returncode
@fact("D6-s10-02","every module outside the documented importers imports without Home Assistant (4 sentences)")
def _():
    from concurrent.futures import ThreadPoolExecutor
    def top(p): return any((isinstance(n,ast.Import) and any(a.name.startswith("homeassistant") for a in n.names)) or (isinstance(n,ast.ImportFrom) and not n.level and (n.module or "").startswith("homeassistant")) for n in ast.parse(p.read_text()).body)
    free=[p.stem for p in PK.glob("*.py") if not p.name.startswith("._") and p.stem!="__init__" and not top(p)]
    with ThreadPoolExecutor(4) as ex: bad=[m for m,r in zip(free,ex.map(blocked,free)) if r]
    print("   modules with no module-level import:",len(free),"of which fail with it blocked:",bad); return bool(bad)
@fact("D6-s10-02","open_meteo.py owns the network client")
def _():
    u=sorted(p.name for p in PK.glob("[a-z_]*.py") if "async_get_clientsession(" in p.read_text()); print("   client sessions opened in",u); return len(u)>1
@fact("D6-s10-02","each outside service is reached through a Home Assistant entity or service")
def _(): return "open-meteo.com" in (PK/"const.py").read_text() and "async_get_clientsession(" in (PK/"open_meteo.py").read_text()
@fact("D6-s10-02","snapshots reaches persistence through store.py")
def _():
    t=ast.parse((PK/"snapshots.py").read_text()); return not any(isinstance(n,ast.ImportFrom) and (n.module=="store" or any(a.name=="store" for a in n.names)) for n in ast.walk(t))
@fact("D6-s10-02","no measured heat reads 'not measurable'")
def _():
    r={s:accuracy.cop_observability(electric=True,measured_heat=False,estimated=False,sensor=s) for s in(False,True)}; print("  ",r); return r[True]!=r[False]
@fact("D6-s10-02","the switch row names every switch")
def _():
    a=Path("docs/architecture.md").read_text(); i=a.index("├── switch.py"); return not re.search("hybrid|source|manual",a[i:i+600].split("├──")[1],re.I) and "HybridSourceSwitch" in (PK/"switch.py").read_text()
# ---- card, as text and with the admin gate evaluated
def fn(name):
    i=CARD.index("function "+name); j=CARD.index("\nfunction ",i+5); return CARD[i:j]
DOC_RAW=Path("docs/dashboard-card.md").read_text(); DOC=" ".join(DOC_RAW.split())
def label(key): return re.search(re.escape(f'"{key}"')+r':\s*"([^"]*)"',CARD).group(1)
fact("D6-s8-02","'More advice, once turned on' heading (2 sentences + picture)")(lambda: "More advice, once turned on" in DOC and "More advice, once turned on" not in CARD and label("advisor.optin_heading")=="More advice")
fact("D6-s8-02","'Undo' button")(lambda: "**Undo** throws the draft away" in DOC and label("whatif.undo_changes")!="Undo")
fact("D6-s8-02","'Press Enter to add a slot' label")(lambda: 'Press Enter to add a slot"' in DOC and "add a slot" not in label("slots.lane_aria"))
fact("D6-s8-02","debug row for everyone")(lambda: bool(re.search(r"if \(!isAdmin\([^)]*\)\) return",fn("healthDebugHtml"))))
@fact("D6-s8-02","Planning… ranked after Comfort/Boost and Fallback")
def _():
    rows=[l for l in DOC_RAW[DOC_RAW.index("After the title, a pill"):].splitlines() if l.startswith("| **")][:8]
    doc=next(i for i,l in enumerate(rows) if "Planning" in l)>next(i for i,l in enumerate(rows) if "Fallback" in l)>next(i for i,l in enumerate(rows) if "Comfort" in l)
    f=fn("statusPill"); return doc and f.index("startup.pill_planning")<min(f.index("status.comfort_unplanned"),f.index('"status.fallback"'))
fact("D6-s8-02","only Simulate, Save and Apply reach Home Assistant")(lambda: "only the Simulate, Save and Apply buttons reach Home Assistant" in DOC and bool(re.search(r'clear\(\) \{.{0,400}send\("clear_manual_plan"',CARD,re.S)))
fact("D6-s8-02","the pressed pill reads Starting…")(lambda: 'class="boost-note">${esc(L("boost.starting"))}' in CARD and CARD.count('L("boost.starting")')==1)
@fact("D6-s8-02","the lovelace example registers the card (real Home Assistant schema)")
def _():
    y=re.search(r"```yaml\s*\nlovelace:.*?```",DOC_RAW,re.S).group(0).strip("`")[4:]
    c="import sys,yaml,logging\nlogging.basicConfig()\nfrom homeassistant.components.lovelace import CONFIG_SCHEMA\nr=CONFIG_SCHEMA(yaml.safe_load(sys.argv[1]))\nprint('MODE',r['lovelace'].get('resource_mode'))"
    o=subprocess.run(["/opt/hpo/venv-ha/bin/python","-c",c,y],capture_output=True,text=True,cwd="/",env={"PATH":os.environ["PATH"],"HOME":"/tmp"}); print("  ",o.stdout.strip()[-100:],"|",o.stderr.strip()[-250:]); return "MODE storage" in o.stdout
tot={}
for fd,name,f in ALL:
    try: r=f(); v="FALSE" if r is True else "HOLDS" if r is False else "READ"
    except NotImplementedError as e: v="NOT-TRIED "+str(e)
    except Exception as e: v="ERROR "+repr(e)[:260]
    print(f"{v:6s} {fd} | {name}",flush=True); t=tot.setdefault(fd,{}); t[v.split()[0]]=t.get(v.split()[0],0)+1
for k,v in tot.items(): print("RESULT",k,v)
print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.3f}")
