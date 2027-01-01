"""V2 for D16-s2-01, -04, -74 and the supply call counts of -03. Own metrics, counts on a frozen clock, exact.
Run from the seat worktree: PYTHONPATH=tests/hastub python3 $HOME/verify-D16-2/v_01_04_74.py [--fix]
-01 freq_delay_min: mean minutes, from a step boundary that changes the duty, until the frequency entity holds the map's answer for the new
    step's booked kW, over 6 ordered duty pairs x 6 cycle phases, capped at the 30 min observed. null: pairs that keep the duty.
-04 dis_delay_min: the same delay of the disinfection switch's ON from the start of a booked cycle step. null: hot water before.
-74 stale_seconds: seconds after a boundary in which the tank set-point is not the step's own target, by timer order and gap.
--fix: -01 an owned mode zeroes no channel; -04 the guard reads the select now."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
from dataclasses import replace
FIX = "--fix" in sys.argv
if FIX:
    real = Coord._commanded_split
    def split(self):
        was = self._pump_signals
        self._pump_signals = replace(was, mode_observed=was.mode_observed and not was.mode_owned)
        try:
            return real(self)
        finally:
            self._pump_signals = was
    Coord._commanded_split = split
K = {"space": (2.0, 0.0), "dhw": (0.0, 2.6), "both": (1.6, 1.6), "full": (3.0, 0.0)}
PAIRS = [("space", "dhw"), ("dhw", "space"), ("space", "both"), ("dhw", "both"), ("both", "space"), ("both", "dhw")]
NULL = [("space", "full"), ("full", "space"), ("dhw", "dhw")]


def freq(p, q, phase):
    w = World([K[p]] * 3 + [K[q]] * 3, phase=phase, extra={"compressor_freq_entity": FQ, "freq_control_mode": "control"}, mode="DHW" if p == "dhw" else "Heating")
    for hz in range(20, 101, 2):
        for _ in range(40):
            w.c._learned.observe_frequency(float(hz), hz / 20.0, 20.0, 100.0)
    due = w.c._learned.freq_map.recommend(sum(K[q]), 20.0, 100.0)
    w.run(75)
    wrong = w.wrong(45, 75, lambda s, t: abs(float(s[FQ]) - due) <= 1.0)
    return wrong, float(w.trace[-1][1][FQ]), due


tot = []
for name, pairs in (("freq", PAIRS), ("freq_null", NULL)):
    vals = []
    for p, q in pairs:
        v = [freq(p, q, ph) for ph in (0, 5, 10, 15, 20, 25)]
        vals += [x[0] for x in v]
        print(f"CELL {name} {p}->{q} delay by phase={[round(x[0], 1) for x in v]} due={v[0][2]:.0f} last={v[0][1]:.0f}")
    print(f"RESULT {name}_delay_min={sum(vals) / len(vals):.2f} min\nRESULT {name}_late_over_5={sum(x > 5 for x in vals)} of {len(vals)}\nRESULT {name}_worst={max(vals):.1f} min")
    if name == "freq":
        print(f"RESULT freq_delay_drop_worst={(sum(vals) - max(vals)) / (len(vals) - 1):.2f} min")
LEG = "legionella"
for name, pre in (("dis", "space"), ("dis_null", "dhw")):
    for every in (30, 60):
        vals = []
        for ph in range(0, every, 5):
            w = World([K[pre]] * 2 + [K["dhw"]] * 4 + [(0, 0)], phase=ph, every=every, reasons=["", ""] + [LEG] * 4 + [""], dhw_dis=True, mode="DHW" if pre == "dhw" else "Heating")
            if FIX:
                w.c._legionella._dhw_blocked = lambda w=w: not pump_mode.capability(w.val(MO)).dhw
            w.run(90)
            vals.append(w.wrong(30, 90, lambda s, t: s[DI] == "on"))
        print(f"CELL {name} every={every} delay by phase={[round(v, 1) for v in vals]}")
        print(f"RESULT {name}_delay_min_{every}={sum(vals) / len(vals):.2f} min\nRESULT {name}_worst_{every}={max(vals):.1f} min")
for name, seq, rs, t, good in (("exit", [K["dhw"]] * 2 + [K["space"]] * 2, [LEG, LEG, "", ""], 30, 50), ("enter", [K["space"]] * 2 + [K["dhw"]] * 2, ["", "", LEG, LEG], 30, 60),
                               ("exit_dhw", [K["dhw"]] * 4, [LEG, LEG, "", ""], 30, 50)):
    for a, s in ((0, 0), (5, 35), (35, 5), (59, 0)):
        w = World(seq, reasons=rs, a=a, s=s, phase=10).run(60)
        bad = w.wrong(t, 60, lambda st, _: abs(float(st[DH]) - good) < .5)
        ref = min(a, s) if a > s else a
        print(f"CELL stale {name} arb@{a}s sup@{s}s wrong_seconds={60 * bad:.0f} trace={[(round(x, 2), y[DH]) for x, y in w.trace if 29.5 < x < 31.5]}")
        tot.append(60 * bad)
        if name == "exit":
            sup = [c for c in w.calls if c[1] == SW]
print(f"RESULT stale_seconds_worst={max(tot):.0f} s\nRESULT stale_seconds_mean={sum(tot) / len(tot):.1f} s")
ins = out = 0
for ph in (0, 10, 20):
    w = World([K["space"], (0, 0), K["dhw"], (0, 0), K["both"], (0, 0)], phase=ph).run(90)
    for c in w.calls:
        if c[1] == SW:
            ins, out = ins + (c[4] > 0), out + (c[4] == 0)
print(f"RESULT supply_calls_inside_apply={ins} count\nRESULT supply_calls_outside_apply={out} count")
tail()
