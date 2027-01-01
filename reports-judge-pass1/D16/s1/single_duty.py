"""D16-s1-02. Metric: on a mode select offering Heating and DHW but no combined option, minutes in 3 h the pump
stays in hot-water-only after the arbiter let go (plan ended; cold lease lapsed), and disinfection held in Heating.
Key: the delivered select option, read by its words. Run:
PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1/single_duty.py
Expected: exact counts in REPORT.md. Baseline 9b111749. Machine: 4-core Linux container.
Hooks heatpump_optimizer.pump_arbiter:_mode_for through pump_arbiter:apply. Perturbation: _mode_for falls back to
Heating for the baseline -> to_zero. Null control: the same runs with Heating + DHW offered."""
import sys; sys.path.insert(0, "dev/audit/rounds/round13/D16/s1")
from rig import *  # noqa: F401,F403
from unittest import mock
from heatpump_optimizer import pump_mode
c0, t0 = time.process_time(), time.thread_time()
real = pump_arbiter._mode_for


def fallback(inp, duty):
    out = real(inp, duty)
    state = pump_arbiter._slot_state(inp, "mode")
    return pump_mode.MODE_HEAT if out is None and duty is None and pump_mode.option_for(state, pump_mode.MODE_HEAT) else out


def all_dhw():
    p = plan("idle")
    p.power_schedule, p.dhw_power_schedule = [0.0] * N, [2.0] * N
    return p


def barred(opts, case):
    p = all_dhw()
    c = coordinator("dhw-only", options=opts, mode="Heating", unit="flow", plan_obj=p, room=15.0)
    if case == "lease":
        c.hass.states.get("sensor.outdoor").state = "-15"
        lo, hi = 35, 120       # past the 30 min cold lease, inside the plan
    elif case == "stale":
        lo, hi = 20, 200
    else:
        lo, hi = 120, 300      # past the plan's last step
    out = 0
    for m in range(0, hi, 5):
        if case == "stale" and m == lo:
            c._plan_is_stale = lambda *a, **k: True
        w = run(c, T0 + timedelta(minutes=m)); settle(c, w)
        out += 5 * (m >= lo and not allowed(readings(c)[0])[0])
    return out, hi - lo


def cycle(opts):
    c = coordinator("partial", options=opts, mode="Heating", unit="flow")
    c._legionella.disinfect.memo = True
    w = run(c, at(2)); settle(c, w)
    return int(not allowed(readings(c)[0])[1])


for case in ("ended", "stale", "lease"):
    v, of = barred(SPLIT, case)
    print(f"RESULT house_barred_{case}={v} min of {of}")
    print(f"RESULT null_combined_{case}={barred(TUYA, case)[0]} min")
    with mock.patch.object(pump_arbiter, "_mode_for", fallback):
        print(f"RESULT perturbed_{case}={barred(SPLIT, case)[0]} min")
print(f"RESULT disinfection_in_heating_only={cycle(SPLIT)} count")
print(f"RESULT null_disinfection_combined={cycle(TUYA)} count")
footer(c0, t0)
