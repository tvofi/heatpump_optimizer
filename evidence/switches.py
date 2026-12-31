"""switches.py <tree>: the four triggered switches and the two form-side settings, on against off, no solve."""
import sys, os, asyncio, types
tree = os.path.abspath(sys.argv[1]); sys.argv = ["x", tree]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import probe as P
S, C, TM, base = P.S, P.C, P.TM, P.base
import importlib
pk = "custom_components.heatpump_optimizer."
sysid = importlib.import_module(pk + "sysid"); F = importlib.import_module(pk + "config_flow"); CO = S.cm
def coord(**k): return S.make_hass_and_coord(base(**k))[1]
def t(n, f):
    try: print(n, f(), flush=True)
    except Exception as e: print(n, "EXC", repr(e)[:300], flush=True)
def guard(on):
    c = coord(peak_guard_enabled=on, house_power_entity="sensor.hp"); n = []
    real = CO.async_track_state_change_event; CO.async_track_state_change_event = lambda h, e, cb: (n.append(e), lambda: None)[1]
    try: asyncio.run(c._async_setup_peak_guard())
    finally: CO.async_track_state_change_event = real
    return n
def window(on):
    c = coord(open_window_relax_enabled=on)
    v = c._learned.vent_cusum
    try: v.tripped = True
    except AttributeError: c._learned.vent_cusum = types.SimpleNamespace(tripped=True)
    return c._floor_widening()
def sid(on):
    c = coord(system_identification_enabled=on)
    c.effective_config
    import inspect
    seen = {}
    src = inspect.signature(sysid.arm_refusal)
    return str(src), sysid.ARM_REFUSED_DISABLED, c.effective_config.system_identification_enabled
for on in (False, True):
    t(f"peak_guard {on}", lambda: guard(on)); t(f"open_window {on}", lambda: window(on)); t(f"sysid {on}", lambda: sid(on))
def combi(v):
    p = TM.ThermalParameters.from_config({**P.cur["stv_store_combi_internal_coil"]["config"], C.CONF_DHW_COMBI_TANK_TYPE: v})
    return {f: getattr(p, f) for f in p.__dataclass_fields__ if not f.startswith("_")}
a = combi("internal_coil")
for v in ("external_station", "tank_in_tank"):
    b = combi(v); t(f"dhw_combi_tank_type {v} against internal_coil changes", lambda: {k: (a[k], b[k]) for k in a if repr(a[k]) != repr(b[k])})
t("combi config keys", lambda: {k: v for k, v in P.cur["stv_store_combi_internal_coil"]["config"].items() if "combi" in k})
t("preset derives", lambda: F._derive_preset({"building_preset_enabled": True}, base()))
