"""D16.M2, set-points on climate and water_heater entities, installation in degC and in Fahrenheit.
Metric: sends that are off the entity's step or range, or more than half a step from the wanted degC value.
Key: the delivered service data against the plan's configured tank set-point (50 degC) and the entity's own unit.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/units_more.py [--noconv]
Expected: 0 of 12. Baseline 9b111749. Machine: 4-core Linux container.
Hooks heatpump_optimizer.inputs:write_setpoint_c through heatpump_optimizer.pump_arbiter:apply.
Perturbation --noconv: the installation's unit read as degC at the write -> up."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D16/s1")
from rig import *  # noqa: F401,F403
from types import SimpleNamespace as NS
import logging
logging.disable(logging.CRITICAL)
c0, t0 = time.process_time(), time.thread_time(); bad = n = 0
f = lambda x: x * 9 / 5 + 32
for dom in ("water_heater", "climate"):
    for unit in ("°C", "°F"):
        for step in (0.5, 1, 5):
            conv = f if unit == "°F" else (lambda x: x)
            ent = f"{dom}.hw"
            c = coordinator("dhw-only", switch="on", extra={"dhw_setpoint_entity": ent})
            old = c.hass.config
            c.hass.config = NS(**{k: getattr(old, k) for k in dir(old) if not k.startswith("__")}); c.hass.config.units = NS(temperature_unit=unit)
            c.hass.states.set(ent, FakeState("heat", attributes={"min_temp": round(conv(30)), "max_temp": round(conv(65)), "target_temp_step": step, "temperature": round(conv(40))}))
            if "--noconv" in sys.argv:
                c.hass.config.units = NS(temperature_unit="°C")
            run(c, at(2, 1)); run(c, at(2, 2))
            sent = [(s, d.get("temperature")) for _d, s, d in c.hass.services.calls if d.get("entity_id") == ent]
            n += 1; want = conv(50)
            ok = bool(sent) and all(s == "set_temperature" and abs(v - want) <= step / 2 + 1e-6 and round(conv(30)) <= v <= round(conv(65)) for s, v in sent)
            bad += not ok; print(f"{dom} {unit} step {step}: sent {sent}, wanted {want}{'' if ok else '  VIOLATION'}")
print(f"RESULT setpoint_unit_violations={bad} of {n} cells"); footer(c0, t0)
