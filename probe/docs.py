"""The documented examples, loaded as they stand in docs/automations.md, in a real core."""
import asyncio, json, os, re, tempfile, shutil
import yaml
from hx import *
import hx
TXT=open(os.environ["HEAD_TREE"]+"/docs/automations.md").read()
BLOCKS=[yaml.safe_load(b)["automation"][0] for b in re.findall(r"```yaml\n(automation:.*?)```",TXT,re.S)]
M={"baseline_source":"house meter"}; H={"baseline_source":"heat pump meter only (baseline load invisible)"}
S="sensor.heat_pump_optimizer_cost_power_headroom"; P="sensor.heat_pump_optimizer_cost_current_electricity_price"
DAYS=json.load(open(os.environ["PROBE_TMP"]+"/ranks.json"))
async def load(block, calls, states):
    hx.LOG.clear(); cfg=tempfile.mkdtemp(prefix="ha-",dir=os.environ["PROBE_TMP"]); hass=core.HomeAssistant(cfg); hass.config.skip_pip=True
    loader.async_setup(hass); hass.config_entries=config_entries.ConfigEntries(hass,{}); await bootstrap.async_load_base_functionality(hass)
    for d,s in (("switch","turn_on"),("switch","turn_off"),("heatpump_optimizer","set_mode"),("notify","persistent_notification"),("notify","mobile_app_phone")):
        hass.services.async_register(d,s,lambda c: calls.append((c.service,dict(c.data))))
    for e,(st,a) in states.items(): hass.states.async_set(e,st,a)
    await async_setup_component(hass,"automation",{"automation":[block]}); await hass.async_block_till_done()
    await hass.async_start(); await hass.async_block_till_done()
    return SimpleNamespace(hass=hass,cfg=cfg)
async def main():
    print("HOME ASSISTANT",VERSION,"| examples:",[b["alias"] for b in BLOCKS])
    for t,first,seq in (("restart, meter a minute late",("8.0",H),[("1.0",M),("0.5",M)]),("no house meter",("8.0",H),[("1.0",H)]),("meter there, 6 to 1",("6.0",M),[("1.0",M)])):
        calls=[]; box=await load(BLOCKS[0],calls,{S:first})
        for v,a in seq: await put(box.hass,S,v,a)
        print(f"   EV {t:30s}", [c[0] for c in calls] or "no call", [l for l in hx.LOG if "probe" in l or "emplate" in l][:1]); await end(box)
    for name in list(DAYS)[:2]+list(DAYS)[3:4]:
        calls=[]; box=await load(BLOCKS[1],calls,{P:("unavailable",{})}); marks=[]
        for at,cur,rank in DAYS[name]:
            n=len(calls); await put(box.hass,P,cur,{"day_rank":rank}); marks+=[f"{at[8:10]}/{at[11:16]} {c[1]['mode']}" for c in calls[n:]]
        print(f"   price {name:46s}",marks); await end(box)
asyncio.run(main())
