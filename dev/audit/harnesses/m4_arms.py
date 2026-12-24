# Companion to the finder's m4_effect.py (kept beside this file, unchanged): the arms the round-1
# design verdict asked for, on the same synthetic pump and the same 12 cells
# (Ki 0.04/0.08/0.2 x stop margin 0.5/2 K x entity step 0.1/0.5 K), booked 2.5 kW.
#
# Metric: per planned run, the mean measured kW of its steps from the second one on, against the
#   booked level (outside = more than 0.25 kW off), and compressor starts inside that planned run.
# Command (from the repository root):
#   PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_arms.py [--arm NAME] [--law today|open|p|pi] [--cells]
# Laws, all in-memory over the production module:
#   today  the shipped loop, unpatched;  open  the feedback option off;
#   p      target = cv + GAIN * (booked - drawn), the round-1 law;
#   pi     p plus a trim that integrates the same error, bounded by +/- TRIM_MAX_K, its negative
#          part moving the down bound with it.
#   pi:hold+aw+rise+keep   the round-2 law: the trim learns nothing in a run's first 5 minutes (hold)
#          nor while the gate holds the target (aw), the down bound rises with the controlled
#          temperature's rise since the last pass (rise), and the trim outlives the run (keep).
#   Measured and rejected options: cap, young0, nogap, r05, db.
# On a tree with spike.patch applied, law `today` is the spike's own code.
# --ladder: on Return, the controlled temperature falls to the inlet ladder's next rung.
# Null control: law `today`, arm `base1`, equals m4_effect.py --cell grid. One process per cell.
import argparse
import itertools
import math
import multiprocessing as mp
import os
import random
import sys
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_effect as m4  # noqa: E402
from harness import FakeState  # noqa: E402

from heatpump_optimizer import pump_arbiter as pa  # noqa: E402
from heatpump_optimizer.arbiter_record import FeedbackRun  # noqa: E402
from heatpump_optimizer.const import (  # noqa: E402
    CONF_BUFFER_TANK_TEMP_ENTITY, CONF_HEAT_PUMP_RETURN_TEMP_ENTITY, CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY)
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402

GAIN, TRIM_RATE, TRIM_MAX_K = 2.0, 0.1, 1.5     # K/kW, K/(kW*min), K
SUP, BUF = "sensor.m4_supply", "sensor.m4_buffer"
CELLS = list(itertools.product((0.04, 0.08, 0.2), (0.5, 2.0), (0.1, 0.5)))
LVL = 2.5

BASE = dict(unit="return", water0=28.0, runs=1, gap=4, off=0.0, prog=None, mcp=1.0, lag=0.0, noise=0.0,
            rung="own", cv_read=True, entity_min=25, lvl=LVL, hyst=3.0, blank=(), blank_of="meter")
ARMS = {
    # the finder's grid; `flow` adds the supply sensor
    "ret_cold": {}, "ret_warm": dict(water0=40.0), "ret_min15": dict(entity_min=15),
    "flow": dict(unit="flow"), "flow_unread": dict(unit="flow", cv_read=False),
    # sensor offset of the controlled temperature, Home Assistant's reading less the controller's own
    **{f"{n}_off{o:+d}": dict(b, off=float(o)) for n, b in
       (("ret_warm", dict(water0=40.0)), ("flow", dict(unit="flow"))) for o in (-1, 1)},
    # a fixed-speed start programme of 3 minutes, kW
    **{f"{n}_prog{p}": dict(b, prog=p) for n, b in
       (("ret_warm", dict(water0=40.0)), ("ret_cold", {}), ("flow", dict(unit="flow"))) for p in (1.5, 3.0)},
    # supply moving with the draw: half the rated flow (3.5 K/kW), 1.5 times it, a 1-minute sensor lag
    "flow_mcp0.5": dict(unit="flow", mcp=0.5), "flow_mcp1.5": dict(unit="flow", mcp=1.5),
    "flow_lag": dict(unit="flow", lag=1.0), "flow_noise": dict(unit="flow", noise=0.15),
    "ret_warm_mcp0.5": dict(water0=40.0, mcp=0.5), "ret_warm_noise": dict(water0=40.0, noise=0.15),
    # Return with the pump-loop return unread: the ladder's next rungs as `cv`
    "ret_warm_buffer": dict(water0=40.0, rung="buffer"), "ret_warm_floor-3": dict(water0=40.0, rung="floor", off=-3.0),
    # two planned runs, 1 h apart
    "ret_cold_2runs": dict(runs=2), "ret_warm_2runs": dict(water0=40.0, runs=2),
    "ret_min15_2runs": dict(entity_min=15, runs=2), "flow_2runs": dict(unit="flow", runs=2),
    "ret_cold_2runs_4h": dict(runs=2, gap=16), "ret_cold_2runs_prog3": dict(runs=2, prog=3.0),
    "flow_2runs_off-1": dict(unit="flow", runs=2, off=-1.0), "flow_2runs_off+1": dict(unit="flow", runs=2, off=1.0),
    # minutes of the run in which the meter, or the controlled temperature, reads nothing
    **{f"{n}_meter{m}": dict(b, blank=(m,)) for n, b in (("flow", dict(unit="flow")), ("ret_warm", dict(water0=40.0)))
       for m in (45, 60, 90)},
    "flow_meter60-69": dict(unit="flow", blank=tuple(range(60, 70))),
    "flow_cv60": dict(unit="flow", blank=(60,), blank_of="cv"), "ret_warm_cv60": dict(water0=40.0, blank=(60,), blank_of="cv"),
    "ret_warm_2runs_off+1": dict(water0=40.0, runs=2, off=1.0), "ret_warm_2runs_off-1": dict(water0=40.0, runs=2, off=-1.0),
}


class Coord(m4.Coord):
    def __init__(self, plan, arm, feedback):
        super().__init__(plan, feedback=feedback, water=arm["water0"])
        self.hass.states.get(m4.SET).attributes["min"] = arm["entity_min"]
        extra = {}
        if arm["unit"] == "flow" and arm["cv_read"]:
            self.hass.states._states[SUP] = FakeState(f"{arm['water0']:.2f}", unit="°C")
            extra[CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY] = SUP
        if arm["rung"] != "own":
            self.hass.states._states[BUF] = FakeState(f"{arm['water0']:.2f}", unit="°C")
            extra[CONF_BUFFER_TANK_TEMP_ENTITY] = BUF
            extra[CONF_HEAT_PUMP_RETURN_TEMP_ENTITY] = None
        self.config = EntryConfig.from_mapping({**dict(self.config), **extra})


class Pump(m4.Pump):
    """The finder's pump with a start programme, a loop flow, a sensor offset, lag and meter noise."""

    def __init__(self, coord, arm):
        super().__init__(coord, water=arm["water0"], tank=45.0, space_hyst=arm["hyst"], dhw_hyst=5.0)
        self.arm, self.t, self.started = arm, 0.0, -1e9
        self.read, self.rng = None, random.Random(7)

    def minute(self, m):
        arm, st = self.arm, self.c.hass.states
        cv = self.cv()
        self.read = cv if self.read is None or not arm["lag"] else self.read + (cv - self.read) * (1 - math.exp(-1 / arm["lag"]))
        if arm["rung"] == "buffer":
            st.get(BUF).state = f"{self.tw:.2f}"
        elif arm["rung"] == "floor":
            st.get(BUF).state = f"{self.ret() + arm['off']:.2f}"
        elif arm["unit"] == "flow" and arm["cv_read"]:
            st.get(SUP).state = f"{self.read + arm['off']:.2f}"
        super().minute(m)

    def ret_reading(self):
        return self.ret() + (self.arm["off"] if self.arm["unit"] == "return" and self.arm["rung"] == "own" else 0.0)

    def _sub(self, dt):
        was, s = self.run, self.s
        super()._sub(dt)
        self.t += dt
        if self.run and not was:
            self.started = self.t
        prog = self.arm["prog"]
        if self.run and prog and self.t - self.started < 3.0:
            self.s = prog                       # not a response to the target


# -- the laws -------------------------------------------------------------------------------------

def _cv(inp):
    """The controlled temperature as Home Assistant reads it; None where it is not read."""
    if not pa._return_unit(inp.config):
        return pa._flow_inlet_c(inp, (CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,))
    keys = pa.flow_anchor.FLOW_INLET_KEYS if LADDER[0] else (CONF_HEAT_PUMP_RETURN_TEMP_ENTITY,)
    return pa._flow_inlet_c(inp, keys)


LADDER, TRIM, OPT = [True], [False], set()


def law(held, inp, now, base, on):
    cv = _cv(inp) if on else None
    if base is None or cv is None:
        held.feedback = None
        return base
    power, rec = pa.finite_float(inp.measured_power_kw), held.feedback
    if rec is not None and pa.utc_elapsed_seconds(now, rec.seen) > pa.arbiter_record.FEEDBACK_WINDOW.total_seconds():
        rec = None
    if rec is None:
        rec = held.feedback = FeedbackRun(now, base, now)
        rec.trim = getattr(held, "spike_trim", 0.0) if "keep" in OPT else 0.0
    minutes, rec.seen = pa.utc_elapsed_seconds(now, rec.seen) / 60.0, now
    if power is None or power < pa.ran_kw(inp):             # not running: the start
        if rec.running:
            if rec.sent_c is not None and rec.sent_c < base:
                gap = rec.cv - rec.sent_c
                held.stop_gap_k = gap if held.stop_gap_k is None else min(held.stop_gap_k, gap)
            rec.running, rec.start = False, now
        if power is None or pa.utc_elapsed_seconds(now, rec.start) >= pa.FEEDBACK_START_HOLD.total_seconds():
            out = base
        else:
            out = min(base, pa._bounded(inp, "space_setpoint", pa._map_inputs(inp, now, False).floor_c) or base)
        pa._note_sent(held, rec, out, base)
        return out
    clear, lowest = pa._heating_floor_c(inp)
    error = (pa._step_kw(inp.plan, now) or 0.0) - power
    if not rec.running:
        rec.start = now                                     # the run's own first pass
    young = pa.utc_elapsed_seconds(now, rec.start) < pa.FEEDBACK_START_HOLD.total_seconds()
    if TRIM[0] and not ("hold" in OPT and young) and not ("aw" in OPT and cv <= lowest):
        rec.trim = min(max(rec.trim + (0.05 if "r05" in OPT else TRIM_RATE) * (0.0 if "db" in OPT and abs(error) <= 0.25 else 1.0) * minutes * error, -TRIM_MAX_K), TRIM_MAX_K)
        held.spike_trim = rec.trim
    rise = max(0.0, cv - rec.cv) if rec.running and "rise" in OPT else 0.0
    down = 0.0 if "young0" in OPT and young else pa.FEEDBACK_DOWN_K
    lows = [cv + rise + min(rec.trim, 0.0) - down, rec.cut_lo_c, clear, pa._setpoint_limits_c(inp)[0]]
    if held.stop_gap_k is not None and "nogap" not in OPT:
        stop = cv - held.stop_gap_k + pa.FEEDBACK_STOP_MARGIN_K
        lows.append(min(stop, cv) if "cap" in OPT else stop)
    lo, hi = max(v for v in lows if v is not None), base
    out = pa._bounded(inp, "space_setpoint", min(max(cv + GAIN * error + rec.trim, lo), max(hi, lo)),
                      pa._gate_floor_c(inp.config), lo=lo, hi=max(hi, lo))
    rec.running, rec.cv, rec.w_c = True, cv, out
    pa._note_sent(held, rec, out, base)
    return out


def cell(job):
    name, which, (ki, sm, st), ladder = job
    arm = {**BASE, **ARMS[name]}
    m4.UNIT[0], m4.ENTITY_STEP[0] = arm["unit"], st
    base, *opts = which.split(":")
    LADDER[0], TRIM[0] = ladder, base == "pi"
    OPT.update(*[o.split("+") for o in opts])
    if base in ("p", "pi"):
        pa._feedback = law
    run = [arm["lvl"]] * 8
    space = [0.0, 0.0] + run + ([0.0] * arm["gap"] + run) * (arm["runs"] - 1)
    coord = Coord(m4.build_plan(space, [0.0] * len(space)), arm, which != "open")
    m4.Pump.KI, m4.Pump.STOP_MARGIN, m4.Pump.MCP = ki, sm, arm["mcp"]
    m4.Pump.CV = "supply" if arm["unit"] == "flow" else "return"
    pump, starts, out = Pump(coord, arm), [], []
    orig, noise, minute = coord.arbiter_inputs, random.Random(11), [0]

    def inputs():
        lost = arm["blank_of"] if minute[0] in arm["blank"] else ""
        if lost == "meter":
            coord.power = None
        elif arm["noise"]:
            coord.power = max(0.0, coord.power + noise.gauss(0.0, arm["noise"]))
        ret = coord.hass.states.get(m4.RET)
        ret.state = f"{pump.ret_reading():.2f}"
        if lost == "cv":
            coord.hass.states.get(SUP if arm["unit"] == "flow" else m4.RET).state = "unavailable"
        return orig()
    coord.arbiter_inputs = inputs
    for m in range(len(space) * m4.STEP_MIN):
        before, minute[0] = pump.starts, m
        pump.minute(m)
        starts.append(pump.starts - before)
    for r in range(arm["runs"]):
        k0 = 2 + r * (8 + arm["gap"])
        mean = sum(m4.step_means(pump, k, 1) for k in range(k0 + 1, k0 + 8)) / 7
        out.append((mean, sum(starts[k0 * m4.STEP_MIN:(k0 + 8) * m4.STEP_MIN])))
    return name, which, ladder, (ki, sm, st), out, coord.hass.services.calls.__len__()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", action="append", choices=tuple(ARMS))
    ap.add_argument("--law", action="append", )
    ap.add_argument("--ladder", action="store_true", help="on Return, cv falls to the inlet ladder's next rung")
    ap.add_argument("--cells", action="store_true", help="print each cell")
    a = ap.parse_args()
    jobs = [(n, w, c, a.ladder) for n in (a.arm or ARMS) for w in (a.law or ("today", "p", "pi")) for c in CELLS]
    with mp.get_context("fork").Pool(min(4, os.cpu_count() or 1), maxtasksperchild=1) as pool:
        rows = pool.map(cell, jobs, chunksize=1)
    for key, group in itertools.groupby(rows, key=lambda r: r[:2]):
        group = list(group)
        parts = []
        for r in range(len(group[0][4])):
            means, starts = [g[4][r][0] for g in group], [g[4][r][1] for g in group]
            parts.append(f"run{r + 1} mean_kw={min(means):.2f}..{max(means):.2f} outside={sum(abs(m - LVL) > 0.25 for m in means)}"
                         f" starts={min(starts)}..{max(starts)} cells_gt1={sum(s > 1 for s in starts)}")
        total = [sum(x[1] for x in g[4]) for g in group]
        extra = "" if len(parts) == 1 else f" | both: cells with >1 extra start={sum(t - len(parts) > 1 for t in total)} max_extra={max(total) - len(parts)}"
        print(f"RESULT {key[0]:22s} {key[1]:24s} " + " | ".join(parts) + extra)
        if a.cells:
            for g in group:
                print("#  ", g[3], [(round(m, 2), s) for m, s in g[4]])


if __name__ == "__main__":
    main()
