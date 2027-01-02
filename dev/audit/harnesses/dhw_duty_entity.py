#!/usr/bin/env python3
"""#4243 / #4258: does the duty ledger's hot-water evidence read the actual-duty role?

    PYTHONPATH=tests:tests/hastub:custom_components python3 dev/audit/harnesses/dhw_duty_entity.py

The domain probe of the class-open fix review of ddaa547f28 (probe/rev-4258-caa91ca6,
``ev/duty_entity_probe.py``, sha1 f7ceecfdd9761a06c59cdec7083b5cf324bf2e01), landed by
the repair (fixer.md steps 8 and 18), its logic unchanged. It drives
``pump_arbiter._observe`` over one planned hot-water step as ``tests/block_duty.py``
``_dhw_evidence``'s ``step()`` does (a number DHW set-point, the tank read at the open
only, the meter at 2.0 kW), adds an actual-duty sensor (``heat_pump_duty_entity``,
#4223) reading ``hot_water`` or ``heating`` or none, and prints the closed row's
``actual``, ``verdict`` and ``dhw_min`` under a readback ``DHW (Hot Water)`` select,
an ``assumed_state`` one and a ``Heating`` one.

  control      the two ``RESULT reader`` lines: ``read_duty`` maps the sensor
               (``hot_water`` -> dhw, ``heating`` -> space) at every tree.
  ddaa547f28   the row ignores the sensor: the three duty values print the same
               line under each select (readback DHW ``delivered``, assumed
               ``unknown``, Heating ``space-instead``).
  the fix      duty ``hot_water`` closes ``dhw delivered dhw_min=15`` and duty
               ``heating`` ``space space-instead dhw_min=0`` under every select;
               the ``duty_entity=None`` lines print as at ddaa547f28, the assumed
               select's verdict now spelled ``unmeasured`` (the null control).
"""
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
sys.argv = ["x"]
import block_duty as bd
from harness import FakeHass, FakeState
from heatpump_optimizer import pump_arbiter as arb, pump_mode, pump_signals
from heatpump_optimizer.thermal_model import ThermalParameters

t0 = datetime(2026, 12, 5, 10, 0, tzinfo=timezone.utc)
params = ThermalParameters()

def states_config(planned, select, assumed, duty_state):
    states = {"number.dhw": FakeState("50", attributes={"min": 30, "max": 70, "step": 1})}
    config = {"pump_duty_mode": "observe", "dhw_setpoint_entity": "number.dhw"}
    if select is not None:
        states["select.mode"] = FakeState(select, attributes={"options": list(pump_mode.MODES),
                                                              **({"assumed_state": True} if assumed else {})})
        config["heat_pump_mode_entity"] = "select.mode"
    if duty_state is not None:
        _n = datetime.now(timezone.utc); states["sensor.duty"] = FakeState(duty_state, last_updated=_n, last_reported=_n)
        config["heat_pump_duty_entity"] = "sensor.duty"
    return states, config

def step(planned="dhw", select="DHW (Hot Water)", assumed=False, duty_state=None, tank=(40.0, None), kw=2.0):
    states, config = states_config(planned, select, assumed, duty_state)
    held = arb.ArbiterState()
    for minute in (0, 1, 5, 10, 14, 15):
        snap = replace(bd._snap(config=config), hass=FakeHass(states), measured_power_kw=kw,
                       thermal=SimpleNamespace(params=params),
                       state=SimpleNamespace(dhw_temperature=tank[1] if minute == 15 else tank[0]))
        arb._observe(held, snap, planned if minute < 15 else None, t0 + timedelta(minutes=minute))
    r = held.log[-1]
    return r["actual"], r["verdict"], r.get("dhw_min")

# control: the duty sensor itself reads, through the production reader the arbiter's _share uses
for d in ("hot_water", "heating"):
    s, c = states_config("dhw", None, False, d)
    rd = arb._reader(FakeHass(s), c)
    print(f"RESULT reader duty_state={d} read_duty={pump_signals.read_duty(rd)[0]}")
for select, assumed in (("DHW (Hot Water)", False), ("DHW (Hot Water)", True), ("Heating", False)):
    for duty in (None, "hot_water", "heating"):
        a, v, m = step(select=select, assumed=assumed, duty_state=duty)
        print(f"RESULT planned=dhw select={select.replace(' ', '_')} assumed={assumed} duty_entity={duty} "
              f"tank=one_end actual={a} verdict={v} dhw_min={m}")
