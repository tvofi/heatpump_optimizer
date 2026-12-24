# R12-SEAM-actuation-feedback: with the heating level of a two-leg step taken as the whole draw
# (space + hot water, ``duty_legs.leg_level``) instead of the space draw, is the arbiter, open
# loop and on its power-feedback loop, any worse in heating-leg kW or compressor starts over four
# successive runs that carry loop and arbiter state, on a 4 kW and a 6 kW pump?
#
# Metric (one line): per cell and planned run, |mean measured kW - mean booked level kW| over the
#   minutes whose mode select reads Heating inside a booked step, and compressor starts from the
#   run's first step to the next run's; booked level = space + dhw on a step planned with both,
#   else space (the plan is the harness's own, the level is never read from production).
# Commands (from the repository root; --root DIR measures another tree with this same file):
#   PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_leg_level_loop.py --root BEFORE --json before.json
#   PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_leg_level_loop.py --against before.json
#   PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_leg_level_loop.py --perturb spaceonly --against before.json
#   --pump 4|6 restricts the grid. BEFORE is a checkout of ae0c5f19.
#   --leg-min MIN sets both minimum mode legs. Default 0 (off), so every planned both step is
#   served as two legs; at the product default of 10 most of these both steps collapse to one duty.
# Expected (deterministic): the null-control cells (space-only plan) read identically on every
#   tree; --perturb spaceonly returns leg_level to the space draw, the level ae0c5f19 maps.
#   A cell/run is worse when its error grows by more than 0.05 kW, or its starts grow.
# Grid: pump max 4 and 6 kW (floor 1 kW) x set-point unit flow, return x loop on, off x
#   controller stop hysteresis 0.5, 2 K x start water 28, 40 C x plan (two-leg, space-only null).
#   Each of the four runs is four steps (space+dhw 1.2+1.3, 1.2+1.3, 2.4+1.2, 2.4+1.2 kW; the
#   null plan keeps the space part), four idle steps apart, on one arbiter state.
# Plant: the m4_effect.py pump (integrating speed loop, start hysteresis 3 K, 3-minute minimum
#   off time). Three differences: water capacity, loop flow and emitter UA scale with pump
#   max / 4; the hot-water charge draws half the pump max; the tank is set back to 38 C before
#   each run (the household draws between runs). Draw is averaged over each minute's sub-steps.
# Count key: the values that reached hass.services.async_call (FakeHass.services.calls) for the
#   space and hot-water set-points and the mode select, as consumed by the plant.
# Instrumented symbol: heatpump_optimizer.pump_arbiter:_arbitrate, one pass a minute.
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import asyncio
import itertools
import json
import multiprocessing as mp
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))))
ap.add_argument("--pump", type=float, choices=(4.0, 6.0))
ap.add_argument("--perturb", default="none", choices=("none", "spaceonly"))
ap.add_argument("--json")
ap.add_argument("--leg-min", type=float, default=0.0)
ap.add_argument("--against")
ARGS = ap.parse_args()
ROOT = os.path.abspath(ARGS.root)
sys.path[:0] = [os.path.join(ROOT, p) for p in ("custom_components", "tests", os.path.join("tests", "hastub"))]

from harness import FakeEntry, FakeHass, FakeState  # noqa: E402

from heatpump_optimizer import draw_range, duty_legs, pump_arbiter  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO, finite_float  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

assert os.path.abspath(pump_arbiter.__file__).startswith(ROOT + os.sep), pump_arbiter.__file__

T0 = datetime(2026, 1, 12, 23, 0, tzinfo=timezone.utc)
STEP_MIN, F_KW, ROOM_C, TANK0 = 15, 1.0, 21.0, 38.0
OPTS = ("Heating", "DHW (Hot Water)", "Heating + DHW")
SET, RET, MODE, DHW, TANK = "number.ll_set", "sensor.ll_return", "select.ll_mode", "number.ll_dhw", "sensor.ll_tank"
RUN_STEPS = ((1.2, 1.3), (1.2, 1.3), (2.4, 1.2), (2.4, 1.2))
RUNS, GAP = 4, 4
PERIOD = len(RUN_STEPS) + GAP


def build_plan(kind):
    space, dhw = [], []
    for _ in range(RUNS):
        space += [s for s, _d in RUN_STEPS] + [0.0] * GAP
        dhw += [d if kind == "legs" else 0.0 for _s, d in RUN_STEPS] + [0.0] * GAP
    n = len(space)
    return NS(timestamps=[T0 + timedelta(minutes=STEP_MIN * i) for i in range(n)],
              power_schedule=space, dhw_power_schedule=dhw,
              optimal_setpoints=[21.0] * n, room_temp_trajectory=[21.0] * n, duty_floor_kw=F_KW)


class Coord:
    """The ArbiterInputs surface of a water set-point install with a return sensor, a meter,
    a mode select and a tank set-point (m4_effect.py's Coord)."""

    def __init__(self, plan, ident, *, p_max, unit, feedback, water):
        self.hass = FakeHass({
            SET: FakeState("35", attributes={"min": 25 if unit == "flow" else 15, "max": 63, "step": 0.5}),
            RET: FakeState(f"{water:.2f}", unit="°C"),
            MODE: FakeState("Heating", attributes={"options": list(OPTS)}),
            DHW: FakeState("48", attributes={"min": 40, "max": 63, "step": 1}),
            TANK: FakeState(f"{TANK0:.2f}", unit="°C"),
        })
        self.config = EntryConfig.from_mapping({
            "pump_duty_mode": "control", "space_setpoint_entity": SET, "space_setpoint_unit": unit,
            "heat_pump_return_temp_entity": RET, "heat_pump_power_entity": "sensor.ll_power",
            "heat_pump_mode_entity": MODE, "dhw_setpoint_entity": DHW,
            "space_setpoint_power_feedback": feedback,
            "mode_leg_heat_min_minutes": ARGS.leg_min, "mode_leg_dhw_min_minutes": ARGS.leg_min,
        })
        self.params = NS(dhw_setpoint=48.0, dhw_max_temp=55.0, dhw_cycle_temp=None,
                         min_electrical_power=F_KW, max_electrical_power=p_max, dhw_enabled=True)
        self.plan = plan
        self.state = NS(outdoor_temperature=2.0, room_temperature=ROOM_C, dhw_temperature=TANK0,
                        dhw_start_hysteresis_k=5.0, space_start_hysteresis_k=None)
        self.entry = FakeEntry(entry_id=ident)
        self.draw, self.power = draw_range.DrawRange(), None
        self.action = {"mode": "eco", "power": 0.0}

    def _plan_is_stale(self):
        return False

    def arbiter_inputs(self):
        return pump_arbiter.ArbiterInputs(
            hass=self.hass, config=self.config, mode=MODE_AUTO, plan=self.plan, plan_stale=False,
            entry_released=False, state=self.state,
            thermal=NS(params=self.params, curve_flow_temp=lambda _o: 34.0),
            params=self.params, action=self.action, measured_power_kw=self.power,
            disinfecting=False, draw=self.draw)


class Pump:
    """m4_effect.py's synthetic pump: space speed integrates KI*(set-point - controlled temperature)
    in [F, P] with a start hysteresis, a stop margin and a minimum off time; hot water has its own
    start hysteresis and priority; the mode gates both."""

    COP, C_W, UA, MCP = 3.5, 20.0, 0.5, 1.0      # -, kW*min/K, kW/K, kW/K, at 4 kW
    KI, MIN_OFF = 0.08, 3.0
    COP_DHW, C_T = 2.5, 13.9

    def __init__(self, coord, *, p_max, cv, stop_margin, water):
        scale = p_max / 4.0
        self.c, self.p_max, self.cv_name, self.margin = coord, p_max, cv, stop_margin
        self.c_w, self.ua, self.mcp = self.C_W * scale, self.UA * scale, self.MCP * scale
        self.dhw_kw = p_max / 2.0
        self.tw, self.tank = water, TANK0
        self.s, self.run, self.dhw_run = 0.0, False, False
        self.sp, self.dsp, self.mode = 35.0, 48.0, "Heating"
        self.starts = self.dhw_starts = 0
        self.off_min = 1e9
        self.seen, self.acc = 0, 0.0
        self.log = []  # (mean space kW of the minute, mode, starts, dhw_starts)
        self.held = pump_arbiter.state_for(coord)
        self.held.loaded = True

    def half_dt(self):
        return self.COP * self.s / (2 * self.mcp) if self.run else 0.0

    def cv(self):
        return self.tw + self.half_dt() if self.cv_name == "supply" else self.tw - self.half_dt()

    def minute(self, m):
        c, now = self.c, T0 + timedelta(minutes=m, seconds=20)
        c.power = round((self.s if self.run else 0.0) + (self.dhw_kw if self.dhw_run else 0.0) + 0.02, 3)
        c.state.dhw_temperature = round(self.tank, 2)
        c.hass.states.get(RET).state = f"{self.tw - self.half_dt():.2f}"
        c.hass.states.get(TANK).state = f"{self.tank:.2f}"
        asyncio.run(pump_arbiter._arbitrate(c, self.held, c.arbiter_inputs(), "control", now))
        for _d, _s, data in c.hass.services.calls[self.seen:]:
            ent, val = (data or {}).get("entity_id"), (data or {}).get("value", (data or {}).get("option"))
            if ent == SET:
                self.sp = float(val)
            elif ent == DHW:
                self.dsp = float(val)
            elif ent == MODE:
                self.mode = str(val)
            if ent in (SET, DHW, MODE):
                c.hass.states.get(ent).state = str(val)
        self.seen = len(c.hass.services.calls)
        before = (self.starts, self.dhw_starts)
        self.acc = 0.0
        for _ in range(10):
            self._sub(0.1)
        self.log.append((self.acc / 10, self.mode, self.starts - before[0], self.dhw_starts - before[1]))

    def _sub(self, dt):
        space_ok = self.mode in ("Heating", "Heating + DHW")
        dhw_ok = self.mode in ("DHW (Hot Water)", "Heating + DHW")
        if self.dhw_run and (not dhw_ok or self.tank >= self.dsp):
            self.dhw_run = False
        elif not self.dhw_run and dhw_ok and self.tank < self.dsp - 5.0:
            self.dhw_run = True
            self.dhw_starts += 1
        allow = space_ok and not self.dhw_run
        if self.run:
            ts = self.cv()
            if not allow or ts > self.sp + self.margin or (self.s <= F_KW + 1e-9 and ts > self.sp):
                self.run, self.s, self.off_min = False, 0.0, 0.0
            else:
                self.s = min(max(self.s + self.KI * (self.sp - ts) * dt, F_KW), self.p_max)
        elif allow and self.cv() < self.sp - 3.0 and self.off_min >= self.MIN_OFF:
            self.run, self.s = True, F_KW
            self.starts += 1
        if not self.run:
            self.off_min += dt
        else:
            self.acc += self.s
        q = self.COP * self.s if self.run else 0.0
        self.tw += (q - self.ua * (self.tw - ROOM_C)) / self.c_w * dt
        if self.dhw_run:
            self.tank += self.COP_DHW * self.dhw_kw / self.C_T * dt


def cell(key):
    kind, p_max, unit, feedback, margin, water = key
    plan = build_plan(kind)
    coord = Coord(plan, "ll_" + "_".join(map(str, key)), p_max=p_max, unit=unit, feedback=feedback, water=water)
    pump = Pump(coord, p_max=p_max, cv="supply" if unit == "flow" else "return", stop_margin=margin, water=water)
    for m in range(RUNS * PERIOD * STEP_MIN):
        if m % (PERIOD * STEP_MIN) == 0:
            pump.tank = TANK0
        pump.minute(m)
    rows = []
    for r in range(RUNS):
        lo, hi = r * PERIOD * STEP_MIN, (r + 1) * PERIOD * STEP_MIN
        heat, dhw_min = [], 0
        for m in range(lo, lo + len(RUN_STEPS) * STEP_MIN):
            i = m // STEP_MIN
            s, d = plan.power_schedule[i], plan.dhw_power_schedule[i]
            kw, mode = pump.log[m][0], pump.log[m][1]
            if mode == "Heating":
                heat.append((kw, s + d))
            elif mode == "DHW (Hot Water)":
                dhw_min += 1
        n = len(heat) or 1
        measured, booked = sum(k for k, _b in heat) / n, sum(b for _k, b in heat) / n
        rows.append({
            "measured": round(measured, 3), "booked": round(booked, 3),
            "err": round(abs(measured - booked), 3),
            "over": round(sum(max(0.0, k - b) for k, b in heat) / n, 3),
            "kwh": round(sum(k for k, _b in heat) / 60, 3),
            "space_kwh": round(sum(s for s, _d in RUN_STEPS) * STEP_MIN / 60, 3),
            "heat_min": len(heat), "dhw_min": dhw_min,
            "space_starts": sum(x[2] for x in pump.log[lo:hi]),
            "dhw_starts": sum(x[3] for x in pump.log[lo:hi]),
        })
    return "|".join((kind, f"{p_max:g}", unit, "on" if feedback else "off", f"{margin:g}", f"{water:g}")), rows


def starts(row):
    return row["space_starts"] + row["dhw_starts"]


def main():
    if ARGS.perturb == "spaceonly":
        if not hasattr(duty_legs, "leg_level"):
            raise SystemExit("--perturb spaceonly: this tree has no duty_legs.leg_level")
        duty_legs.leg_level = lambda space, dhw, i, floor, rule=None: finite_float(space[i])
    pumps = (ARGS.pump,) if ARGS.pump else (4.0, 6.0)
    keys = list(itertools.product(("legs", "null"), pumps, ("flow", "return"), (True, False), (0.5, 2.0), (28.0, 40.0)))
    with mp.get_context("fork").Pool(3) as pool:
        result = dict(pool.map(cell, keys))
    print(f"# perturb={ARGS.perturb} leg_min={ARGS.leg_min:g}")
    print("# per cell and run: plan|pump|unit|loop|stop_k|water0 run measured booked abs_err overshoot "
          "kwh space_kwh heat_min dhw_min space_starts dhw_starts")
    for name, rows in result.items():
        for r, row in enumerate(rows, 1):
            print(f"{name} {r} " + " ".join(str(v) for v in row.values()))
    print("# summary: mean of the two start waters, abs kW error (starts, space+dhw, summed over both) per run")
    print("plan pump unit   loop stop_k | " + " | ".join(f"run{r} err (starts)" for r in range(1, RUNS + 1)))
    for kind, p, unit, loop, margin in itertools.product(
            ("legs", "null"), pumps, ("flow", "return"), ("on", "off"), ("0.5", "2")):
        both = [result[f"{kind}|{p:g}|{unit}|{loop}|{margin}|{w}"] for w in ("28", "40")]
        cols = []
        for r in range(RUNS):
            pair = [rows[r] for rows in both]
            cols.append(f"{sum(x['err'] for x in pair) / 2:.3f} ({sum(map(starts, pair))})"
                        f" [{sum(x['measured'] for x in pair) / 2:.2f}/{pair[0]['booked']:.2f}]")
        print(f"{kind} {p:g}kW {unit:6s} {loop:3s} {margin:3s} | " + " | ".join(cols))
    if ARGS.json:
        with open(ARGS.json, "w") as fh:
            json.dump(result, fh)
    if ARGS.against:
        with open(ARGS.against) as fh:
            old = json.load(fh)
        shared = [k for k in result if k in old]
        worse_kw = worse_starts = null_diff = 0
        for name in shared:
            null_diff += name.startswith("null") and result[name] != old[name]
            for r, (now, was) in enumerate(zip(result[name], old[name]), 1):
                # err is against this tree's and that tree's own booked minutes; the level booked is the same plan's
                kw = now["err"] - was["err"] > 0.05
                st = starts(now) > starts(was)
                worse_kw += kw
                worse_starts += st
                if kw or st:
                    print(f"WORSE {name} run{r} err {was['err']} -> {now['err']} measured {was['measured']} -> "
                          f"{now['measured']} booked {was['booked']} -> {now['booked']} starts "
                          f"{starts(was)} -> {starts(now)}")
        print(f"# null-control cells differing: {null_diff}")
        print(f"RESULT cells={len(shared)} worse_kw={worse_kw} worse_starts={worse_starts}")


if __name__ == "__main__":
    main()
