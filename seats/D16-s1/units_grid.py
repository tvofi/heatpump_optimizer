"""D16.M2, entity domains and units: number (degC and Fahrenheit) and climate (degC) set-points, steps 0.1 to 5, and the return from
a cooling mode on an install with no cooling circuit. Metric: violations of the state rows, off-range or off-step sends.
Key: the delivered value converted to degC by this script. Run:
PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/units_grid.py
Expected: 0 violations. Baseline 9b111749. Machine: 4-core Linux container.
Hooks heatpump_optimizer.inputs:write_setpoint through pump_arbiter:apply, heatpump_optimizer.pump_mode:write_mode through
coordinator:_apply_action. Perturbation: --raw, on_entity_grid returning its input + 0.03 -> up."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D16/s1")
from rig import *  # noqa: F401,F403
from heatpump_optimizer import inputs
if "--raw" in sys.argv:
    _g = inputs.on_entity_grid
    inputs.on_entity_grid = lambda h, e, v: _g(h, e, v) + 0.03
c0, t0 = time.process_time(), time.thread_time()
bad = n = 0
c2f = lambda v: v * 9 / 5 + 32
f2c = lambda v: (v - 32) * 5 / 9


def sent_to(c, ent):
    out = None
    for _d, _s, data in c.hass.services.calls:
        if data.get("entity_id") == ent:
            out = data.get("temperature", data.get("value", out))
    return out


for dom in ("number", "climate"):
    for fahr in (False, True):
        for step in (0.1, 0.5, 1, 2, 5):
            for st in ("idle", "partial", "full", "dhw-only"):
                for unit in ("indoor", "flow"):
                    if unit == "indoor" and step == 5:
                        continue  # no 5-degree step can hold a room target: no oracle
                    c = coordinator(st, options=MODBUS, mode="Heat + DHW", unit=unit, switch="on", space=f"{dom}.sp")
                    lo, hi = (10, 30) if unit == "indoor" else (20, 60)
                    if fahr:
                        lo, hi = c2f(lo), c2f(hi)
                    U = "°F" if fahr else "°C"
                    now = c2f(20) if fahr else 20
                    a = {"min": lo, "max": hi, "step": step} if dom == "number" else {"min_temp": lo, "max_temp": hi, "target_temp_step": step, "temperature": now, "temperature_unit": U}
                    c.hass.states.set(f"{dom}.sp", FakeState(str(now) if dom == "number" else "heat", attributes=a, unit=U))
                    if dom == "climate" and fahr:
                        continue  # a climate entity follows Home Assistant's own unit, which this stub fixes at degC
                    run(c, at(2))
                    v = sent_to(c, f"{dom}.sp"); n += 1
                    why = []
                    if v is None:
                        why.append("not sent")
                    else:
                        if not lo - 1e-6 <= v <= hi + 1e-6 or abs(v / step - round(v / step)) > 1e-4:
                            why.append("off range or step")
                        deg = f2c(v) if fahr else v
                        half = step * (5 / 9 if fahr else 1) / 2 + 1e-6
                        plan_c = c._optimization_result.optimal_setpoints[2]
                        if unit == "indoor" and st != "dhw-only" and abs(deg - plan_c) > half:
                            why.append(f"{deg:.2f} not plan {plan_c}")
                        if unit == "flow" and st in ("partial", "full") and deg <= 25.0:
                            why.append("at the gate")
                        if unit == "flow" and st in ("idle", "dhw-only") and deg > 25.0 + 1e-6:
                            why.append("above the gate")
                    if why:
                        bad += 1
                        print("VIOLATION", dom, U, step, st, unit, v, why)
print(f"RESULT grid_violations={bad} of {n} cells")
# cooling left on: heat is asked of an install with no cooling circuit
k = m = 0
for opts, cool, want in ((TUYA, "Cooling", "Heating"), (TUYA, "Cooling + DHW", "Heating + DHW"), (MODBUS, "Cool + DHW", "Heat + DHW")):
    for declared in (True, False):
        c = coordinator("partial", options=opts, mode=cool, switch="off", outdoor=8, plan_obj=plan("partial", steps=2), extra={"no_cooling_circuit": declared})
        dt_util.freeze(at(2))
        async def go():
            await c._update_current_state(); await c._apply_action()
        asyncio.run(go())
        modes = [x[2]["option"] for x in c.hass.services.calls if x[1] == "select_option"]
        ok = (modes[:1] == [want]) if declared else not modes
        m += 1; k += not ok
        print("cooling", cool, "declared", declared, "wrote", modes, "ok" if ok else "VIOLATION")
print(f"RESULT cooling_return_violations={k} of {m} cells")
footer(c0, t0)
