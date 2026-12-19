# Independent (V2) harness for D16-k2-9.
# Metric (one line): over a sweep of both steps k (plan arrays: space s>0, hot water d>=2f at index k, step k-1
#   heating, k+1 idle) with hot-water share in [5,10) min, the number of arms whose step k gets ZERO seconds with the
#   select in the hot-water mode and the switch on (replayed from calls reaching hass.services.async_call), plus the
#   summed DHW seconds. Oracle: dhw_power_schedule[k] > 0 by plain indexing (booked hot water in step k).
#   Two entry timings: passes only from the minute ticks of a cycle at t_{k-1}+5 s, and a re-solve cycle at exactly t_k.
# Also a unit probe: duty_switch._kept_minutes at now == step start for the stretched legs.
# Run from worktree root: PYTHONPATH=tests/hastub python3 <this> [--perturb eps|fromstart|both]
from __future__ import annotations
import os, sys
sys.path.insert(0, "dev/audit/rounds/round12pre/D16/k2")
import m3_rig  # HA plumbing only (real coordinator + echoing devices); metric, sweep, oracle are this file's
from m3_rig import F_KW, P_KW, PARTIAL_KW, TUYA, Install, plan, run, seconds_where, timedelta, timeline
from unittest import mock
from heatpump_optimizer import duty_switch, duty_legs

P = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
real = duty_switch._kept_minutes
def patched(legs, start, now, duty):
    if P in ("fromstart", "both"):
        if now > start and legs and legs[0][0][0] == duty:
            now = start  # judge the wanted leg from its own plan start (it is step k's first leg), not from now
    v = real(legs, start, now, duty)
    return v + 1e-6 if P in ("eps", "both") else v

K = 2
async def arm(s, d, at_boundary):
    r = plan(["partial", "partial", "both", "idle", "idle", "idle"])
    r.power_schedule[K] = s; r.dhw_power_schedule[K] = d
    assert r.dhw_power_schedule[K] > 0 and r.power_schedule[K] > 0  # ORACLE: booked both
    t_k, t_k1 = r.timestamps[K], r.timestamps[K + 1]
    ins = Install(options=TUYA, mode_state="Heating + DHW", room_set=17.0)
    ins.arm_capture()
    try:
        t0 = r.timestamps[K - 1] + timedelta(seconds=5)
        await ins.cycle(t0, r)
        if at_boundary:
            await ins.run_until(t0, t_k - timedelta(seconds=1))
            await ins.cycle(t_k, r)
            await ins.run_until(t_k - timedelta(seconds=1), t_k1 + timedelta(minutes=1))
        else:
            await ins.run_until(t0, t_k1 + timedelta(minutes=1))
    finally:
        ins.disarm()
    md = timeline(ins, "select.pump_mode", "Heating + DHW"); sw = timeline(ins, "switch.hp", "off")
    return seconds_where(lambda x: x["m"] == "DHW (Hot Water)" and x["s"] == "on", {"m": md, "s": sw}, t_k, t_k1)

async def main():
    arms = [(PARTIAL_KW, d) for d in (1.2, 1.5, 1.8, 2.0)] + [(P_KW, d) for d in (1.2, 1.8, 2.4, 3.0)]
    for at_b in (False, True):
        zero = tot = n = 0
        for s, d in arms:
            share = 15 * d / (s + d)
            if not (5 <= share < 10):
                continue
            sec = await arm(s, d, at_b)
            n += 1; zero += sec == 0; tot += sec
            print(f"# boundary={at_b} s={s:.2f} d={d:.2f} share={share:.2f} dhw_s={sec:.0f}")
        tag = "boundary" if at_b else "ticks"
        print(f"RESULT {tag}_arms={n}"); print(f"RESULT {tag}_zero_dhw_arms={zero}"); print(f"RESULT {tag}_dhw_s_total={tot:.0f}")
    # unit probe
    rule = duty_legs.LegRule("dhw", None, 10.0, 10.0, duty_legs.SPACE, False)
    legs = duty_legs.plan_legs([PARTIAL_KW, PARTIAL_KW, 1.5], [0, 0, 1.5], F_KW, rule)
    r = plan(["partial"] * 3)
    print(f"RESULT probe_legs_k={legs[2]!r} kept_at_start={duty_switch._kept_minutes(legs[2:], r.timestamps[2], r.timestamps[2], 'dhw')!r}")

with mock.patch.object(duty_switch, "_kept_minutes", patched):
    print(f"# perturb={P}")
    run(main())
