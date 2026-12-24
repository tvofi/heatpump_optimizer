# D16 M3 "Timing and order", cell (b) (owner ref 3530): `partial` entered from `idle`, the switch off
# through the idle step and switched on for step k. Mode before supply; which set-points the pump runs on
# between the switch-on and the next arbitration pass.
#
# Metric (one line): seconds inside step k during which the power switch reads on while the mode select
#   reads a mode serving hot water and the hot-water set-point reads above the tank (40 C), i.e. the tank
#   is asked to charge in a step whose dhw_power_schedule[k] is 0 (`tank_asked_s`), replayed from the
#   calls that reached hass.services.async_call; also the seconds from the switch-on until every row
#   set-point reads its step-k value (`setpoint_lag_s`).
# Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m3_switch_on_order.py [--perturb lead-row]
# Expected: unperturbed RESULT modbus_tick_tank_asked_s=60 s, modbus_tick_setpoint_lag_s=60 s,
#           modbus_cycle_tank_asked_s=25 s (a re-solve's switch-on waits for the arbitration tick's phase),
#           tuya_tick_tank_asked_s=0 s (null control: the hot-water-free mode is written ahead of the switch,
#           and its echo triggers a pass), modbus_after_partial_tank_asked_s=60 s (the idle step's own row
#           writes the configured hot-water set-point before its switch-off, so the prior step does not
#           matter), tuya_after_partial_stale_indoor_s=60 s (mode unchanged: no echo, so the indoor
#           set-point too waits for the tick; tank_asked 0, Heating holds the tank off);
#           --perturb lead-row (pump_arbiter._lead_mode writes the step's whole row, not only its mode):
#           modbus_tick_tank_asked_s=0 s, modbus_tick_setpoint_lag_s=0 s.
#           mode_before_supply_violations=0 count in every reading.
# Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: any (simulated clock; contention-immune).
# Count key: entity readings replayed from (domain, service, data) calls that reached
#   hass.services.async_call (each device echoes its write), graded against plain index k of the
#   harness's own plan arrays: power_schedule[k] > 0, dhw_power_schedule[k] == 0 is the D16 `partial`
#   row "nothing asks the tank to charge; an indoor set-point equals index k of optimal_setpoints".
#   Instrumented symbols: pump_arbiter.write_supply / _lead_mode / _pump_off / apply, driven through
#   coordinator._apply_action / _write_supply and pump_arbiter.supply_tick.
# Oracle: k=2 fixed by the harness; nothing from pump_arbiter selects the step.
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
from m3_rig import (DHW_CONF_C, MODBUS, TANK_C, TUYA, Install, fmt, footer, pa, plan,  # noqa: E402
                    reading_at, run, seconds_where, timedelta, timeline)

from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import fault_hold  # noqa: E402

K = 2
HOT_MODES = {"Heat + DHW", "Cool + DHW", "DHW (Hot Water)", "Heating + DHW"}


async def _lead_row(coord, on):
    """pump_arbiter._lead_mode with its last line edited: the step's whole row, not only the mode."""
    now, held = dt_util.now(), pa.state_for(coord)
    if not on or pa.duty_mode(coord.arbiter_inputs().config) != pa.DUTY_CONTROL:
        return
    async with held.lock:
        await pa._load(coord)
        inp = coord.arbiter_inputs()
        if inp.entry_released or inp.mode == pa.MODE_OFF or not pa._pump_off(inp, held) or fault_hold.held(coord.entry):
            return
        duty = pa._step_duty(coord, held, inp, now)
        observed, recorded = pa._observed(inp, "mode"), held.written.get("mode")
        if observed is not None and recorded is not None and pa._differs("mode", observed, recorded[0]):
            del held.written["mode"]
        await pa._command(coord, inp, pa.desired(coord, inp, pa._served(coord, inp, duty, now), now), now)


async def arm(options, prior: str, via: str, verbose: bool, label: str):
    states = [prior, "idle", "partial", "partial", "idle", "idle", "idle", "idle"]
    final = plan(states)
    # ORACLE: plain indexing at k
    t_k, t_k1 = final.timestamps[K], final.timestamps[K + 1]
    sp_k = final.optimal_setpoints[K]
    assert final.power_schedule[K] > 0 and final.dhw_power_schedule[K] == 0
    ins = Install(options=options, mode_state=options[2] if options is MODBUS else "Heating + DHW", room_set=17.0)
    ins.arm_capture()
    try:
        t_c = final.timestamps[0] + timedelta(seconds=5)
        if via == "tick":
            await ins.cycle(t_c, final)
            await ins.run_until(t_c, t_k1)
        else:  # a re-solve inside step k makes it partial: before it, the plan kept step k idle
            first = plan([prior, "idle", "idle", "idle", "idle", "idle", "idle", "idle"])
            await ins.cycle(t_c, first)
            t_r = t_k + timedelta(minutes=3, seconds=40)
            await ins.run_until(t_c, t_r - timedelta(seconds=1))
            await ins.cycle(t_r, final)
            await ins.run_until(t_r, t_k1)
    finally:
        ins.disarm()
    sw = timeline(ins, "switch.hp", "off")
    md = timeline(ins, "select.pump_mode", options[2] if options is MODBUS else "Heating + DHW")
    dh = timeline(ins, "number.dhw_set", DHW_CONF_C)
    rs = timeline(ins, "number.room_set", 17.0)
    on_at = next((t for t, v in sw if t >= t_k and v == "on"), None)
    viol = 0
    if on_at is not None:
        # mode before supply: at the switch-on, the select already reads a mode that heats the house
        m = reading_at(md, on_at)
        if m not in ("Heating", "Heat + DHW", "Heating + DHW"):
            viol += 1
        if options is TUYA and m != "Heating":
            viol += 1
    tls = {"s": sw, "m": md, "d": dh}
    asked = seconds_where(lambda r: r["s"] == "on" and r["m"] in HOT_MODES and r["d"] > TANK_C, tls, t_k, t_k1)
    stale_room = seconds_where(lambda r: r["s"] == "on" and r["r"] != sp_k, {"s": sw, "r": rs}, t_k, t_k1)
    # the step-k row's set-points: indoor sp[k]; hot water: the gate (<= tank) on a mode serving hot water,
    # else any. Lag = first instant after the switch-on at which both hold.
    lag = None
    if on_at is not None:
        marks = sorted({on_at} | {t for tl in (rs, dh, md) for t, _v in tl if on_at <= t < t_k1})
        for t in marks:
            ok_room = reading_at(rs, t) == sp_k
            ok_dhw = reading_at(md, t) not in HOT_MODES or reading_at(dh, t) <= TANK_C
            if ok_room and ok_dhw:
                lag = (t - on_at).total_seconds()
                break
    print(f"# {label}: switch on at {on_at and on_at.strftime('%H:%M:%S')}; tank asked {asked:.0f} s; "
          f"indoor set-point not sp[k]={sp_k} while on {stale_room:.0f} s; row set-points lag {lag} s; "
          f"mode-before-supply violations {viol}")
    if verbose:
        for w in ins.writes(t_k - timedelta(minutes=16), t_k1):
            print("#    " + fmt(w))
    return asked, lag, stale_room, viol


async def main(args):
    out = {}
    for name, options, prior, via in (
        ("modbus_tick", MODBUS, "dhw", "tick"),
        ("modbus_cycle", MODBUS, "dhw", "cycle"),
        ("tuya_tick", TUYA, "dhw", "tick"),
        ("tuya_cycle", TUYA, "dhw", "cycle"),
        ("modbus_after_partial", MODBUS, "partial", "tick"),
        ("tuya_after_partial", TUYA, "partial", "tick"),
    ):
        out[name] = await arm(options, prior, via, args.verbose, name)
    v = 0
    for name, (asked, lag, stale, viol) in out.items():
        print(f"RESULT {name}_tank_asked_s={asked:.0f} s")
        print(f"RESULT {name}_setpoint_lag_s={-1 if lag is None else lag:.0f} s")
        print(f"RESULT {name}_stale_indoor_s={stale:.0f} s")
        v += viol
    print(f"RESULT mode_before_supply_violations={v} count")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=("lead-row",), default=None)
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    c0, t0 = time.process_time(), time.thread_time()
    print(f"# perturb={a.perturb}")
    ctx = mock.patch.object(pa, "_lead_mode", _lead_row) if a.perturb == "lead-row" else contextlib.nullcontext()
    with ctx:
        run(main(a))
    footer(c0, t0)
