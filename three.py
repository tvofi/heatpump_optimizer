"""three.py: the finder's tour cell, its wrong minutes with the minutes around them (run in a tree that holds the finder's rig)."""
import os, sys
sys.path[:0] = [os.getcwd() + "/dev/audit/rounds/round13/D16/s2"]
from rig import *  # noqa
X = {"compressor_freq_entity": FREQ, "freq_control_mode": "control", "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0}
seq = tour(list(KW))
for phase in (0, 10):
    r = Rig(seq, unit="flow", tank=40, phase=phase, extra=X)
    for hz in range(20, 101, 2):
        for _ in range(40):
            r.coord._learned.observe_frequency(float(hz), hz / 20.0, 20.0, 100.0)
    due = {s: r.coord._learned.freq_map.recommend(sum(KW[s]), 20.0, 100.0) for s in KW}
    bars = {}

    def hook(rig, m, when):
        if when == "after":
            h = arb.state_for(rig.coord)
            bars[m] = (h.step_pending, rig.coord._freq_last_write, rig.coord._freq_watchdog.commanded)
    r.run(15 * len(seq) - 15, after=hook)
    for m, s in r.log:
        b = seq[m // 15]
        if b != "idle" and m >= 6 and abs(float(s[FREQ]) - due[b]) > 0.6:
            print("phase", phase, "wrong at", m, "step", seq[m // 15 - 1], "->", b, "->", seq[m // 15 + 1])
            for k in range(m - 2, m + 3):
                print("    ", k, r.log[k][1][MODE], r.log[k][1][FREQ], r.log[k][1][SUP], bars[k])
            print("    ", [(int((t - r.t0).total_seconds() // 60), e, v) for t, e, v, _ in r.sent if m - 7 <= (t - r.t0).total_seconds() // 60 <= m + 1 and e in (MODE, FREQ, SUP)])
