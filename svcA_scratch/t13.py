import sys, copy, json; sys.path.insert(0, sys.argv[1])
from rig import *
from homeassistant.helpers import storage as S
from homeassistant.helpers.storage import _reset_store_disk
async def main():
    _reset_store_disk()
    hass, entry = make({"dhw_tank_volume":180.0})
    await setup(hass, entry); await cycle(entry); await drain(hass)
    c=entry.runtime_data
    snap = (dict(S._DISK), copy.deepcopy(entry.options), copy.deepcopy(entry.data), list(hass.config_entries.updated), list(hass.config_entries.reloaded), {k: (hass.states.get(k).state) for k in hass.states.keys()}, json.dumps(c._ctx._opt_config.__dict__, default=str))
    r = await hass.services.async_call("heatpump_optimizer","export_tuning_brief",{})
    await drain(hass)
    after = (dict(S._DISK), copy.deepcopy(entry.options), copy.deepcopy(entry.data), list(hass.config_entries.updated), list(hass.config_entries.reloaded), {k: (hass.states.get(k).state) for k in hass.states.keys()}, json.dumps(c._ctx._opt_config.__dict__, default=str))
    names=["disk","options","data","updated","reloaded","states","opt_config"]
    print("keys", sorted(r.keys()), "brief type", type(r["brief"]).__name__, "prompt len", len(r["prompt"]))
    for n,a,b in zip(names,snap,after):
        if a!=b:
            if n=="disk":
                ch=[k for k in set(a)|set(b) if a.get(k)!=b.get(k)]; print("CHANGED disk keys", ch)
            else: print("CHANGED", n)
        else: print("same", n)
    # redaction spot check: entity ids present?
    s=json.dumps(r)
    print("entity ids in output:", [e for e in ["sensor.indoor","sensor.outdoor","sensor.prices","weather.home"] if e in s])
asyncio.run(main())
