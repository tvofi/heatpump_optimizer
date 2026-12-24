# What draw_range.fold learns from a cycle that holds a rest of the energy rule (m4_done.py), today and with the rest named.
#
# Each case folds 12 runs on a pump of 1.0 to 5.0 kW with 0.1 kW of standby, a run being its listed cycles and a pause of PAUSE.
# A cycle: the write as it opens (heat or gate), the kW booked, the kW the meter reads as it closes, and its rest: "" (none),
#   part (a rest and heating in one cycle), whole (at rest throughout).
# Metric: the learned idle draw, the draw that counts as running, the samples in the window, and the approach's readings.
# `now`: part moves the approach's run clock alone; whole does so and is an idle reading. Null control: cases without a rest.
# Command: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/m4_fold.py
import os
import sys
from types import SimpleNamespace as N

sys.path[:0] = [os.path.join(os.getcwd(), "tests"), os.path.join(os.getcwd(), "tests/hastub")]
from harness import FakeState  # noqa: E402,F401  (puts the integration on the path)
from heatpump_optimizer import draw_range as dr  # noqa: E402

P = N(min_electrical_power=1.0, max_electrical_power=5.0)
WRITE = {"heat": N(written_c=34.0, gate_c=20.0, ceiling_c=45.0), "gate": N(written_c=20.0, gate_c=20.0, ceiling_c=45.0)}
CASES = {
    "no rest": (8, [("heat", 1.6, 5.0, ""), ("heat", 1.6, 5.0, "")]),
    "whole rests": (8, [("heat", 1.6, 5.0, ""), ("gate", 1.6, 0.1, "whole")]),
    "restart in the cycle, short pauses": (0, [("heat", 1.6, 5.0, ""), ("gate", 1.6, 5.0, "part")]),
    "restart in the cycle, long pauses": (8, [("heat", 1.6, 5.0, ""), ("gate", 1.6, 5.0, "part")]),
    "rest in the cycle, standby 0.3": (0, [("heat", 1.6, 5.0, ""), ("heat", 1.6, 0.3, "part")]),
    "the same at the booked floor": (8, [("heat", 1.0, 0.3, "part")]),
}


def fold(draw, cycle, at, named):
    write, booked, kw, rest = cycle
    span = dr.Span(at, at + 1800.0)
    if named and rest:
        dr.note_approach(draw, None, (booked, 0.0), P, span, sample=False)
        if rest == "whole":
            draw.observe_idle(kw)
        return
    dr.fold(draw, kw, (booked, 0.0), P, frozen=False, distorted=False, defrost=False, command=WRITE[write], span=span)


for name, (pause, cycles) in CASES.items():
    for named in (False, True):
        draw, at = dr.DrawRange(), 0.0
        for cycle in (cycles + [("gate", 0.0, 0.1, "")] * pause) * 12:
            fold(draw, cycle, at, named)
            at += 1800.0
        entry = [round(v, 1) for b in draw.approach.entry for v in b]
        print(f"RESULT {name:36s} {'now ' if named else 'main'} idle={draw.idle_kw()} running_from={dr.meter_on_kw(draw, P):.3f}"
              f" window={len(draw.samples)} lowest={min((d for d, _a in draw.samples), default=None)} approach={len(entry)}x{sorted(set(entry))}")
