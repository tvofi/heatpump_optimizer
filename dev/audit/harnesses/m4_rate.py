# Companion to m4_arms.py: the power-feedback loop on meters that report every N minutes, on change
# only, or that go away, on the same synthetic pump, the same 12 cells and the same booked 2.5 kW.
#
# Metric: compressor starts inside one planned run of 8 steps, per cell, and the mean measured kW of
#   its steps from the second one on (outside = more than 0.25 kW off the booked level).
# Command (from the repository root):
#   PYTHONPATH=tests/hastub python3 dev/audit/harnesses/m4_rate.py [--arm NAME] [--meter NAME] [--phases] [--check]
# Meters: each1 every minute; holdN every N minutes, the entity keeping the old value in between;
#   goneN every N minutes, unavailable in between; change on a move of more than 50 W; outA-B
#   every minute but for the minutes A to B; paceA-B every minute, every five between the minutes A and B.
# --phases: each holdN and goneN at every minute its report can fall on, the worst of them per cell.
# --check: exit 1 where a cell starts more often than LIMITS has it. LIMITS is a record, not a reading of
#   the code: per cell the higher of the starts at main 29be5a7849 and of the one-minute meter's when it
#   was set, and main's alone where the meter goes unread between its reports, or keeps its value for
#   two minutes or more on a return target or three on a flow one. One outage, or a change of pace, may cost
#   one start more than main's.
# Null control: meter each1 equals m4_arms.py --law today but for the 20 W of meter noise added here.
# Expected at main 29be5a7849, most starts in a cell, flow / return: each1 11/2, hold5 9/2, gone5 4/1.
import argparse
import itertools
import os
import random
import sys
from datetime import timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m4_arms as arms  # noqa: E402
import m4_effect as m4  # noqa: E402
from harness import FakeState  # noqa: E402

METERS = ("each1", "hold2", "gone2", "hold3", "hold4", "hold5", "hold6", "hold10", "gone3", "gone4", "gone5", "gone6", "gone10",
          "change", "out60-70", "out60-90", "pace60-100")
UNITS = ("flow", "ret_warm", "ret_cold")
METER = "sensor.m4_power"
CLOCK = [m4.T0]


def _reader(hass, config, make=arms.pa._reader):
    """The arbiter's reader on the simulated clock, by which it judges a stamp's age."""
    reader = make(hass, config)
    reader._now = lambda: CLOCK[0]
    return reader


arms.pa._reader = _reader


def reading(meter, m, drawn, last, phase=None):
    """``(what the entity reads in minute m, whether it reported then)``; ``last`` is its value before, ``phase``
    the minute of its interval a holdN or goneN reports in, the middle one by default."""
    if meter.startswith("change"):
        by = float(meter[6:] or 0.05)
        return (drawn, True) if last is None or abs(drawn - last) > by - 1e-9 else (last, False)
    if meter.startswith("out"):
        a, b = map(int, meter[3:].split("-"))
        return (None, False) if a <= m < b else (drawn, True)
    if meter.startswith("pace"):
        a, b = map(int, meter[4:].split("-"))
        return (drawn, True) if m % (5 if a <= m < b else 1) == 0 else (last, False)
    n = int(meter[4:])
    if m % n == (n // 2 if phase is None else phase % n):
        return drawn, True
    return (last if meter.startswith("hold") else None), False


def stamped(old, value, now, unit):
    """A report of ``value`` at ``now`` on the state ``old``, with Home Assistant's stamps: ``last_updated`` moves with the value only."""
    same = old is not None and old.state == value and old.last_updated is not None
    return FakeState(value, unit=unit, last_updated=old.last_updated if same else now, last_reported=now)


def run(unit, meter, cell, phase=None, water="each1", idle=0.0, space=None, log=None, feedback=True):
    """One planned run in one cell: ``(mean kW from its second step, starts)``. ``water``: how the return sensor reports, as ``meter``;
    ``idle`` kW drawn at a standstill, whose noise keeps the meter from repeating a value. ``space``: another plan, kW per
    step; ``log`` takes ``(starts, kW, kW to the rooms)`` a minute; ``feedback``: the loop's option."""
    arm = {**arms.BASE, **arms.ARMS[unit]}
    ki, margin, step = cell
    m4.UNIT[0], m4.ENTITY_STEP[0] = arm["unit"], step
    space = space or [0.0, 0.0] + [arm["lvl"]] * 8
    coord = arms.Coord(m4.build_plan(space, [0.0] * len(space)), arm, feedback)
    m4.Pump.KI, m4.Pump.STOP_MARGIN, m4.Pump.MCP = ki, margin, arm["mcp"]
    m4.Pump.CV = "supply" if arm["unit"] == "flow" else "return"
    pump, orig, noise = arms.Pump(coord, arm), coord.arbiter_inputs, random.Random(5)
    now, wet = {"m": 0, "seen": -1, "value": None, "held": None}, [None]

    def inputs():
        m = now["m"]
        CLOCK[0] = m4.T0 + timedelta(minutes=m, seconds=20)
        if now["seen"] != m:  # one report a minute at most, however often the pass asks
            drawn, at, st = max(0.0, coord.power + idle + noise.gauss(0.0, 0.02)), m4.T0 + timedelta(minutes=m, seconds=10), coord.hass.states
            now["seen"], (now["value"], new) = m, reading(meter, m, drawn, now["held"], phase)
            if new:
                now["held"] = now["value"]
            if new or now["value"] is None:
                st.set(METER, stamped(st.get(METER), "unavailable" if now["value"] is None else str(now["value"]), at, "kW"))
            ret, new = reading(water, m, round(pump.ret_reading(), 2), wet[0], phase)
            if wet[0] is not None:
                st.get(m4.RET).state = f"{wet[0]:.2f}"  # the pump put the water's own value there
            if new or wet[0] is None:
                wet[0] = ret if new else round(pump.ret_reading(), 2)
                st.set(m4.RET, stamped(st.get(m4.RET), f"{wet[0]:.2f}", at, "°C"))
        coord.power = now["value"]
        return orig()
    coord.arbiter_inputs = inputs
    for now["m"] in range(len(space) * m4.STEP_MIN):
        before = pump.starts
        pump.minute(now["m"])
        if log is not None:
            log.append((pump.starts - before, pump.s if pump.run else 0.0, pump.UA * (pump.tw - m4.ROOM_C)))
    return sum(m4.step_means(pump, k, 1) for k in range(3, 10)) / 7, pump.starts


#: Starts allowed per cell, in the order of ``arms.CELLS``, by (unit, how the meter goes away): see the header.
LIMITS = {
    ("flow", ""): (6, 6, 4, 5, 7, 7, 2, 2, 8, 8, 1, 1),
    ("flow", "late"): (6, 6, 5, 5, 8, 8, 3, 4, 10, 10, 1, 1),
    ("flow", "gone"): (4, 3, 1, 1, 4, 3, 1, 1, 1, 1, 1, 1),
    ("flow", "pace"): (6, 6, 5, 5, 8, 8, 3, 3, 9, 8, 1, 1),
    ("flow", "out"): (4, 3, 2, 2, 4, 3, 2, 2, 2, 2, 2, 2),
    ("ret_warm", ""): (2, 2, 1, 1, 2, 2, 1, 1, 2, 2, 1, 1),
    ("ret_warm", "gone"): (1,) * 12,
    ("ret_warm", "late"): (1, 1, 1, 1, 1, 1, 1, 1, 2, 2, 1, 1),
    ("ret_warm", "out"): (2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2),
    ("ret_cold", ""): (2, 2, 1, 1, 2, 2, 1, 1, 2, 2, 1, 1),
    ("ret_cold", "gone"): (1,) * 12,
    ("ret_cold", "late"): (1, 1, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1),
    ("ret_cold", "out"): (2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2),
}


def allowed(unit, meter):
    """The recorded limit of each cell."""
    if meter.startswith("hold") and int(meter[4:]) >= (3 if unit == "flow" else 2):
        return LIMITS[unit, "late"]
    return LIMITS[unit, next((v for k, v in (("gone", "gone"), ("out", "out"), ("pace", "pace" if unit == "flow" else "out")) if meter.startswith(k)), "")]


def phases(meter, every):
    """The phases to run ``meter`` at: the default one, or with ``every`` each minute of its interval."""
    return range(int(meter[4:])) if every and meter[:4] in ("hold", "gone") else (None,)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", action="append", choices=UNITS)
    ap.add_argument("--meter", action="append", choices=METERS)
    ap.add_argument("--phases", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    over = 0
    for unit, meter in itertools.product(a.arm or UNITS, a.meter or METERS):
        rows = [[run(unit, meter, cell, p) for p in phases(meter, a.phases)] for cell in arms.CELLS]
        kw = [max((k for k, _s in r), key=lambda k: abs(k - arms.LVL)) for r in rows]
        starts = [max(s for _k, s in r) for r in rows]
        note = ""
        if a.check and any(s > n for s, n in zip(starts, allowed(unit, meter))):
            over, note = over + 1, f"  OVER {allowed(unit, meter)}"
        print(f"RESULT {unit:9s}{meter:9s} mean_kw={min(kw):.2f}..{max(kw):.2f}"
              f" outside={sum(abs(k - arms.LVL) > 0.25 for k in kw):2d} starts={starts}{note}", flush=True)
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
