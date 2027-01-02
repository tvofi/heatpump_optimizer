"""The integration and one economy automation together in a real Home Assistant, over a restart: realboot.py first|second|late <config folder> <blueprint file>.
first: the price enters the dear side, the automation acts, Home Assistant stops. second: starts again with the price already cheap, as after a fall while it was down.
late: the same, but the price entity appears only after the start. Prints when the price sensor had its first value and when the automation began to listen."""
import asyncio, json, os, pathlib, shutil, sys, time
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
STAGE,CFG,BP=sys.argv[1],pathlib.Path(sys.argv[2]),sys.argv[3]; TREE=pathlib.Path(os.environ["HEAD_TREE"]); PORT=int(os.environ.get("PROBE_PORT","28123"))
S="sensor.heat_pump_optimizer_cost_current_electricity_price"; FEED="sensor.nordpool"; INP=json.loads(os.environ.get("BP_INPUT","{}"))
if STAGE=="first":
    shutil.rmtree(CFG,ignore_errors=True); (CFG/"custom_components").mkdir(parents=True); shutil.copytree(TREE/"custom_components/heatpump_optimizer",CFG/"custom_components/heatpump_optimizer",ignore=shutil.ignore_patterns("__pycache__"))
    (CFG/"blueprints/automation/hpo").mkdir(parents=True); shutil.copy(BP,CFG/"blueprints/automation/hpo/econ.yaml")
    (CFG/"configuration.yaml").write_text(f"homeassistant:\n  time_zone: Europe/Stockholm\nhttp:\n  server_port: {PORT}\nautomation:\n  - id: a1\n    alias: probe\n    use_blueprint:\n      path: hpo/econ.yaml\n      input: {json.dumps({'price_sensor':S,**INP})}\n")
sys.path.insert(0,str(CFG))
from homeassistant import bootstrap, config_entries as ce, runner
from homeassistant.const import __version__ as VERSION
from homeassistant.helpers import trigger as trig
T0=time.monotonic(); LINE=[]; CALLS=[]
def mark(t): LINE.append(f"{time.monotonic()-T0:6.2f} s  {t}")
def feed(hass,dear_now,step=0.0):
    now=datetime.now(ZoneInfo("Europe/Stockholm")); d=now.replace(hour=0,minute=0,second=0,microsecond=0)
    peak={(now.hour+i)%24 for i in range(4)} if dear_now else {(now.hour+6+i)%24 for i in range(4)}
    rows=[{"start":(d+timedelta(hours=h)).isoformat(),"end":(d+timedelta(hours=h+1)).isoformat(),"value":(2.0 if h in peak else 1.0)+step} for h in range(24)]
    hass.states.async_set(FEED,str(rows[now.hour]["value"]),{"raw_today":rows,"raw_tomorrow":[],"unit_of_measurement":"SEK/kWh"})
base=bootstrap.async_load_base_functionality
async def early(hass):
    out=await base(hass)
    def seen(ev):
        if ev.data["entity_id"]==S:
            o,n=ev.data["old_state"],ev.data["new_state"]; mark(f"price sensor {o.state if o else None} -> {n.state if n else None}, day_rank {n.attributes.get('day_rank') if n else None}")
    hass.bus.async_listen("state_changed",seen); hass.bus.async_listen_once("homeassistant_start",lambda e:mark("homeassistant_start")); hass.bus.async_listen_once("homeassistant_started",lambda e:mark("homeassistant_started"))
    def call(ev):
        if ev.data.get("domain")=="heatpump_optimizer": CALLS.append(ev.data["service_data"].get("mode")); mark(f"call {ev.data['service']} {ev.data['service_data'].get('mode')}")
    hass.bus.async_listen("call_service",call)
    if STAGE!="late": feed(hass,False)
    return out
bootstrap.async_load_base_functionality=early
init=trig.async_initialize_triggers
async def initialised(*a,**k):
    r=await init(*a,**k); mark("the automation begins to listen"); return r
trig.async_initialize_triggers=initialised
def entry():
    from custom_components.heatpump_optimizer import const as c
    now=datetime.now(timezone.utc).isoformat(); store=CFG/".storage"; store.mkdir(exist_ok=True); p=store/"core.config_entries"
    if p.exists(): return
    e={"created_at":now,"modified_at":now,"data":{"name":"Heat Pump Optimizer","price_source":c.PRICE_SOURCE_ENTITY},"options":{c.CONF_PRICE_ENTITY:FEED},"disabled_by":None,"discovery_keys":{},"domain":"heatpump_optimizer","entry_id":"01JHPA9NGHTHACNTNR00000001",
       "version":c.CONFIG_ENTRY_VERSION,"minor_version":c.CONFIG_ENTRY_MINOR_VERSION,"pref_disable_new_entities":False,"pref_disable_polling":False,"source":"user","subentries":[],"title":"Heat Pump Optimizer","unique_id":None}
    p.write_text(json.dumps({"version":ce.STORAGE_VERSION,"minor_version":ce.STORAGE_VERSION_MINOR,"key":"core.config_entries","data":{"entries":[e]}}))
async def settle(hass,s=2.0): await hass.async_block_till_done(); await asyncio.sleep(s); await hass.async_block_till_done()
async def main():
    import dataclasses
    entry(); want=dict(config_dir=str(CFG),verbose=False,log_rotate_days=None,log_file=str(CFG/"ha.log"),log_no_color=True,skip_pip=True,recovery_mode=False,debug=False,open_ui=False)
    hass=await bootstrap.async_setup_hass(runner.RuntimeConfig(**{k:v for k,v in want.items() if k in {f.name for f in dataclasses.fields(runner.RuntimeConfig)}}))
    await hass.async_start(); await settle(hass)
    en=hass.config_entries.async_entries("heatpump_optimizer")[0]; co=en.runtime_data; st=hass.states.get(S)
    print(f"HOME ASSISTANT {VERSION}, {STAGE}: entry {en.state}, automation {hass.states.get('automation.probe').state if hass.states.get('automation.probe') else None}, mode after the start {co._mode}, price sensor {st.state if st else None}")
    steps=[("dear",True,0.0)] if STAGE=="first" else [("cheap",False,0.001*i) for i in range(1,4)]
    for name,dear,step in steps:
        mark(f"-- the price entity now reads {name}, one refresh"); feed(hass,dear,step); await co.async_refresh(); await settle(hass)
    print("\n".join("   "+x for x in LINE[:60])); print(f"   mode calls: {CALLS or 'none'}; mode at the end: {co._mode}")
    await hass.async_stop(force=True)
asyncio.run(main())
