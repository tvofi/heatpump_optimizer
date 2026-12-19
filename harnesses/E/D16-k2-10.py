"""V2 independent harness, D16-k2-10: `partial` entered from `idle`.

Metric (mine): seconds of step k (plan: k-1 idle, k partial, dhw_power_schedule[k] = 0) with the
switch on, the select serving hot water and the tank set-point minus a 5 K start hysteresis above
the 40 C tank (tank_demand); and seconds with the switch on and the indoor set-point != plan
optimal_setpoints[k] (stale_indoor). 1 s sampling over the whole step.
Scenarios: S1 cycle-driven switch-on (re-solve lands at k + 7 s while idle -> partial is adopted
mid-step), S2 tick-driven switch-on (plan adopted in step k-1, switch-on at the boundary by the
step tick). Each on a Modbus select (Off / Cool+DHW / Heat+DHW) and a Tuya select (null for tank).
Run: PYTHONPATH=tests/hastub python3 <this file>
"""
import os
import sys
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2rig as R  # noqa: E402


async def s1(options, mode):
    rig = R.Rig(options, mode, room=19.0)
    try:
        idle = R.make_plan(["idle"] * 4)
        await rig.cycle(R.T0 + timedelta(seconds=5), idle)
        await rig.ticks(R.T0, R.T0 + R.STEP + timedelta(seconds=6))
        plan = R.make_plan(["idle", "partial", "partial", "idle"])
        t_on = R.T0 + R.STEP + timedelta(seconds=7)
        await rig.cycle(t_on, plan)
        await rig.ticks(t_on, R.T0 + 2 * R.STEP)
        a, b = R.T0 + R.STEP, R.T0 + 2 * R.STEP
        return rig.sample(a, b, plan, R.tank_demand), rig.sample(a, b, plan, R.stale_indoor)
    finally:
        rig.close()


async def s2(options, mode):
    rig = R.Rig(options, mode, room=19.0)
    try:
        plan = R.make_plan(["idle", "partial", "partial", "idle"])
        await rig.cycle(R.T0 + timedelta(seconds=5), plan)
        await rig.ticks(R.T0 + timedelta(seconds=5), R.T0 + 2 * R.STEP)
        a, b = R.T0 + R.STEP, R.T0 + 2 * R.STEP
        return rig.sample(a, b, plan, R.tank_demand), rig.sample(a, b, plan, R.stale_indoor)
    finally:
        rig.close()


def main():
    for name, opts, mode in (("modbus", R.MODBUS, "Heat + DHW"), ("tuya", R.TUYA, "Heating")):
        for sc, fn in (("cycle", s1), ("tick", s2)):
            td, si = R.run(fn(opts, mode))
            print(f"RESULT {name}_{sc}_tank_demand_s={td}")
            print(f"RESULT {name}_{sc}_stale_indoor_s={si}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
