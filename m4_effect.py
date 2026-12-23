# D16 step M4 (Effect): under a synthetic pump with an integrating speed loop and a start
# hysteresis, driven each minute by the production pump_arbiter._arbitrate, does measured
# electrical power and the count of started runs equal the plan's booked level and runs?
#
# Metric (one line): per plan step k, mean measured electrical kW of the circuit over the 15
#   one-minute passes of step k against index k of the harness-built plan's power_schedule
#   (space) / dhw_power_schedule (hot water); and compressor off->on transitions over the
#   window against the plan's count of maximal runs of booked steps (plain indexing).
# Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D16/k2/m4_effect.py \
#             [--cell a|mono|b|grid|all] [--perturb none|nofeedback|downk|rate|nohold|dhw_raise] \
#             [--cv supply|return] [--ki X] [--stop-margin K] [--entity-step K] [--water0 C] \
#             [--space-hyst K] [--dhw-hyst K] [--tank C] [--unit flow|return]
# Pump P = 4 kW, f = 1 kW, partial booked 2.5 kW. Tolerance stated: |mean - booked| <= 0.25 kW.
# Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux container, deterministic):
#   --cell a --cv return          : a_mean_kw_steps_3_9=3.81 kW (booked 2.5), a_mean_kw_step2=3.634
#       --perturb nofeedback 4.0; --perturb downk 3.542; --perturb rate 3.595
#   --cell a (supply) --ki 0.04   : a_starts=5 runs (plan 1), a_stop_gap_k=-4.6 K;
#       --perturb nofeedback a_starts=1; null --ki 0.2 a_starts=1
#   --cell mono --cv return       : mono_min_mean_kw=3.549 (booked 1.0), partial 3.862, full 4.0
#   --cell b                      : b_dhw_starts=0 (plan 1), b_dhw_kwh_step1=0.0 (plan 0.5);
#       --perturb dhw_raise 1 run / 1.867 kW; null --tank 40: 1 run; --dhw-hyst 0: 1 run
#   --cell grid                   : grid_return_cells_outside_0.25kW=12; grid_supply_cells_starts_gt_1=10
# Count key: the values that reached hass.services.async_call (FakeHass.services.calls) for the
#   space/DHW set-point and the mode select, as consumed by the synthetic pump; the measured
#   power is the pump model's own draw, fed back as ArbiterInputs.measured_power_kw.
# Instrumented symbol: heatpump_optimizer.pump_arbiter:_arbitrate (and its writes through
#   hass.services.async_call). Oracle half reads the plan by plain indexing; it imports nothing
#   from pump_arbiter.
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import asyncio
import itertools
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from unittest import mock

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402

from heatpump_optimizer import draw_range, pump_arbiter  # noqa: E402
from heatpump_optimizer.const import MODE_AUTO  # noqa: E402
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

TMP = tempfile.mkdtemp(prefix="d16m4_")
T0 = datetime(2026, 1, 12, 23, 0, tzinfo=timezone.utc)
STEP_MIN = 15
F_KW, P_KW = 1.0, 4.0           # floor and maximum electrical kW: P >= 3f
ROOM_C = 21.0
OPTS = ("Heating", "DHW (Hot Water)", "Heating + DHW")
_IDS = itertools.count()
UNIT = ["flow"]       # space_setpoint_unit (--unit)
ENTITY_STEP = [0.5]   # the space set-point entity's step, K (--entity-step)

SET, RET, MODE, DHW, TANK = "number.m4_set", "sensor.m4_return", "select.m4_mode", "number.m4_dhw", "sensor.m4_tank"


def build_plan(space, dhw):
    """The harness's own solve result: the oracle reads it by plain indexing."""
    n = len(space)
    return NS(timestamps=[T0 + timedelta(minutes=STEP_MIN * i) for i in range(n)],
              power_schedule=list(space), dhw_power_schedule=list(dhw),
              optimal_setpoints=[21.0] * n, room_temp_trajectory=[21.0] * n, duty_floor_kw=F_KW)


def oracle_runs(series, lo, hi):
    """Maximal runs of booked (>0) steps in series[lo:hi], plain indexing."""
    runs, prev = 0, False
    for i in range(lo, hi):
        on = series[i] > 0.0
        runs += on and not prev
        prev = on
    return runs


class Coord:
    """The ArbiterInputs surface of a flow set-point install with a return sensor, a meter,
    a mode select and a tank set-point (as tests/features_actuation.py _SwCoord)."""

    def __init__(self, plan, *, feedback=True, water=50.0, tank=45.0, dhw_hyst=5.0):
        self.hass = FakeHass({
            SET: FakeState("35", attributes={"min": 25, "max": 63, "step": ENTITY_STEP[0]}),
            RET: FakeState(f"{water:.2f}", unit="°C"),
            MODE: FakeState("Heating", attributes={"options": list(OPTS)}),
            DHW: FakeState("48", attributes={"min": 40, "max": 63, "step": 1}),
            TANK: FakeState(f"{tank:.2f}", unit="°C"),
        })
        self.config = EntryConfig.from_mapping({
            "pump_duty_mode": "control", "space_setpoint_entity": SET, "space_setpoint_unit": UNIT[0],
            "heat_pump_return_temp_entity": RET, "heat_pump_power_entity": "sensor.m4_power",
            "heat_pump_mode_entity": MODE, "dhw_setpoint_entity": DHW,
            "space_setpoint_power_feedback": feedback,
        })
        self.params = NS(dhw_setpoint=48.0, dhw_max_temp=55.0, dhw_cycle_temp=None,
                         min_electrical_power=F_KW, max_electrical_power=P_KW, dhw_enabled=True)
        self.plan = plan
        self.state = NS(outdoor_temperature=2.0, room_temperature=ROOM_C, dhw_temperature=tank,
                        dhw_start_hysteresis_k=dhw_hyst, space_start_hysteresis_k=None)
        self.entry = FakeEntry(entry_id=f"m4{next(_IDS)}")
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
    """Synthetic pump. Space: speed s (electrical kW) integrates Ki*(set-point - supply) while
    running, clipped to [F, P]; starts (at F) only when supply < set-point - start hysteresis,
    stops when supply > set-point + stop margin, or at F with supply above set-point. Water node
    C dT/dt = COP*s - UA*(T - room). DHW: a charge at a fixed draw starts only on a tank below
    the tank set-point less its start hysteresis and stops at the set-point; DHW has priority.
    Mode gates: Heating -> space only, DHW -> hot water only, Heating + DHW -> both."""

    COP, MCP, C_W, UA = 3.5, 1.0, 20.0, 0.5     # -, kW/K, kW*min/K, kW/K
    KI, STOP_MARGIN, MIN_OFF = 0.08, 2.0, 3.0   # kW/(K*min), K, minutes (anti-short-cycle)
    CV = "supply"                               # the controlled temperature: supply or return
    DHW_KW, COP_DHW, C_T, DRAW_KW = 2.0, 2.5, 13.9, 0.0

    def __init__(self, coord, *, water, tank, space_hyst, dhw_hyst):
        self.c = coord
        self.tw, self.tank = water, tank
        self.s, self.run = 0.0, False
        self.dhw_run = False
        self.h, self.hd = space_hyst, dhw_hyst
        self.sp, self.dsp, self.mode = 35.0, 48.0, "Heating"
        self.starts = self.dhw_starts = 0
        self.off_min = 1e9  # minutes since the space compressor stopped
        self.seen = 0
        self.log = []  # (minute, space_kw, dhw_kw, sp, supply)
        self.held = pump_arbiter.state_for(coord)
        self.held.loaded = True

    def supply(self):
        return self.tw + (self.COP * self.s / (2 * self.MCP) if self.run else 0.0)

    def cv(self):
        """The temperature the pump's own loop controls against the set-point."""
        return self.supply() if self.CV == "supply" else self.ret()

    def ret(self):
        return self.tw - (self.COP * self.s / (2 * self.MCP) if self.run else 0.0)

    def minute(self, m):
        c, now = self.c, T0 + timedelta(minutes=m, seconds=20)
        space_kw = self.s if self.run else 0.0
        dhw_kw = self.DHW_KW if self.dhw_run else 0.0
        c.power = round(space_kw + dhw_kw + 0.02, 3)
        c.state.dhw_temperature = round(self.tank, 2)
        c.hass.states.get(RET).state = f"{self.ret():.2f}"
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
        self.log.append((m, space_kw, dhw_kw, self.sp, self.supply(), self.mode, self.dsp))
        for _ in range(10):  # integrate one minute in 6 s sub-steps
            self._sub(0.1)

    def _sub(self, dt):
        space_ok = self.mode in ("Heating", "Heating + DHW")
        dhw_ok = self.mode in ("DHW (Hot Water)", "Heating + DHW")
        # hot water: start hysteresis, stop at set-point
        if self.dhw_run and (not dhw_ok or self.tank >= self.dsp):
            self.dhw_run = False
        elif not self.dhw_run and dhw_ok and self.tank < self.dsp - self.hd:
            self.dhw_run = True
            self.dhw_starts += 1
        # space: start hysteresis on supply, integrating speed loop, stop rules
        allow = space_ok and not self.dhw_run
        if self.run:
            ts = self.cv()
            if not allow or ts > self.sp + self.STOP_MARGIN or (self.s <= F_KW + 1e-9 and ts > self.sp):
                self.run, self.s, self.off_min = False, 0.0, 0.0
            else:
                self.s = min(max(self.s + self.KI * (self.sp - ts) * dt, F_KW), P_KW)
        elif allow and self.cv() < self.sp - self.h and self.off_min >= self.MIN_OFF:
            self.run, self.s = True, F_KW
            self.starts += 1
        if not self.run:
            self.off_min += dt
        q = self.COP * self.s if self.run else 0.0
        self.tw += (q - self.UA * (self.tw - ROOM_C)) / self.C_W * dt
        qd = self.COP_DHW * self.DHW_KW if self.dhw_run else 0.0
        self.tank += (qd - self.DRAW_KW) / self.C_T * dt


def run(space, dhw, *, water, tank=45.0, space_hyst=3.0, dhw_hyst=5.0, feedback=True):
    plan = build_plan(space, dhw)
    coord = Coord(plan, feedback=feedback, water=water, tank=tank, dhw_hyst=dhw_hyst)
    pump = Pump(coord, water=water, tank=tank, space_hyst=space_hyst, dhw_hyst=dhw_hyst)
    for m in range(len(space) * STEP_MIN):
        pump.minute(m)
    return plan, pump, coord


def step_means(pump, k, col):
    rows = [r for r in pump.log if k * STEP_MIN <= r[0] < (k + 1) * STEP_MIN]
    return sum(r[col] for r in rows) / len(rows)


def cell_a(args, out):
    # two idle steps then eight consecutive partial steps, water starting at room + 7 K
    lvl = (F_KW + P_KW) / 2
    space = [0.0, 0.0] + [lvl] * 8
    plan, pump, _ = run(space, [0.0] * len(space), water=args.water0, space_hyst=args.space_hyst,
                        feedback=not args.perturb == "nofeedback")
    means = [round(step_means(pump, k, 1), 3) for k in range(len(space))]
    sps = [sorted({r[3] for r in pump.log if k * STEP_MIN <= r[0] < (k + 1) * STEP_MIN}) for k in range(len(space))]
    print("# a per-step mean measured space kW:", means)
    print("# a per-step written space set-points:", [(s[0], s[-1]) for s in sps])
    booked = [plan.power_schedule[k] for k in range(len(space))]  # oracle: plain indexing
    dev = [abs(means[k] - booked[k]) for k in range(2, len(space))]
    out("a_booked_kw", booked[2], "kW")
    out("a_mean_kw_step2", means[2], "kW")
    out("a_mean_kw_steps_3_9", round(sum(means[3:]) / len(means[3:]), 3), "kW")
    out("a_max_abs_dev_kw_steps_3_9", round(max(dev[1:]), 3), "kW")
    out("a_steps_outside_0.25kW", sum(d > 0.25 for d in dev), "steps")
    out("a_starts", pump.starts, "runs")
    gap = pump.held.stop_gap_k
    out("a_stop_gap_k", None if gap is None else round(gap, 2), "K")
    out("a_plan_runs", oracle_runs(plan.power_schedule, 0, len(space)), "runs")


def cell_grid(args, out):
    """cell a's scenario over pump parameters, per controlled temperature: 12 cells each
    (Ki 0.04/0.08/0.2 x stop margin 0.5/2 K x entity step 0.1/0.5); range and leave-one-out."""
    lvl = (F_KW + P_KW) / 2
    space = [0.0, 0.0] + [lvl] * 8
    saved = (Pump.KI, Pump.STOP_MARGIN, Pump.CV, ENTITY_STEP[0])
    for cv in ("return", "supply"):
        means, starts = [], []
        for ki, sm, st in itertools.product((0.04, 0.08, 0.2), (0.5, 2.0), (0.1, 0.5)):
            Pump.KI, Pump.STOP_MARGIN, Pump.CV, ENTITY_STEP[0] = ki, sm, cv, st
            plan, pump, _ = run(space, [0.0] * len(space), water=args.water0, space_hyst=args.space_hyst,
                                feedback=not args.perturb == "nofeedback")
            m = sum(step_means(pump, k, 1) for k in range(3, len(space))) / (len(space) - 3)
            means.append(m)
            starts.append(pump.starts)
            print(f"# grid cv={cv} ki={ki} sm={sm} step={st}: mean_kw_steps_3_9={m:.3f} starts={pump.starts} "
                  f"plan_runs={oracle_runs(plan.power_schedule, 0, len(space))} booked={plan.power_schedule[3]}")
        dev = [m - lvl for m in means]
        out(f"grid_{cv}_mean_kw_min", round(min(means), 3), "kW")
        out(f"grid_{cv}_mean_kw_max", round(max(means), 3), "kW")
        # leave-one-out: drop the cell most favourable to the claim (largest |dev|)
        loo = sorted(range(len(dev)), key=lambda i: -abs(dev[i]))[1:]
        out(f"grid_{cv}_cells_outside_0.25kW", sum(abs(d) > 0.25 for d in dev), "cells_of_12")
        out(f"grid_{cv}_cells_outside_0.25kW_loo", sum(abs(dev[i]) > 0.25 for i in loo), "cells_of_11")
        out(f"grid_{cv}_starts_min", min(starts), "runs")
        out(f"grid_{cv}_starts_max", max(starts), "runs")
        out(f"grid_{cv}_cells_starts_gt_1", sum(x > 1 for x in starts), "cells_of_12")
        lo = sorted(range(len(starts)), key=lambda i: -starts[i])[1:]
        out(f"grid_{cv}_cells_starts_gt_1_loo", sum(starts[i] > 1 for i in lo), "cells_of_11")
    Pump.KI, Pump.STOP_MARGIN, Pump.CV, ENTITY_STEP[0] = saved


def cell_mono(args, out):
    # min (f), partial ((f+P)/2), full (P): each six steps from the same water, last 4 steps read
    res = {}
    for name, lvl in (("min", F_KW), ("partial", (F_KW + P_KW) / 2), ("full", P_KW)):
        space = [lvl] * 6
        plan, pump, coord = run(space, [0.0] * 6, water=30.0, space_hyst=args.space_hyst,
                                feedback=not args.perturb == "nofeedback")
        tail = [r for r in pump.log if r[0] >= 2 * STEP_MIN]
        mean = sum(r[1] for r in tail) / len(tail)
        sp_med = sorted(r[3] for r in tail)[len(tail) // 2]
        gate = pump_arbiter._gate_c(coord.arbiter_inputs())  # the do-not-heat value, read for the comparison only
        res[name] = (plan.power_schedule[2], mean, sp_med, min(r[3] for r in tail), pump.starts, gate)
        print(f"# mono {name}: booked={plan.power_schedule[2]} mean_kw_steps2-5={mean:.3f} "
              f"sp_median={sp_med} sp_min={min(r[3] for r in tail)} starts={pump.starts} gate={gate}")
        out(f"mono_{name}_mean_kw", round(mean, 3), "kW")
        out(f"mono_{name}_sp_median", sp_med, "C")
        out(f"mono_{name}_starts", pump.starts, "runs")
    gate = res["min"][5]
    out("mono_sp_min_above_gate", int(all(v[3] > gate for v in res.values())), "bool")
    out("mono_sp_nondecreasing", int(res["min"][2] <= res["partial"][2] <= res["full"][2]), "bool")


def cell_b(args, out):
    # dhw-only step k=1 booked 2f, step 0 idle, step 2 idle
    dhw = [0.0, 2 * F_KW, 0.0]
    space = [0.0, 0.0, 0.0]
    orig = pump_arbiter._dhw_target
    patch = mock.patch.object(
        pump_arbiter, "_dhw_target",
        lambda inp: orig(inp) + (inp.state.dhw_start_hysteresis_k or 0.0)) if args.perturb == "dhw_raise" else mock.patch.object(pump_arbiter, "_dhw_target", orig)
    with patch:
        plan, pump, _ = run(space, dhw, water=35.0, tank=args.tank, space_hyst=args.space_hyst,
                            dhw_hyst=args.dhw_hyst)
    k = 1
    booked = plan.dhw_power_schedule[k]   # oracle: plain indexing
    mean = step_means(pump, k, 2)
    modes = sorted({r[5] for r in pump.log if k * STEP_MIN <= r[0] < (k + 1) * STEP_MIN})
    dsps = sorted({r[6] for r in pump.log if k * STEP_MIN <= r[0] < (k + 1) * STEP_MIN})
    print(f"# b step {k}: modes written={modes} tank set-points held={dsps} tank0={args.tank} hyst={args.dhw_hyst}")
    out("b_dhw_booked_kw", booked, "kW")
    out("b_dhw_mean_kw_step1", round(mean, 3), "kW")
    out("b_dhw_kwh_step1", round(mean * STEP_MIN / 60, 3), "kWh")
    out("b_dhw_plan_kwh_step1", round(booked * STEP_MIN / 60, 3), "kWh")
    out("b_dhw_starts", pump.dhw_starts, "runs")
    out("b_dhw_plan_runs", oracle_runs(plan.dhw_power_schedule, 0, 3), "runs")
    out("b_space_starts", pump.starts, "runs")
    # Context: does the production planner's start repair hand the arbiter such a step? Its
    # drop_unstartable keeps a step-0 charge on a tank above start-below while charge_running.
    import numpy as np
    from heatpump_optimizer import dhw_start
    below = np.full(3, 48.0 - args.dhw_hyst)
    for running in (True, False):
        kept = dhw_start.drop_unstartable(np.array([2 * F_KW, 0.0, 0.0]), below,
                                          lambda _p: np.full(3, args.tank), charge_running=running)
        out(f"b_planner_keeps_step0_charge_running_{running}", int(kept[0] > 0), "bool")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cell", default="all", choices=("a", "mono", "b", "grid", "all"))
    ap.add_argument("--perturb", default="none", choices=("none", "nofeedback", "dhw_raise", "downk", "nohold", "rate"))
    ap.add_argument("--water0", type=float, default=28.0, help="cell a: initial water temperature, C")
    ap.add_argument("--space-hyst", type=float, default=3.0)
    ap.add_argument("--dhw-hyst", type=float, default=5.0)
    ap.add_argument("--tank", type=float, default=45.0)
    ap.add_argument("--ki", type=float, default=Pump.KI)
    ap.add_argument("--stop-margin", type=float, default=Pump.STOP_MARGIN)
    ap.add_argument("--min-off", type=float, default=Pump.MIN_OFF)
    ap.add_argument("--cv", default=Pump.CV, choices=("supply", "return"))
    ap.add_argument("--entity-step", type=float, default=ENTITY_STEP[0])
    ap.add_argument("--unit", default="flow", choices=("flow", "return"))
    args = ap.parse_args()
    ENTITY_STEP[0], UNIT[0] = args.entity_step, args.unit
    Pump.KI, Pump.STOP_MARGIN, Pump.MIN_OFF, Pump.CV = args.ki, args.stop_margin, args.min_off, args.cv

    def out(name, value, unit):
        print(f"RESULT {name}={value} {unit}")

    # one-line production edits, in memory
    if args.perturb == "downk":      # the loop may wind the target 3 K below the inlet, not 0.3 K
        pump_arbiter.FEEDBACK_DOWN_K = 3.0
    elif args.perturb == "nohold":   # no start hold: the loop moves the target from the run's first pass
        pump_arbiter.FEEDBACK_START_HOLD = timedelta(0)
    elif args.perturb == "rate":     # the loop moves 1.0 K/min, not 0.2
        pump_arbiter.FEEDBACK_RATE_K_PER_MIN = 1.0
    t_cpu, t_thr = time.process_time(), time.thread_time()
    print(f"# perturb={args.perturb} space_hyst={args.space_hyst} dhw_hyst={args.dhw_hyst} tank={args.tank} "
          f"ki={Pump.KI} stop_margin={Pump.STOP_MARGIN} min_off={Pump.MIN_OFF} cv={Pump.CV} entity_step={ENTITY_STEP[0]} unit={UNIT[0]} tmp={TMP}")
    if args.cell in ("a", "all"):
        cell_a(args, out)
    if args.cell in ("mono", "all"):
        cell_mono(args, out)
    if args.cell in ("b", "all"):
        cell_b(args, out)
    if args.cell == "grid":
        cell_grid(args, out)
    thr = time.thread_time() - t_thr
    out("thread_factor", round((time.process_time() - t_cpu) / thr, 3) if thr > 0 else 1.0, "")
    out("load1", os.getloadavg()[0], "")
    swap = 0
    try:
        with open("/proc/vmstat") as fh:
            swap = next((int(l.split()[1]) for l in fh if l.startswith("pswpin")), 0)
    except OSError:
        pass
    out("swapins", swap, "")


if __name__ == "__main__":
    main()
