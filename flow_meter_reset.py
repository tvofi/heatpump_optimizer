"""Reviewer's harness: does adding or removing the house circuit flow sensor ALONE restart the radiator learner? Save, change one slot, load, on the
delivered coordinator. Run from the tree's root, PYTHONPATH=tests:tests/hastub, this folder on the path. Null: the same slots; the pump's power meter added."""
import os, sys, asyncio, copy
sys.path[:0] = ["tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import frost_floor as f
T = {"house_supply_temp_entity": "sensor.hs", "house_return_temp_entity": "sensor.hr"}; F = {"house_flow_meter_entity": "sensor.flow"}
def reload_(a, b):
    h = f.Home(30, **a); L = h.co._learned
    for _ in range(3): h.read(); h.t += f.timedelta(minutes=30)
    e = L.emitter_learner; e.ensure_specs(h.co._ctx._thermal_params); e.scales = e.scales * 0 + 1.3; e.count = 40
    p = copy.deepcopy(L.payload()); L2 = f.Home(30, **b).co._learned
    async def load(): return p
    L2.store.async_load = load; asyncio.run(L2.async_load())
    n = L2.emitter_learner
    return f"stored on {e.count} samples, loaded on {n.count}"
for n, a, b in (("null, nothing changed", {**T, **F}, {**T, **F}), ("flow sensor added", T, {**T, **F}), ("flow sensor removed", {**T, **F}, T),
                ("null, pump power meter added", {**T, "heat_pump_power_entity": None}, T)):
    print(f"{n}: {reload_(a, b)}")
