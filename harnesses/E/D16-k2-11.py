"""V2 independent harness, D16-k2-11: `idle` entered by a re-solve minutes after `partial`
switched the supply on, while the minimum run holds the switch on.

Metric (mine): seconds of the re-solved step (oracle: the RE-SOLVED plan's power_schedule[k] = 0
and dhw_power_schedule[k] = 0) with the switch on, the select serving hot water and the tank
set-point minus a 5 K start hysteresis above the 40 C tank (tank_demand), 1 s sampled from the
re-solve to the end of step k. Also: the switch's on-time and the max tank set-point written
while the idle step held the switch on.
Plan: partial in steps 0..3; the cycle at T0 + 5 s switches on; a re-solve at T0 + RESOLVE_S
books step 0..3 idle. Modbus select (Off / Cool+DHW / Heat+DHW) and Tuya (null).
Run: PYTHONPATH=tests/hastub python3 <this file> [--resolve-s N]
"""
import os
import sys
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2rig as R  # noqa: E402

RESOLVE_S = int(sys.argv[sys.argv.index("--resolve-s") + 1]) if "--resolve-s" in sys.argv else 180


async def case(options, mode):
    rig = R.Rig(options, mode, room=19.0)
    try:
        p1 = R.make_plan(["partial"] * 4)
        await rig.cycle(R.T0 + timedelta(seconds=5), p1)
        t_rs = R.T0 + timedelta(seconds=RESOLVE_S)
        await rig.ticks(R.T0 + timedelta(seconds=5), t_rs - timedelta(seconds=1))
        p2 = R.make_plan(["idle"] * 4)
        await rig.cycle(t_rs, p2)
        end = R.T0 + R.STEP
        await rig.ticks(t_rs, end)
        td = rig.sample(t_rs, end, p2, R.tank_demand)
        on_s = rig.sample(R.T0, end, p2, lambda k, r, p: r["switch.hp"] == "on")
        sp_in_idle = [float(v) for t, v in rig.hist["number.dhw_set"] if t >= t_rs]
        gate = [float(v) for t, v in rig.hist["number.dhw_set"] if t < t_rs]
        return td, on_s, (max(sp_in_idle) if sp_in_idle else None), gate[-1]
    finally:
        rig.close()


def main():
    for name, opts, mode in (("modbus", R.MODBUS, "Heat + DHW"), ("tuya", R.TUYA, "Heating")):
        td, on_s, sp, gate = R.run(case(opts, mode))
        print(f"RESULT {name}_tank_demand_s={td} (resolve at {RESOLVE_S} s)")
        print(f"RESULT {name}_switch_on_s={on_s}")
        print(f"RESULT {name}_dhw_set_before_resolve={gate} max_written_after_resolve={sp}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")


if __name__ == "__main__":
    main()
