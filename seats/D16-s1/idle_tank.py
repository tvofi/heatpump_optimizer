"""D16-s1-01. Metric: minutes of plan-idle steps on which the pump's own tank thermostat is asked to charge
(mode serves hot water and the written tank set-point is above the tank reading), over a 2 h plan.
Key: the delivered number.dhw value and select mode against the plan arrays (both schedules 0 at that step).
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/idle_tank.py
Expected: exact counts in REPORT.md. Baseline 9b111749. Machine: 4-core Linux container.
Hooks heatpump_optimizer.pump_arbiter:_idle_row through pump_arbiter:apply on the real coordinator.
Perturbation: _idle_row's gate made independent of a configured switch -> to_zero. Null controls: a switch that
reads on; a tank at the set-point."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D16/s1")
from rig import *  # noqa: F401,F403
from unittest import mock
from dataclasses import replace
from heatpump_optimizer import pump_mode
c0, t0 = time.process_time(), time.thread_time()
SEQ = ["idle", "partial", "idle", "idle", "dhw-only", "idle", "idle", "idle"]


def the_plan():
    p = plan("idle")
    p.power_schedule = [KW[s][0] for s in SEQ]
    p.dhw_power_schedule = [KW[s][1] for s in SEQ]
    p.optimal_setpoints = [21.5 if KW[s][0] else 20.0 for s in SEQ]
    return p


def minutes(tr, switch, tank, unit="flow"):
    opts, mode = {"tuya": (TUYA, "Heating + DHW"), "modbus": (MODBUS, "Heat + DHW")}[tr]
    c = coordinator("idle", options=opts, mode=mode, unit=unit, switch=switch, tank=tank, plan_obj=the_plan())
    asked = opened = 0
    before = False
    for m in range(0, 120, 5):
        w = run(c, T0 + timedelta(minutes=m)); settle(c, w)
        md, d, _s = readings(c)
        ask = allowed(md)[1] and d > tank
        if SEQ[m // 15] == "idle":
            asked += 5 * ask
            opened += ask and not before and SEQ[m // 15 - 1 if m >= 15 else 0] == "partial"
        before = ask
    return asked, opened


real = pump_arbiter._idle_row


def gated(coord, inp, now, row):
    row = real(coord, inp, now, row)
    reading = pump_mode.capability(getattr(pump_arbiter._slot_state(inp, "mode"), "state", None))
    if pump_arbiter.supply_on(inp) is None and reading.known and reading.dhw:
        row = replace(row, dhw_setpoint=pump_arbiter._bounded(inp, "dhw_setpoint", pump_arbiter._dhw_gate_c(inp), rounding="down"))
    return row


idle_min = 15 * SEQ.count("idle")
for tr in ("tuya", "modbus"):
    for unit in ("flow", "indoor"):
        a, o = minutes(tr, None, 45.0, unit)
        print(f"RESULT idle_asked_{tr}_{unit}={a} min of {idle_min}")
        print(f"RESULT idle_opened_charge_after_heat_{tr}_{unit}={o} count")
        print(f"RESULT null_switch_on_{tr}_{unit}={minutes(tr, 'on', 45.0, unit)[0]} min")
        print(f"RESULT null_tank_at_setpoint_{tr}_{unit}={minutes(tr, None, 50.0, unit)[0]} min")
        with mock.patch.object(pump_arbiter, "_idle_row", gated):
            print(f"RESULT perturbed_{tr}_{unit}={minutes(tr, None, 45.0, unit)[0]} min")
footer(c0, t0)
