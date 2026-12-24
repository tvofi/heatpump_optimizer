"""This integration in a real Home Assistant core: a power switch whose turn_off is slow, or never answers.

Run from a tree root with Home Assistant installed: python realha.py <arm>
arms: slow (2 s), hang (awaits for ever), thread (a thread that never ends), stop_hang, reload_hang, remove_hang
"""
import asyncio, json, os, shutil, sys, tempfile, threading, time, logging
from datetime import timedelta
from unittest.mock import MagicMock, AsyncMock
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ[v]="1"
ROOT=os.getcwd(); ARM=sys.argv[1]; CAP=float(os.environ.get("CAP","45"))
logging.basicConfig(level=logging.WARNING, format="LOG %(name)s %(message)s"); 
cfg=tempfile.mkdtemp(prefix="hacfg"); os.symlink(os.path.join(ROOT,"custom_components"),os.path.join(cfg,"custom_components")); sys.path.insert(0,cfg)
from homeassistant import loader
from homeassistant.core import HomeAssistant, CoreState
from homeassistant.config_entries import ConfigEntries, ConfigEntry
from homeassistant.helpers import area_registry, device_registry, entity_registry, entity, issue_registry, category_registry, floor_registry, label_registry, restore_state, translation
from homeassistant.util import dt as dt_util
import homeassistant.components as _hc
for m in ("mqtt","recorder","recorder.statistics","recorder.history","recorder.models"):
    mod=MagicMock(); mod.is_connected=lambda h: False; sys.modules["homeassistant.components."+m]=mod
    if "." not in m: setattr(_hc,m,mod)
LOG=[]; T0=time.monotonic(); el=lambda: round(time.monotonic()-T0,2)
def say(*a): print(f"[{el():6.2f}]",*a,flush=True)
async def main():
    hass=HomeAssistant(cfg); hass.config.config_dir=cfg; hass.config.skip_pip=True
    await hass.config.async_set_time_zone("Europe/Stockholm"); hass.config.latitude,hass.config.longitude=57.7,12.0
    from homeassistant.helpers import frame; frame.async_setup(hass); loader.async_setup(hass); entity.async_setup(hass); translation.async_setup(hass)
    hass.http=MagicMock(); hass.http.async_register_static_paths=AsyncMock()
    for comp in ("http","frontend","ai_task","homeassistant"): hass.config.components.add(comp)
    hass.config_entries=ConfigEntries(hass,{}); await hass.config_entries.async_initialize()
    device_registry.async_setup(hass) if hasattr(device_registry,"async_setup") else None
    entity_registry.async_setup(hass) if hasattr(entity_registry,"async_setup") else None
    for r in (area_registry,category_registry,device_registry,entity_registry,floor_registry,issue_registry,label_registry):
        x=r.async_load(hass); (await x) if asyncio.iscoroutine(x) else None
    x=restore_state.async_load(hass); (await x) if asyncio.iscoroutine(x) else None
    now=dt_util.now().replace(minute=0,second=0,microsecond=0)
    st=hass.states.async_set
    st("sensor.prices","0.5",{"raw_today":[{"start":(now+timedelta(hours=h)).isoformat(),"value":round(0.5+0.1*(h%4),3)} for h in range(-2,48)]})
    st("sensor.indoor","18.0",{"unit_of_measurement":"°C"}); st("switch.hp","on"); st("weather.home","cloudy",{"temperature":-10.0,"temperature_unit":"°C"})
    st("number.space_sp","35",{"min":20,"max":55,"step":0.5,"unit_of_measurement":"°C"})
    release=asyncio.Event(); tev=threading.Event()
    async def onoff(call):
        ents=call.data["entity_id"]; ent=ents[0] if isinstance(ents,list) else ents; new="on" if call.service=="turn_on" else "off"
        say("call",call.service,ent); LOG.append((el(),"call",new))
        if new=="off":
            if ARM in("thread",): await hass.async_add_executor_job(tev.wait)
            elif ARM=="slow": await asyncio.sleep(2)
            else: await release.wait()
        st(ent,new); LOG.append((el(),"landed",new)); say("landed",new)
    async def sink(call): pass
    for d in("switch","homeassistant"):
        for s in("turn_on","turn_off"): hass.services.async_register(d,s,onoff)
    hass.services.async_register("number","set_value",sink)
    hass.set_state(CoreState.running)
    sys.path.insert(0,os.path.join(ROOT,"tests")); 
    data=json.load(open(os.environ["DATA"]))
    kw=dict(version=int(os.environ.get("EV","1")),minor_version=1,domain="heatpump_optimizer",title="hp",data=data,options={},source="user",unique_id="u",discovery_keys={},subentries_data=[],entry_id="e1")
    entry=ConfigEntry(**kw)
    if ARM=="send":
        import importlib; wp=importlib.import_module("custom_components.heatpump_optimizer.worker_pipe"); real=wp.send_job
        def sj(stream,job):
            t=time.monotonic(); real(stream,job); say("SEND",len(job),"bytes in",round(time.monotonic()-t,3),"s")
        wp.send_job=sj
    await hass.config_entries.async_add(entry); say("setup",entry.state,entry.reason)
    c=entry.runtime_data
    for _ in range(600):
        await asyncio.sleep(0.1)
        if c.data and c.data.get("optimization_status") not in(None,"not_run") and c._refresh_task is None: break
    say("solved",c.data.get("optimization_status") if c.data else None)
    for d in("switch","homeassistant"):
        for sv in("turn_on","turn_off"): hass.services.async_register(d,sv,onoff)
    n=len(LOG)
    # the room goes over its limit: the early cut-off sends the off
    st("sensor.indoor","24.5",{"unit_of_measurement":"°C"}); await asyncio.sleep(0.5)
    if not LOG[n:]:
        import importlib; pa=importlib.import_module("custom_components.heatpump_optimizer.pump_arbiter")
        co=pa.switch_supply(hass,entry,c.effective_config,"switch.hp",False,"early_cutoff")
        (c.tasks.spawn(co,stop=True) if hasattr(c,"tasks") else hass.async_create_task(co)); await asyncio.sleep(0.3)
    say("off sent",LOG[n:])
    async def timed(name,coro):
        t=time.monotonic(); task=asyncio.ensure_future(coro)
        done,_=await asyncio.wait({task},timeout=CAP)
        say("RESULT",name,"returned" if done else f"STILL WAITING after {CAP:g} s",round(time.monotonic()-t,2),"s", (repr(task.exception()) if done and task.exception() else ""), entry.state)
        return task
    if ARM=="send":
        for _ in range(2): await c.async_refresh()
        os._exit(0)
    if ARM=="stop_hang":
        await timed("stop",hass.async_stop(force=True)); 
    elif ARM=="reload_hang": t=await timed("reload",hass.config_entries.async_reload("e1"))
    elif ARM=="remove_hang": t=await timed("remove",hass.config_entries.async_remove("e1"))
    else: t=await timed("unload",hass.config_entries.async_unload("e1"))
    if ARM!="stop_hang":
        say("switch",hass.states.get("switch.hp").state,LOG[n:])
        if ARM in("hang","reload_hang"):
            await timed("stop while the unload waits",hass.async_stop(force=True))
        release.set(); tev.set(); await asyncio.sleep(1.0); say("after the call answers",hass.states.get("switch.hp").state,LOG[n:],entry.state)
    sys.stdout.flush(); os._exit(0)
try: asyncio.run(main())
except BaseException as e:
    import traceback; traceback.print_exc(); os._exit(2)
