# D16 M3 "Timing and order", cell (c) (owner ref 3512): `idle` entered by a re-solve minutes after
# `partial` switched the supply on. The minimum run must be held across the re-solve; what does the
# arbiter write while the switch is held on and the plan says idle?
#
# Metric (one line): run_s = seconds from the switch-on to the switch-off that reached
#   hass.services.async_call (minimum run held iff >= supply_hold.MIN_RUN = 600 s); tank_asked_s =
#   seconds inside the re-solved idle step during which the switch reads on, the select reads a mode
#   serving hot water and the hot-water set-point reads above the tank (40 C); held_mode_writes = mode
#   writes between the re-solve and the switch-off.
# Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m3_minrun_resolve.py [--perturb no-min-run]
# Expected: unperturbed RESULT modbus_run_s=600 s, tuya_run_s=600 s (minimum run held: non-finding);
#           modbus_tank_asked_s=325 s (the idle row's configured hot-water set-point written while the
#           minimum run holds the pump on in Heat + DHW); tuya_tank_asked_s=0 s (null control: Heating
#           holds the tank off); held_mode_writes=0 in both arms;
#           --perturb no-min-run (supply_hold.MIN_RUN = 0): modbus_run_s=275 s, modbus_tank_asked_s=0 s.
# Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: any (simulated clock; contention-immune).
# Count key: entity readings replayed from the (domain, service, data) calls that reached
#   hass.services.async_call (each device echoes its write). Instrumented symbols: supply_hold.hold_supply
#   (via coordinator._write_supply / supply_hold.gated), pump_arbiter.supply_tick / _supply_half (the
#   held write's retry), pump_arbiter.apply / desired (the idle row while the switch reads on).
# Oracle: the step index k=1 is fixed by the harness; plan B's power_schedule[k] == dhw_power_schedule[k]
#   == 0 by plain indexing is the D16 `idle` row: "no mode written, no circuit asked to start".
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
from m3_rig import (DHW_CONF_C, MODBUS, TANK_C, TUYA, Install, fmt, footer, plan,  # noqa: E402
                    run, seconds_where, timedelta, timeline)

from heatpump_optimizer import supply_hold  # noqa: E402

K = 1
HOT_MODES = {"Heat + DHW", "Cool + DHW", "DHW (Hot Water)", "Heating + DHW"}


async def arm(options, verbose: bool, label: str):
    a = plan(["idle", "partial", "partial", "idle", "idle", "idle", "idle", "idle"])
    b = plan(["idle"] * 8)
    # ORACLE: plain indexing at k of the re-solved plan
    t_k, t_k1 = b.timestamps[K], b.timestamps[K + 1]
    assert b.power_schedule[K] == 0 and b.dhw_power_schedule[K] == 0 and a.power_schedule[K] > 0
    mode0 = "Heat + DHW" if options is MODBUS else "Heating + DHW"
    ins = Install(options=options, mode_state=mode0, room_set=17.0)
    ins.arm_capture()
    t_r = t_k + timedelta(minutes=4, seconds=40)
    try:
        t_c = a.timestamps[0] + timedelta(seconds=5)
        await ins.cycle(t_c, a)
        await ins.run_until(t_c, t_r - timedelta(seconds=1))
        await ins.cycle(t_r, b)          # the re-solve: step k is idle now
        await ins.run_until(t_r, t_k1 + timedelta(minutes=5))
    finally:
        ins.disarm()
    sw = timeline(ins, "switch.hp", "off")
    md = timeline(ins, "select.pump_mode", mode0)
    dh = timeline(ins, "number.dhw_set", DHW_CONF_C)
    on_at = next((t for t, v in sw if t >= t_k and v == "on"), None)
    off_at = next((t for t, v in sw if on_at and t > on_at and v == "off"), None)
    run_s = (off_at - on_at).total_seconds() if on_at and off_at else -1
    asked = seconds_where(lambda r: r["s"] == "on" and r["m"] in HOT_MODES and r["d"] > TANK_C,
                          {"s": sw, "m": md, "d": dh}, t_r, t_k1)
    held_modes = [w for w in ins.writes(t_r, off_at or t_k1) if w[1] == "select"]
    print(f"# {label}: on {on_at and on_at.strftime('%H:%M:%S')}, re-solve {t_r.strftime('%H:%M:%S')}, "
          f"off {off_at and off_at.strftime('%H:%M:%S')}; run {run_s:.0f} s; tank asked in idle step {asked:.0f} s; "
          f"mode writes while held {len(held_modes)}")
    if verbose:
        for w in ins.writes(t_k, t_k1):
            print("#    " + fmt(w))
    return run_s, asked, len(held_modes)


async def main(args):
    for name, options in (("modbus", MODBUS), ("tuya", TUYA)):
        run_s, asked, modes = await arm(options, args.verbose, name)
        print(f"RESULT {name}_run_s={run_s:.0f} s")
        print(f"RESULT {name}_tank_asked_s={asked:.0f} s")
        print(f"RESULT {name}_held_mode_writes={modes} count")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=("no-min-run",), default=None)
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    c0, t0 = time.process_time(), time.thread_time()
    print(f"# perturb={a.perturb}")
    ctx = mock.patch.object(supply_hold, "MIN_RUN", timedelta(0)) if a.perturb == "no-min-run" else contextlib.nullcontext()
    with ctx:
        run(main(a))
    footer(c0, t0)
