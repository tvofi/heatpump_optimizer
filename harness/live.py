"""Reviewer's own: real Home Assistant, one tree. usage: live.py <tree>; prints one JSON line per fact."""
import sys, os, json, asyncio, importlib, pkgutil, logging, tempfile, types
sys.dont_write_bytecode = True
sys.path.append(os.environ["HX"]); tree = sys.argv[1]; sys.path.insert(0, tree)
import homeassistant
from homeassistant import const as hc, exceptions as hx
from homeassistant.core import HomeAssistant
from homeassistant.helpers import storage as hs, device_registry as dr, entity as he, debounce as hd, update_coordinator as uc
import voluptuous
def out(k, v): print(json.dumps([k, v], sort_keys=True, default=repr), flush=True)
out("ha", hc.__version__); out("voluptuous is", voluptuous.Schema.__module__)
import custom_components.heatpump_optimizer as pkg
mods, bad = {}, {}
for m in pkgutil.iter_modules(pkg.__path__):
    try: mods[m.name] = importlib.import_module(f"{pkg.__name__}.{m.name}")
    except Exception as e: bad[m.name] = f"{type(e).__name__}: {e}"
out("modules not imported", bad)
G = lambda m, n: getattr(mods.get(m), n, None)
for m in ("assistant_flow", "config_flow", "repairs", "services", "settings_index", "setup_page", "zone_flow"):
    if m in mods: out(f"{m}.vol is voluptuous", G(m, "vol") is voluptuous)
for m in ("binary_sensor", "button", "sensor"):
    if m in mods: out(f"{m}.EntityCategory is const and entity", G(m, "EntityCategory") is hc.EntityCategory is he.EntityCategory)
out("DeviceInfo", [G(m, "DeviceInfo") is dr.DeviceInfo is he.DeviceInfo for m in ("coordinator", "entity")])
out("Debouncer", G("coordinator", "Debouncer") is hd.Debouncer is uc.Debouncer)
D = G("store", "_DOWNGRADE")
out("_DOWNGRADE", [c.__module__ + "." + c.__name__ for c in D])
out("_DOWNGRADE is what storage raises", [c is getattr(hs, "UnsupportedStorageVersionError", None) for c in D])
out("HA storage raises a class of its own", hasattr(hs, "UnsupportedStorageVersionError"))
def norm(x):
    if isinstance(x, voluptuous.Schema): return ["S", norm(x.schema)]
    if isinstance(x, dict): return sorted([[type(k).__name__, str(getattr(k, "schema", k)), repr(getattr(k, "default", None))[:0], norm(v)] for k, v in x.items()], key=repr)
    if isinstance(x, (list, tuple)): return [norm(i) for i in x]
    import re; return re.sub(r" at 0x[0-9a-f]+", "", repr(x))
import hashlib
sch = {f"{m}.{n}": norm(v) for m, mod in mods.items() for n, v in vars(mod).items() if isinstance(v, voluptuous.Schema)}
out("module-level schemas", [len(sch), hashlib.sha256(json.dumps(sch, sort_keys=True).encode()).hexdigest()[:16]])
sv = mods.get("services")
if sv:
    schema = sv.SERVICE_SCHEMA_ASSIGN_ENTITY if hasattr(sv, "SERVICE_SCHEMA_ASSIGN_ENTITY") else next(v for n, v in vars(sv).items() if isinstance(v, voluptuous.Schema) and "manual_setpoint" in map(str, v.schema))
    MV = sv.CONF_MIXING_VALVE_TARGET_ENTITY; MT = sv.CONF_MIXING_VALVE_TARGET
    r = {}
    for v in (0, 0.0, 4.9, 5, 21, "21", 45, 60, 1000, -1, None, "x", True, float("nan")):
        try: r[repr(v)] = repr(schema({"key": MV, "entity_id": "", "manual_setpoint": v}).get("manual_setpoint"))
        except Exception as e: r[repr(v)] = type(e).__name__
    out("schema manual_setpoint", r)
    sv._refuse_shared_entity = lambda *a: None; sv.identity_update = lambda *a, **k: {}
    async def drive(data):
        e = types.SimpleNamespace(options={"kept": 1}, data={}, entry_id="e"); got = []
        sv._loaded_entries = lambda h, t: [e]
        h = types.SimpleNamespace(states=types.SimpleNamespace(get=lambda x: object()),
            config_entries=types.SimpleNamespace(async_update_entry=lambda en, **k: got.append(k)))
        return [await sv.handle_assign_entity(h, types.SimpleNamespace(data=data)), got]
    r = {}
    for key in (MV, "heat_pump_power_entity"):
        for ent in ("", "sensor.x"):
            for sp in ("absent", None, 0, 0.0, -0.0, 21.0, "21"):
                d = {"key": key, "entity_id": ent} | ({} if sp == "absent" else {"manual_setpoint": sp})
                try: r[f"{key}|{ent}|{sp!r}"] = asyncio.run(drive(d))
                except Exception as x: r[f"{key}|{ent}|{sp!r}"] = f"{type(x).__name__}: {x}"
    out("assign_entity", r)
async def stores():
    with tempfile.TemporaryDirectory() as t:
        hass = HomeAssistant(t); os.makedirs(t + "/.storage")
        for ver in (1, 99):
            json.dump({"version": ver, "minor_version": 1, "key": "k%d" % ver, "data": {"a": 1}}, open(f"{t}/.storage/k{ver}", "w"))
            st = mods["store"].QuarantiningStore(hass, 1, "k%d" % ver)
            try: res = await st.async_load()
            except BaseException as e: res = f"{type(e).__module__}.{type(e).__name__}"
            out(f"store load of version {ver}", [res, sorted(f.replace(t, "") .split(".corrupt")[0] for f in os.listdir(t + "/.storage"))])
        await hass.async_stop(force=True)
if "store" in mods: asyncio.run(stores())
