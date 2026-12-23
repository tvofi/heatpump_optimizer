"""Executed (not source-read) arms for five sentences. PYTHONPATH=tests/hastub:tests:custom_components, from a tree root."""
import asyncio, inspect, types
from unittest import mock
import numpy as np
from harness import FakeHass, FakeEntry
from heatpump_optimizer import optimizer as op, draw_range as dr, coordinator as cm, config_flow as cf
n = 40
def reasons(hlf, surplus):
    p = np.full(n, 2.0); p[2] = 2.0
    return op.classify_space_steps(np.full(n, 2.0), np.linspace(1, 3, n), np.full(n, 22.0), np.full(n, 17.0), hlf, surplus, n)
h = np.ones(n); h[20] = 1.3
r = reasons(h, None)
print("state_preheat_weather", "FALSE" if r[20] == op.REASON_PREHEAT_WEATHER else "TRUE", f"step 20 (only its own wind/rain factor 1.3, flat afterwards) -> {r[20]!r}")
sur = np.zeros(n); sur[20] = 0.001
r = reasons(np.ones(n), sur)
print("state_solar_surplus", "FALSE" if r[20] == op.REASON_SOLAR_SURPLUS else "TRUE", f"2 kW step, 0.001 kW surplus -> {r[20]!r}")
draw = dr.DrawRange()
with mock.patch.object(dr.DrawRange, "learned_max_kw", lambda self, s: 8.0):
    b = dr.solve_band(draw, types.SimpleNamespace(max_electrical_power=5.0, min_electrical_power=1.0), types.SimpleNamespace(plan_writes_power=lambda: False), 0.0)
print("state_not_below_configured", "FALSE" if "not_below_configured" in repr(b) else "TRUE", f"learned 8 kW vs configured 5 kW -> max_kw={b.max_kw} reason={b.reason}")
async def worker():
    hass = FakeHass(); calls = []; solved = []
    async def ex(f, *a): solved.append(1); return "plan"
    hass.async_add_executor_job = ex
    async def boom(*a, **k): raise cm.ProcessWorkerUnavailable("no worker")
    out = []
    params_ = list(inspect.signature(cm._await_optimize).parameters)
    with mock.patch.object(cm, "_note_worker_fallback", lambda *a: None), mock.patch.object(cm.solve_gate, "worker_stopping", lambda h: False), mock.patch.object(cm, "_await_process", boom):
        for i in range(5):
            try:
                kw = {"hass": hass, "optimizer": None, "inputs": None, "entry_id": "e"}
                await cm._await_optimize(*[kw.get(p) for p in params_]); out.append("solved in process")
            except Exception as e:
                out.append(type(e).__name__ + ":" + str(getattr(e, "translation_key", e))[:50])
    return out
src = inspect.getsource(cm._await_optimize)
o = asyncio.run(worker())
print("worker_each_time", "FALSE" if any("unusable" in x for x in o) else "TRUE", f"5 consecutive cycles with a dead worker: {o}")
f = cf.HeatPumpOptimizerOptionsFlow.__new__(cf.HeatPumpOptimizerOptionsFlow)
f.hass = FakeHass(); f._prefill = None; f._prefill_offer = None
e = FakeEntry(data={"tibber_token": "x"})
seen = {}
def cand(prefix): seen["prefix"] = prefix; return {}
with mock.patch.object(cf.HeatPumpOptimizerOptionsFlow, "_entry", property(lambda s: e), create=True), mock.patch.object(cf.modbus_prefill, "candidates", cand):
    try:
        res = asyncio.run(f.async_step_modbus_prefill({}))
        print("prefill_empty_device_in_options", "FALSE" if seen.get("prefix") and res.get("step_id") == "modbus_prefill" else "TRUE", f"options page, empty device: prefix route run with {seen.get('prefix')!r}, step_id={res.get('step_id')!r} errors={res.get('errors')}")
    except Exception as ex:
        print("prefill_empty_device_in_options ERR", repr(ex))
g = cf.HeatPumpOptimizerOptionsFlow.__new__(cf.HeatPumpOptimizerOptionsFlow)
g.hass = FakeHass(); g._prefill = ("hp", ("dhw_windows",), {}); g._prefill_offer = None
e2 = FakeEntry(data={"tibber_token": "x", "dhw_enabled": False})
saved = {}
def upd(entry, **kw): saved.update(kw.get("options") or {})
g.hass.config_entries.async_update_entry = upd
with mock.patch.object(cf.HeatPumpOptimizerOptionsFlow, "_entry", property(lambda s: e2), create=True), \
     mock.patch.object(cf.HeatPumpOptimizerOptionsFlow, "config_entry", property(lambda s: e2), create=True):
    try:
        res = asyncio.run(g.async_step_modbus_prefill({"dhw_windows": "06:00-08:00"}))
        data = {**e2.data, **e2.options, **saved, **(res.get("data") or {})}
        from heatpump_optimizer import thermal_model as tm
        print("storing_window_turns_on_dhw", "FALSE" if data.get("dhw_windows") and not tm.dhw_enabled_from_config(data) else "TRUE",
              f"prefill save of a window over dhw_enabled=False: result={res.get('type')} dhw_enabled after={data.get('dhw_enabled')}")
    except Exception as ex:
        import traceback; print("storing_window_turns_on_dhw ERR", repr(ex), traceback.format_exc()[-400:])
from heatpump_optimizer import sensor as sm, binary_sensor as bs
c = cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"}))
c.data = {"predictive_info": {"power_cap_breach_c": 7.77}, "power_cap_breach_c": 7.77}
read, hit = 0, []
for m in (sm, bs):
    for name, cls in inspect.getmembers(m, inspect.isclass):
        for attr in ("extra_state_attributes", "native_value", "is_on"):
            if cls.__module__ != m.__name__: continue
            try:
                o = object.__new__(cls); o.coordinator = c; v = getattr(o, attr); read += 1
            except Exception: continue
            if "7.77" in repr(v): hit.append(name)
r = op.classify_space_steps(np.full(12, 1.5), np.ones(12), np.full(12, 15.0), np.full(12, 19.0), np.ones(12), None, 12, caps=np.full(12, 1.5))
print("cap_breach_on_sensors", "FALSE" if not hit else "TRUE", f"{read} entity reads, {len(hit)} carry the breach; a capped step 4 K under the floor reads reason {r[0]!r}")
