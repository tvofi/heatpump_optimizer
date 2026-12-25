"""r12_charge_flag.py: does the one flag for "a hot-water charge runs" read what the pump does, on every kind of install?

Metric: RESULT flags wrong_solves= solves (one at each step's end) whose ``dhw_charge_under_way`` differs from the
    synthetic pump's own charge, over m4_drop.py's cells and those below; wrong_else= the same without the
    ``later_both`` cells. RESULT lines per install row: energy, the tank's lowest and last temperature, the kelvin hours
    under 40 degC, and cost= electricity less the heat left in the stores and given to the rooms at its COP, kWh.
Command (repository root): PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_charge_flag.py [--against <the output at another tree>]
    ``--against`` prints each install row that moved, and exits 1 on a row with more kelvin hours or a higher cost.
Null control: the ``steady`` cells, where no hot water is planned or made, count 0; the same tree twice moves 0 rows.
Plan and pump are fixed per cell: what the solver does with the flag is not in here.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import itertools
import multiprocessing as mp
import re
import sys
from types import SimpleNamespace as NS

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_drop as d  # noqa: E402
from harness import FakeState  # noqa: E402

m4, D, B, H = d.m4, d._DHW, d._BOTH, "Heating"
TWO = {"options": [D, B]}
FULL_H, NIL_K = 40.0, 0.005


def later(k, n, draw, **more):
    """A charge, ``k`` steps of heating, then ``n`` steps with hot water again."""
    return [1.5] * (k + 1 + n), [2] + [0] * k + [2] * n, 40.0, B, False, None, {"draw": draw, **more}


CELLS = {
    "later_both_2h": later(8, 4, 0.05, **TWO), "later_both_5h": later(20, 4, 0.05, **TWO), "later_heating_5h": later(20, 4, 0.05),
    "shower_in_charge": ([1.5] * 8, [2] * 8, 42.0, B, False, None, {"shower": (12, 22, 6.0), **TWO}),
    "shower_heating": ([1.5] * 8, [2] * 8, 42.0, H, False, None, {"shower": (12, 22, 6.0)}),
    "crosses_start": ([1.5] * 8, [0, 2, 2, 2, 2, 2, 2, 0], 43.6, H, False, None, {"draw": 0.25}),
    "crosses_start_both": ([1.5] * 8, [0, 2, 2, 2, 2, 2, 2, 0], 43.6, B, False, None, {"draw": 0.25, **TWO}),
    "later_both_fall": later(16, 6, 0.25, **TWO), "later_both_fall_long": later(30, 6, 0.15, **TWO),
    "gap_no_pass": ([1.5] * 8, [2] * 8, 40.0, B, False, None, {"draw": 0.6, **TWO}),
    "steady": ([1.5] * 6, [0] * 6, 46.0, H, False, None, {}),
}
SELECTS = {"three": {}, "no_heating": TWO, "both_only": {"options": [B]}, "none": {"select": False}}
PROBES = ("exact", "coarse", "none", "no_hysteresis")
EVIDENCE = ("unsettled", "follows", "duty")
SETPOINTS = ("written", "unwritten")
#   the plan, the tank, and whether a charge runs as it begins
DAYS = {
    "cold": ([1.5] * 8, [0, 2, 2, 2, 0, 0, 0, 0], 40.0, False), "warm": ([1.5] * 8, [0, 2, 2, 2, 0, 0, 0, 0], 45.0, False),
    "crossing": ([1.5] * 8, [0, 2, 2, 2, 2, 2, 0, 0], 43.6, False), "running": ([0] + [1.5] * 7, [0, 2, 2, 0, 0, 0, 0, 0], 40.0, True),
    "twice": ([1.5] * 14, [2, 2] + [0] * 8 + [2, 2, 2, 0], 41.0, False),
}


def install(pump, more):
    """The cell's install, put on the coordinator before its first pass."""
    config = dict(pump.c.config)
    if not more.get("select", True):
        config.pop(d.const.CONF_HEAT_PUMP_MODE_ENTITY, None)
    if more.get("setpoint") == "unwritten":
        config.pop(d.const.CONF_DHW_SETPOINT_ENTITY, None)
    if more.get("probe_kind") == "coarse":
        config[d.const.CONF_DHW_TEMP_ENTITY] = "sensor.coarse"
    if more.get("evidence") == "duty":
        config[d.const.CONF_HEAT_PUMP_DUTY_ENTITY] = "sensor.duty"
    if more.get("probe_kind") == "no_hysteresis":
        pump.c.state.dhw_start_hysteresis_k = None
    pump.c.config = d.EntryConfig.from_mapping(config)


def job(todo):
    """One cell: its line, with the flag's misses and the plant's sums."""
    name, spec, klass = todo
    d.OPEN[name], more = spec, spec[6]
    flags, sums, orig = [], {"low": 99.0, "short": 0.0, "end": 0.0, "tw": 0.0, "room": 0.0}, m4.Pump.minute

    def minute(self, m):
        states = self.c.hass.states
        if m == 0:
            install(self, more)
            sums["t0"], sums["tw0"] = self.tank, self.tw
        if m % 5 == 0:
            states.set("sensor.coarse", FakeState(f"{round(self.tank * 2) / 2:.1f}", unit="°C"))
        states.set("sensor.duty", FakeState("dhw" if self.dhw_run else "space" if self.run else "idle"))
        if "shower" in more:
            begin, end, kw = more["shower"]
            self.DRAW_KW = kw if begin <= m < end else 0.0
        orig(self, m)
        sums["low"], sums["end"], sums["tw"] = min(sums["low"], self.tank), self.tank, self.tw
        sums["short"] += max(0.0, FULL_H - self.tank) / 60
        sums["room"] += self.UA * (self.tw - m4.ROOM_C) / 60
        if (m + 1) % m4.STEP_MIN == 0:
            mode = d.pump_mode.capability(getattr(d.pa._slot_state(self.c.arbiter_inputs(), "mode"), "state", None))
            got = d.duty_switch.solve_fields(d.duty_switch.record_for(self.c), d._S(), NS(mode=mode, mode_observed=mode.known), self.c.action)
            flags.append((bool(got["state"].dhw_charge_under_way), bool(self.dhw_run)))
    m4.Pump.minute = minute
    line = d.case((name, "today", klass))
    dhw, space = (float(re.search(rf"{k}_kwh=([\d.]+)", line)[1]) for k in ("dhw", "space"))
    pump = m4.Pump
    cost = (dhw + space - (sums["end"] - sums["t0"]) * pump.C_T / 60 / pump.COP_DHW
            - ((sums["tw"] - sums["tw0"]) * pump.C_W / 60 + sums["room"]) / pump.COP)
    return (f"RESULT {name} {klass} dhw_kwh={dhw:.2f} space_kwh={space:.2f} low={sums['low']:.1f} end={sums['end']:.1f} "
            f"short_kh={sums['short']:.3f} cost={cost:.3f} wrong={sum(a != b for a, b in flags)}/{len(flags)}")


def rows():
    """Every install row: mode select x tank probe x evidence x set-point entity x day."""
    out = []
    for sel, probe, ev, sp, day in itertools.product(SELECTS, PROBES, EVIDENCE, SETPOINTS, DAYS):
        space, dhw, tank, charging = DAYS[day]
        more = {"draw": 0.25, "evidence": ev, "setpoint": sp, "probe_kind": probe, "probe": probe != "none", **SELECTS[sel]}
        mode = B if charging or sel in ("both_only", "none") else D if sel == "no_heating" else H
        out.append((f"{sel}/{probe}/{ev}/{sp}/{day}", (space, dhw, tank, mode, charging, None, more), "follows" if ev == "follows" else "unsettled"))
    return out


def read(line, key):
    return float(re.search(rf"\b{key}=(-?[\d.]+)", line)[1])


def against(path, now):
    """The install rows that moved from ``path``'s, the worse ones marked; how many are worse."""
    with open(path, encoding="utf-8") as f:
        was = {line.split()[1]: line.strip() for line in f if line.startswith("RESULT ") and "/" in line.split()[1]}
    worse = moved = 0
    for line in now:
        name, old = line.split()[1], was[line.split()[1]]
        if old.split(" wrong=")[0] == line.split(" wrong=")[0]:
            continue
        bad = read(line, "short_kh") > read(old, "short_kh") + NIL_K or read(line, "cost") > read(old, "cost") + NIL_K
        moved, worse = moved + 1, worse + bad
        print(f"{'WORSE' if bad else 'moved'} {name}\n    was {old.split(' ', 3)[3]}\n    now {line.split(' ', 3)[3]}")
    wrong = [sum(read(line, "wrong") for line in lines) for lines in (was.values(), now)]
    print(f"RESULT against rows={len(now)} moved={moved} worse={worse} wrong_before={wrong[0]:.0f} wrong_now={wrong[1]:.0f}")
    return worse


if __name__ == "__main__":
    flag_jobs = [(n, c, k) for n, c in {**d.OPEN, **CELLS}.items() for k in ("unsettled", "follows")]
    with mp.get_context("fork").Pool(min(4, os.cpu_count() or 1), maxtasksperchild=1) as pool:
        cells = pool.map(job, flag_jobs, chunksize=1)
        table = pool.map(job, rows(), chunksize=1)
    print("\n".join(cells + table))
    solves = sum(int(line.rsplit("/", 1)[1]) for line in cells)
    print(f"RESULT flags wrong_solves={sum(read(c, 'wrong') for c in cells):.0f} of={solves} "
          f"wrong_else={sum(read(c, 'wrong') for c in cells if 'later_both' not in c):.0f}")
    if "--against" in sys.argv:
        sys.exit(1 if against(sys.argv[sys.argv.index("--against") + 1], table) else 0)
