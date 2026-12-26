"""r12_charge_flag.py: does the one flag for "a hot-water charge runs" read what the pump does, on every kind of install?

Metric: RESULT flags wrong_solves= solves (one at each step's end) whose ``dhw_charge_under_way`` differs from the
    synthetic pump's own charge, over m4_drop.py's cells and those below; wrong_else= the same without the
    ``later_both`` cells. RESULT lines per install row: energy; heat= given to the rooms, kWh; tw_min= lowest circuit
    water after the first hour, degC; the tank's lowest and last temperature; short_kh= kelvin hours under 40 degC; and
    one= the one number a row is judged on: the bill at one price a kWh, plus the room's comfort terms with the
    product's weights, less the end heat of tank, circuit and room at what it costs to make again.
    The room is the default house, losing the heat the plan books, so a plan served in full holds it at its target.
Command (repository root): PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_charge_flag.py [--against <the output at another tree>]
    ``--against`` prints each install row that moved, and exits 1 on a row with more kelvin hours or a higher ``one``.
    ``--orders`` instead solves with the flag up and down on a tank between its start temperature and its set-point:
    RESULT orders up= down= cells whose first step buys hot water.
Null control: the ``steady`` cells, where no hot water is planned or made, count 0; the same tree twice moves 0 rows.
Plan and pump are fixed per cell: what the solver does with the flag is in ``--orders`` alone.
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

from heatpump_optimizer import const, optimizer as product  # noqa: E402

m4, D, B, H = d.m4, d._DHW, d._BOTH, "Heating"
TWO = {"options": [D, B]}
FULL_H, NIL_K, NIL_ONE = 40.0, 0.005, 0.0005
TARGET_C, ROOM_KWH_K, LOSS_KW_K = m4.ROOM_C, const.DEFAULT_HOUSE_THERMAL_MASS, const.DEFAULT_HOUSE_HEAT_LOSS_COEFFICIENT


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
#   how a tank probe reads: K under the tank, minutes between two readings, its step, K; ``None`` where there is none
PROBES = {"exact": None, "coarse": (0.0, 5, 0.5), "poll5": (0.0, 5, 0.1), "low_0.5": (0.5, 1, 0.1), "none": None, "no_hysteresis": None}
EVIDENCE = ("unsettled", "follows", "duty")
SETPOINTS = ("written", "unwritten")
#   the plan, the tank, and whether a charge runs as it begins
DAYS = {
    "cold": ([1.5] * 8, [0, 2, 2, 2, 0, 0, 0, 0], 40.0, False), "warm": ([1.5] * 8, [0, 2, 2, 2, 0, 0, 0, 0], 45.0, False),
    "crossing": ([1.5] * 8, [0, 2, 2, 2, 2, 2, 0, 0], 43.6, False), "running": ([0] + [1.5] * 7, [0, 2, 2, 0, 0, 0, 0, 0], 40.0, True),
    "twice": ([1.5] * 14, [2, 2] + [0] * 8 + [2, 2, 2, 0], 41.0, False),
    "two_runs": ([1.5] * 28, [2] * 3 + [0] * 13 + [2] * 6 + [0] * 6, 41.0, False),
    "next_run": ([1.5] * 24, [2] * 3 + [0] * 5 + [2] * 6 + [0] * 10, 41.0, False),
}


def install(pump, more):
    """The cell's install, put on the coordinator before its first pass."""
    config = dict(pump.c.config)
    if not more.get("select", True):
        config.pop(d.const.CONF_HEAT_PUMP_MODE_ENTITY, None)
    if more.get("setpoint") == "unwritten":
        config.pop(d.const.CONF_DHW_SETPOINT_ENTITY, None)
    if PROBES.get(more.get("probe_kind")):
        config[d.const.CONF_DHW_TEMP_ENTITY] = "sensor.probe"
    if more.get("evidence") == "duty":
        config[d.const.CONF_HEAT_PUMP_DUTY_ENTITY] = "sensor.duty"
    if more.get("probe_kind") == "no_hysteresis":
        pump.c.state.dhw_start_hysteresis_k = None
    pump.c.config = d.EntryConfig.from_mapping(config)


def job(todo):
    """One cell: its line, with the flag's misses and the plant's sums."""
    name, spec, klass = todo
    d.OPEN[name], more = spec, spec[6]
    flags, orig, orig_sub = [], m4.Pump.minute, m4.Pump._sub
    sums = {"low": 99.0, "short": 0.0, "kwh": 0.0, "heat": 0.0, "room": TARGET_C, "comfort": 0.0, "tw_min": 99.0}
    need_kw = m4.Pump.COP * sum(spec[0]) / len(spec[0])

    def sub(self, dt):
        """One integration step of the plant, its sums and the room's, on the same explicit step."""
        given_kw = self.UA * (self.tw - m4.ROOM_C)
        orig_sub(self, dt)
        hours, gap = dt / 60, sums["room"] - TARGET_C
        sums["kwh"] += ((self.s if self.run else 0.0) + (self.DHW_KW if self.dhw_run else 0.0)) * hours
        sums["heat"] += given_kw * hours
        sums["room"] += (given_kw - need_kw - LOSS_KW_K * gap) * hours / ROOM_KWH_K
        below, above = max(0.0, const.DEFAULT_MIN_TEMP - sums["room"]), max(0.0, sums["room"] - const.DEFAULT_MAX_TEMP)
        sums["comfort"] += const.DEFAULT_COMFORT_WEIGHT * dt / m4.STEP_MIN * (
            10.0 * below ** 2 + 5.0 * above ** 2 + product._COMFORT_FLOOR_L1 * below + product._COMFORT_PULL_SINGLE_ZONE * gap ** 2)

    def minute(self, m):
        states = self.c.hass.states
        if m == 0:
            install(self, more)
            sums["t0"], sums["tw0"], sums["pump"] = self.tank, self.tw, self
        under, every, grid = PROBES.get(more.get("probe_kind")) or (0.0, 1, 0.1)
        if m % every == 0:
            states.set("sensor.probe", FakeState(f"{round((self.tank - under) / grid) * grid:.1f}", unit="°C"))
        states.set("sensor.duty", FakeState("dhw" if self.dhw_run else "space" if self.run else "idle"))
        if "shower" in more:
            begin, end, kw = more["shower"]
            self.DRAW_KW = kw if begin <= m < end else 0.0
        orig(self, m)
        sums["low"], sums["tw_min"] = min(sums["low"], self.tank), min(sums["tw_min"], self.tw) if m > 60 else 99.0
        sums["short"] += max(0.0, FULL_H - self.tank) / 60
        if (m + 1) % m4.STEP_MIN == 0:
            mode = d.pump_mode.capability(getattr(d.pa._slot_state(self.c.arbiter_inputs(), "mode"), "state", None))
            got = d.duty_switch.solve_fields(d.duty_switch.record_for(self.c), d._S(), NS(mode=mode, mode_observed=mode.known), self.c.action)
            flags.append((bool(got["state"].dhw_charge_under_way), bool(self.dhw_run)))
    m4.Pump.minute, m4.Pump._sub = minute, sub
    line = d.case((name, "today", klass))
    dhw, space = (float(re.search(rf"{k}_kwh=([\d.]+)", line)[1]) for k in ("dhw", "space"))
    pump = sums["pump"]
    end = ((pump.tank - sums["t0"]) * pump.C_T / 60 / pump.COP_DHW
           + ((pump.tw - sums["tw0"]) * pump.C_W / 60 + (sums["room"] - TARGET_C) * ROOM_KWH_K) / pump.COP)
    return (f"RESULT {name} {klass} dhw_kwh={dhw:.2f} space_kwh={space:.2f} heat={sums['heat']:.2f} tw_min={sums['tw_min']:.1f} "
            f"low={sums['low']:.1f} end={pump.tank:.1f} short_kh={sums['short']:.3f} one={sums['kwh'] - end + sums['comfort']:.4f} "
            f"wrong={sum(a != b for a, b in flags)}/{len(flags)}")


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
        bad = read(line, "short_kh") > read(old, "short_kh") + NIL_K or read(line, "one") > read(old, "one") + NIL_ONE
        moved, worse = moved + 1, worse + bad
        print(f"{'WORSE' if bad else 'moved'} {name}\n    was {old.split(' ', 3)[3]}\n    now {line.split(' ', 3)[3]}")
    wrong = [sum(read(line, "wrong") for line in lines) for lines in (was.values(), now)]
    print(f"RESULT against rows={len(now)} moved={moved} worse={worse} wrong_before={wrong[0]:.0f} wrong_now={wrong[1]:.0f}")
    return worse


def order(todo):
    """The hot water the plan buys on its first step, kW, with the flag as ``todo`` has it."""
    price, hour, tank, flag = todo
    from datetime import datetime

    from profiles import house, prices, solve_inputs, weather
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    start, cfg = datetime(2026, 1, 15, hour), house()
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled, params.dhw_setpoint = True, 55.0
    solver = product.HeatPumpOptimizer(ThermalModel(params), product.OptimizationConfig(
        horizon_hours=24, time_step_minutes=15, target_temp=cfg["target_temperature"],
        min_temp=cfg["min_temperature"], max_temp=cfg["max_temperature"]))
    outdoor, wind, rain, sun = weather("winter_mild", start)
    state = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(outdoor[0]), dhw_temperature=tank,
                         dhw_hours_since_legionella=20.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
                         buffer_tank_temperature=40.0)
    state.dhw_start_hysteresis_k, state.dhw_charge_under_way = 5.0, flag
    result = solver.optimize(inputs=solve_inputs(initial_state=state, prices=prices(price, start), outdoor_temps=outdoor,
                                                 wind_speeds=wind, precipitation=rain, solar_radiation=sun, start_time=start))
    return float(result.dhw_power_schedule[0])


if __name__ == "__main__":
    if "--orders" in sys.argv:
        cells = list(itertools.product(("winter_typical", "winter_extreme", "shoulder"), (0, 4, 6, 11, 15, 22), (54.0, 52.0, 50.5)))
        with mp.get_context("fork").Pool(min(4, os.cpu_count() or 1)) as pool:
            up, down = (pool.map(order, [(*c, flag) for c in cells]) for flag in (True, False))
        print(f"RESULT orders up={sum(kw > 0 for kw in up)} down={sum(kw > 0 for kw in down)} of={len(cells)}")
        sys.exit(0)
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
