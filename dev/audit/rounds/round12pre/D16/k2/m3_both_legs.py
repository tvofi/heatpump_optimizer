# D16 M3 "Timing and order", state `both`: hot water asked first, then the house, inside the one step.
#
# Metric (one line): seconds inside step k = [timestamps[k], timestamps[k+1]) during which the mode
#   select reads the hot-water-only mode, replayed from what reached hass.services.async_call, for a
#   step k the plan books both (space (f+P)/2, hot water >= 2f) entered from a heating step (k-1 partial).
# Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m3_both_legs.py [--perturb tolerance|legs-off]
# Expected: unperturbed RESULT heat_to_both_dhw_s=0 s (hot water never asked in a step that books it);
#           --perturb tolerance (duty_switch._kept_leg's `_kept_minutes(...) < need` read as `< need - 1.0`,
#             one tick): heat_to_both_dhw_s=600 s, heat_to_both_row_holds=1; --perturb legs-off (config mode_leg_dhw_min_minutes=0, minimum
#             hot-water leg off): heat_to_both_dhw_s>0.
#           Null controls (unperturbed): idle_to_both_dhw_s>0 (no heating leg in force), and
#             heat_to_both_long_dhw_s>0 (hot-water share 10.7 min, above the 10 min minimum, P=4.5 kW; its
#             4.3 min house share is under duty_legs.SPLIT_MIN_MINUTES, so the step is whole hot water by design).
# Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: any (seconds of a replayed simulated
#   clock; contention-immune).
# Count key: the select's reading replayed from the select_option calls that reached
#   hass.services.async_call (device echoes the option), on a Tuya select offering Heating and
#   DHW (Hot Water). Instrumented symbols: pump_arbiter._share -> duty_switch.served_leg / _kept_leg /
#   _kept_minutes, driven through the real coordinator's minute ticks (pump_arbiter.apply, supply_tick).
# Oracle: k=2 fixed by the harness; dhw_power_schedule[k] and power_schedule[k] read by plain indexing:
#   both > 0 means the D16 `both` row, "hot water asked first, then the house, inside the one step".
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import contextlib
import sys
import time
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m3_rig  # noqa: E402
from m3_rig import (F_KW, PARTIAL_KW, T0, TUYA, Install, fmt, footer, plan, reading_at, run,  # noqa: E402
                    seconds_where, timedelta, timeline)

from heatpump_optimizer import duty_switch  # noqa: E402

K = 2


async def arm(prev: str, space_k: float, dhw_k: float, extra: dict | None, verbose: bool, label: str):
    states = [prev, prev, "both", "idle", "idle", "idle", "idle", "idle"]
    result = plan(states)
    result.power_schedule[K] = space_k
    result.dhw_power_schedule[K] = dhw_k
    # ORACLE, plain indexing
    t_k, t_k1 = result.timestamps[K], result.timestamps[K + 1]
    books_both = result.power_schedule[K] >= 2 * F_KW and result.dhw_power_schedule[K] >= 2 * F_KW
    assert books_both
    ins = Install(options=TUYA, mode_state="Heating + DHW", room_set=17.0, extra=extra)
    ins.arm_capture()
    try:
        t_cycle = result.timestamps[K - 1] + timedelta(seconds=5)
        await ins.cycle(t_cycle, result)
        await ins.run_until(t_cycle, t_k1 + timedelta(minutes=1))
    finally:
        ins.disarm()
    md = timeline(ins, "select.pump_mode", "Heating + DHW")
    sw = timeline(ins, "switch.hp", "off")
    dhw_s = seconds_where(lambda r: r["m"] == "DHW (Hot Water)" and r["s"] == "on", {"m": md, "s": sw}, t_k, t_k1)
    heat_s = seconds_where(lambda r: r["m"] == "Heating" and r["s"] == "on", {"m": md, "s": sw}, t_k, t_k1)
    first_dhw = next((t for t, v in md if t >= t_k and v == "DHW (Hot Water)"), None)
    first_heat_after = next((t for t, v in md if first_dhw and t > first_dhw and v == "Heating"), None)
    order_ok = first_dhw is not None and first_heat_after is not None and first_heat_after < t_k1
    print(f"# {label}: space[k]={space_k:.2f} dhw[k]={dhw_k:.2f} share={15 * dhw_k / (space_k + dhw_k):.1f} min; "
          f"DHW-mode s={dhw_s:.0f} Heating s={heat_s:.0f}; hot water first then house in step k: {order_ok}")
    if verbose:
        for w in ins.writes(t_k, t_k1):
            print("#    " + fmt(w))
    return dhw_s, heat_s, order_ok


async def main(args):
    extra = {"mode_leg_dhw_min_minutes": 0} if args.perturb == "legs-off" else None
    dhw_s, heat_s, ok = await arm("partial", PARTIAL_KW, 2.5 * F_KW, extra, args.verbose, "heating -> both")
    print(f"RESULT heat_to_both_dhw_s={dhw_s:.0f} s")
    print(f"RESULT heat_to_both_heating_s={heat_s:.0f} s")
    print(f"RESULT heat_to_both_row_holds={int(ok)} bool")
    d2, _h2, ok2 = await arm("idle", PARTIAL_KW, 2.5 * F_KW, extra, args.verbose, "null: idle -> both")
    print(f"RESULT idle_to_both_dhw_s={d2:.0f} s")
    print(f"RESULT idle_to_both_row_holds={int(ok2)} bool")
    big = dict(extra or {}, heat_pump_max_power=4.5)
    d3, _h3, ok3 = await arm("partial", 2 * F_KW, 3.0, big, args.verbose, "null: heating -> both, share above 10 min")
    print(f"RESULT heat_to_both_long_dhw_s={d3:.0f} s")
    print(f"RESULT heat_to_both_long_row_holds={int(ok3)} bool")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=("tolerance", "legs-off"), default=None)
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    c0, t0 = time.process_time(), time.thread_time()
    print(f"# perturb={a.perturb}")
    ctx = contextlib.nullcontext()
    if a.perturb == "tolerance":
        real = duty_switch._kept_minutes
        # one-line edit in duty_switch._kept_leg: `_kept_minutes(...) < need` given one tick's tolerance
        # (`< need - 1.0`): the R1-lengthened leg is 9.999999999999998 min at the step start against a 10 min
        # minimum, and every pass runs after the step start, so the untolerated test never enters it
        ctx = mock.patch.object(duty_switch, "_kept_minutes",
                                lambda legs, start, now, duty: real(legs, start, now, duty) + 1.0)
    with ctx:
        run(main(a))
    footer(c0, t0)
