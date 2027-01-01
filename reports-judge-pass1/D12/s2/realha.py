#!/usr/bin/env python3
"""D12.M4, levels ha_version_floor and ha_version_typed: the shipped package inside a real Home Assistant of each version.
Metric: installs whose real config entry ends LOADED with a published plan, every platform's entities added, and no ERROR record,
over a covering array in which every level of every axis is drawn (strength 1), so every pair (HA version, level) is run.
Command (one per version, from the export root, NOT with tests/hastub on the path):
  <venv of that HA version>/bin/python dev/audit/rounds/round13/D12/s2/realha.py --cells <d12-cells --pairs output> --out <jsonl> [--shard i/n]
Instrumented: heatpump_optimizer:async_setup_entry through homeassistant.config_entries.ConfigEntries.async_setup.
Key: entry state, state machine, coordinator.data. Perturbation: --drop-price removes the scripted Tibber answer: loaded must fall to 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU; Python 3.13 (2025.6.0) and 3.14 (2026.12.4)."""
import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_k, "1")
import argparse, asyncio, collections, json, logging, math, pathlib, random, resource, shutil, sys, tempfile, time, traceback
ROOT = pathlib.Path.cwd(); PKG = ROOT/"custom_components"/"heatpump_optimizer"
sys.path[:] = [q for q in sys.path if "hastub" not in q]
sys.path.insert(0, str(ROOT))
from datetime import datetime, timedelta, timezone
import homeassistant.const as hac
from homeassistant import loader
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import SupportsResponse
from homeassistant.setup import async_setup_component
from homeassistant.util import dt as dt_util
from homeassistant import auth, bootstrap
from homeassistant.config_entries import ConfigEntries, ConfigEntry
from homeassistant.core import CoreState, HomeAssistant
from types import MappingProxyType
import custom_components.heatpump_optimizer as integration
from custom_components.heatpump_optimizer import const, coordinator as cmod, open_meteo as ommod
sys.modules.setdefault("heatpump_optimizer", integration)
import importlib.util
def _load(name, path, alias=None):
    """plantlib/cells tables without the stub: only their data and pure functions are used here."""
    src = path.read_text(); ns = {"__name__": name, "__file__": str(path)}
    return src, ns
def facts():
    """The tables and pure builders of plantlib.py, executed without its stub imports."""
    src = (pathlib.Path(__file__).parent/"plantlib.py").read_text()
    a, b, c = src.index("START = "), src.index("def eid("), src.index("class Resp")
    d = src.index("UNITS = dict"); ns = {"datetime":datetime,"timedelta":timedelta,"timezone":timezone,"const":const,"math":math}
    sys.path.insert(0, str(ROOT/"tests")); import profiles; ns["profiles"] = profiles
    exec(src[a:d+src[d:].index("\n")], ns); return ns
F = facts()
SIZES = {"tank_volume":{"min":50.0,"default":200.0,"max":1500.0},"house_size":{"min":(20.0,0.01),"default":(140.0,0.15),"max":(1000.0,1.0)}}
C = lambda n: getattr(const, n)

def read_cells(path):
    lv = {}
    for line in open(path):
        it = line.split("\t")[0].strip()
        if it.startswith("level "): a, l = it[6:].split("=",1); lv.setdefault(a, []).append(l)
    return lv
def draw(lv, seed=13):
    rng = random.Random(seed); axes = [a for a in lv if not a.startswith("ha_version")]; n = max(len(lv[a]) for a in axes)*2
    cols = {a: (lambda s: (rng.shuffle(s), s)[1])([lv[a][i % len(lv[a])] for i in range(n)]) for a in axes}
    out = [{a: cols[a][i] for a in axes} for i in range(n)]
    for c in out:  # the refusal pair is its own check in cells.py; here an entity price source carries its entity
        if c["price_source"] == "entity": c["CONF_PRICE_ENTITY"] = "present"
    for a in axes:  # what the repair above removed is drawn back on a tibber install
        for l in lv[a]:
            if not any(c[a] == l for c in out): next(c for c in out if c["price_source"] == "tibber")[a] = l
    return out
from typing import Any
OPT = {}
STATES = None
def opt_map():
    src = (pathlib.Path(__file__).parent/"cells.py").read_text(); a = src.index("OPT = {"); b = src.index("UNIT = ("); ns = {}; exec(src[a:b], ns); return ns["OPT"]
OPT = opt_map()

def live_states(c, now):
    u = {k: c[k] for k in ("temperature_unit","power_unit","flow_unit","energy_unit")}; out = {}
    for n, (dom, kind, v) in F["E"].items():
        if c[n] != "present": continue
        e = F["eid"](n); at = {}
        if kind == "s": s = v; at = {"options":["heating","dhw","off"]}
        elif kind == "t":
            if n == "CONF_OUTDOOR_TEMP_ENTITY": v = float(F["profiles"].weather(c["climate"], now.replace(tzinfo=None))[0][4*now.hour])
            s = repr(round(F["T_FROM_C"][u["temperature_unit"]](v), 6)); at = {"unit_of_measurement":u["temperature_unit"],"device_class":"temperature"}
        elif kind == "sp": s = str(v); at = {"unit_of_measurement":"°C","min":-10,"max":65,"step":0.5}
        elif kind == "p": s = repr(v/const.POWER_UNIT_TO_KW[u["power_unit"]]); at = {"unit_of_measurement":u["power_unit"],"device_class":"power"}
        elif kind == "e": s = repr(v/const.ENERGY_UNIT_TO_KWH[u["energy_unit"]]); at = {"unit_of_measurement":u["energy_unit"],"device_class":"energy"}
        elif kind == "f": s = repr(v/const.FLOW_UNIT_TO_KG_S[u["flow_unit"]]); at = {"unit_of_measurement":u["flow_unit"],"device_class":"volume_flow_rate"}
        elif kind == "price":
            ser = F["price_series"](c["price_shape"]); r = lambda q: [{"start":t.isoformat(),"end":(t+timedelta(hours=1)).isoformat(),"value":x} for t, x in q]
            s = str(ser[0][1]); at = {"unit_of_measurement":"SEK/kWh","raw_today":r(ser[:24]),"raw_tomorrow":r(ser[24:])}
        elif kind == "pvf": s = "0"; at = {"detailedForecast":[{"period_start":(F["START"]+timedelta(minutes=30*i)).isoformat(),"pv_estimate":1.0} for i in range(96)]}
        else: s = str(v); at = {"unit_of_measurement":kind} if kind else {}
        out[e] = (s, at)
    return out

class Cap(logging.Handler):
    def __init__(self): super().__init__(logging.WARNING); self.rows = []
    def emit(self, r):
        self.rows.append((r.levelname, r.name, r.getMessage()[:400] + ((" | " + repr(r.exc_info[1])[:200]) if r.exc_info and r.exc_info[1] else "")))

async def boot(cfgdir):
    """A real core of this version with its registries and config entries, no network server started."""
    hass = HomeAssistant(cfgdir); hass.config.skip_pip = True; loader.async_setup(hass)
    hass.config_entries = ConfigEntries(hass, {})
    await bootstrap.async_load_base_functionality(hass)
    hass.auth = await auth.auth_manager_from_config(hass, [{"type":"homeassistant"}], [])
    hass.set_state(CoreState.running)
    if not await async_setup_component(hass, "http", {"http": {}}): raise RuntimeError("http did not set up")
    return hass

async def one(k, c, drop):
    out = {"id":k, "cell":c}; cfgdir = tempfile.mkdtemp(prefix="hpo-ha-"); cc = pathlib.Path(cfgdir)/"custom_components"; cc.mkdir(); os.symlink(PKG, cc/"heatpump_optimizer")
    today = dt_util.utcnow().replace(hour=0, minute=0, second=0, microsecond=0); F["START"] = today
    cfg = {"tibber_token":"tok","weather_entity":"weather.home","target_temperature":21.0,"min_temperature":19.0,"max_temperature":23.0,"dhw_enabled":True}
    for a, key in OPT.items(): cfg[C(key)] = c[a]
    cfg[C("CONF_UPPER_EMITTER")] = cfg[C("CONF_LOWER_EMITTER")] = c["emitter"]; cfg[C("CONF_DHW_TANK_VOLUME")] = SIZES["tank_volume"][c["tank_volume"]]
    cfg[C("CONF_HEATED_AREA")], cfg[C("CONF_HOUSE_HEAT_LOSS_COEFFICIENT")] = SIZES["house_size"][c["house_size"]]
    for f in ("CONF_PV_ENABLED","CONF_AWAY_ENABLED","CONF_BUILDING_PRESET_ENABLED"): cfg[C(f)] = True
    if cfg[C("CONF_GRID_FEE_MODE")] == "rules": cfg["grid_fee_rules"] = "Mon-Fri 06:00-22:00 = 0.25"
    for n in F["E"]:
        if c[n] == "present": cfg[C(n)] = [F["eid"](n)] if n == "CONF_PV_FORECAST_ENTITIES" else F["eid"](n)
    ses = F["Session"](c["price_shape"], tibber_fault="http500" if drop else None); cmod.async_get_clientsession = ommod.async_get_clientsession = lambda h, verify_ssl=True: ses
    cap = Cap(); root = logging.getLogger(); root.addHandler(cap); t0 = time.time()
    try:
        hass = await boot(cfgdir)
        try:
            hass.config.language = c["language"]; await hass.config.async_set_time_zone("UTC"); hass.config.latitude, hass.config.longitude = 59.3, 18.1
            now = dt_util.utcnow()
            for e, (s, at) in live_states(c, now).items(): hass.states.async_set(e, s, at)
            hass.states.async_set("weather.home","cloudy",{"temperature":-4.0,"temperature_unit":"°C","wind_speed_unit":"m/s","precipitation_unit":"mm"})
            tt, w, r, g = F["profiles"].weather(c["climate"], today.replace(tzinfo=None))
            fc = [{"datetime":(today+timedelta(hours=h)).isoformat(),"temperature":float(tt[4*(h%24)]),"wind_speed":float(w[4*(h%24)]),"precipitation":float(r[4*(h%24)]),"humidity":80.0,"solar_irradiance":float(g[4*(h%24)])} for h in range(48)]
            async def gf(call): return {"weather.home":{"forecast":fc}}
            hass.services.async_register("weather","get_forecasts",gf,supports_response=SupportsResponse.ONLY)
            async def sink(call): out.setdefault("calls",[]).append((call.domain, call.service, call.data.get("entity_id")))
            for d, s in (("number","set_value"),("switch","turn_on"),("switch","turn_off"),("homeassistant","turn_on"),("homeassistant","turn_off"),("select","select_option"),("climate","set_temperature")): hass.services.async_register(d, s, sink)
            from custom_components.heatpump_optimizer import config_flow as cfl
            fl = cfl.HeatPumpOptimizerConfigFlow
            entry = ConfigEntry(domain="heatpump_optimizer", title="Heat Pump Optimizer", data=cfg, options={}, version=fl.VERSION, minor_version=getattr(fl,"MINOR_VERSION",1),
                                source="user", unique_id=None, discovery_keys=MappingProxyType({}), **({"subentries_data": None} if "subentries_data" in ConfigEntry.__init__.__code__.co_varnames else {}))
            await hass.config_entries.async_add(entry); await hass.async_block_till_done()
            out["state"] = entry.state.value; out["reason"] = str(entry.reason)
            if entry.state is ConfigEntryState.LOADED:
                co = entry.runtime_data
                if c["operation_mode"] != "auto": await co.async_set_mode(c["operation_mode"], refresh=False)
                await co.async_refresh(); await hass.async_block_till_done()
                for _ in range(240):  # the background first solve and this refresh share one gate; wait for the published plan
                    if c["operation_mode"] not in ("auto","economy") or (co.data or {}).get("optimization_status") == "optimal": break
                    await asyncio.sleep(0.5); await co.async_refresh()
                await hass.async_block_till_done()
                res = co._optimization_result; out["planned"] = res is not None; out["status"] = (co.data or {}).get("optimization_status"); out["ok"] = co.last_update_success
                mine = [s for s in hass.states.async_all() if s.entity_id not in {F["eid"](n) for n in F["E"]} and s.entity_id != "weather.home"]
                out["entities"] = len(mine); out["unavailable"] = sum(s.state == "unavailable" for s in mine)
                if STATES:
                    from homeassistant.helpers import entity_registry as er
                    reg = er.async_get(hass); dump = {s.entity_id: {"entity_id": s.entity_id, "state": s.state, "attributes": json.loads(json.dumps(dict(s.attributes), default=str))} for s in hass.states.async_all()}
                    ents = {e.entity_id: {"entity_id": e.entity_id, "translation_key": e.translation_key, "unique_id": e.unique_id, "platform": e.platform, "device_id": e.device_id} for e in reg.entities.values()}
                    json.dump({"id": k, "ha": hac.__version__, "language": c["language"], "states": dump, "entities": ents}, open(os.path.join(STATES, f"{hac.__version__}_{k}.json"), "w"))
                out["unloaded"] = await hass.config_entries.async_unload(entry.entry_id); await hass.async_block_till_done()
        finally: await hass.async_stop(force=True)
    except Exception as err: out["exc"] = repr(err)[:400]; out["tb"] = traceback.format_exc()[-1500:]
    finally: root.removeHandler(cap); shutil.rmtree(cfgdir, ignore_errors=True)
    out["errors"] = [r for r in cap.rows if r[0] in ("ERROR","CRITICAL")]; out["warnings"] = [r for r in cap.rows if r[0] == "WARNING" and "heatpump" in r[1]+r[2]][:12]; out["s"] = round(time.time()-t0,1)
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--cells", required=True); ap.add_argument("--out", required=True); ap.add_argument("--shard", default="0/1"); ap.add_argument("--limit", type=int); ap.add_argument("--drop-price", action="store_true"); ap.add_argument("--states", help="directory for one entity-state dump per install (card.mjs reads them)")
    global STATES
    a = ap.parse_args(); STATES = a.states; lv = read_cells(a.cells); arr = draw(lv)[:a.limit]; i, n = map(int, a.shard.split("/"))
    done = {json.loads(l)["id"] for l in open(a.out)} if os.path.exists(a.out) else set()
    for k, c in enumerate(arr):
        if k % n != i or k in done: continue
        r = asyncio.run(one(k, c, a.drop_price)); open(a.out,"a").write(json.dumps(r, default=str)+"\n")
        print("cell", k, r["s"], r.get("state"), r.get("planned"), r.get("status"), r.get("entities"), r.get("exc"), r["errors"][:3], flush=True)
    res = [json.loads(l) for l in open(a.out)]; sol = {"auto","economy"}
    print(f"RESULT ha_version={hac.__version__}\nRESULT installs={len(res)} count\nRESULT loaded={sum(r.get('state')=='loaded' for r in res)} count\nRESULT solving_unplanned={sum(r['cell']['operation_mode'] in sol and r.get('status') != 'optimal' for r in res)} count")
    print(f"RESULT with_errors={sum(bool(r['errors'] or r.get('exc')) for r in res)} count\nRESULT levels={len({x for r in res for x in r['cell'].items()})} count")
    print("RESULT thread_factor=1.0 (pinned; no timing claimed)"); print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT swapins=%d" % resource.getrusage(resource.RUSAGE_SELF).ru_nswap)
if __name__ == "__main__": main()
