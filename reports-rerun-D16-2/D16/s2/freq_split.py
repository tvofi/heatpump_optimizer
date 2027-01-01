"""D16.M3 / D16-s2-01: the frequency command is cut from the operating mode of the last cycle, the arbiter's own write.

Metric: minutes in which the compressor frequency entity holds a value other than the map's answer (20 Hz per kW)
        for the kW the plan books for the covering step; `gap_kwh` is the same gap in energy, |Hz held - Hz due| / 20 kW.
        Keyed on the value the number entity holds, never on the split. Steps booked 0 kW are not counted.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/freq_split.py [--fix]
Expected: wrong_minutes_control > 0 (exact); --fix (an owned mode zeroes no channel) moves it to_zero.
Hooks: heatpump_optimizer.coordinator:HeatPumpOptimizerCoordinator._command_frequency and ._commanded_split (driven).
Null control: the same plans with no single-duty mode offered (gchv) and with no mode select.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux cloud container.
"""
import sys
from dataclasses import replace
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from rig import *  # noqa: E402,F403

if "--fix" in sys.argv:
    real = Coord._commanded_split

    def split(self):
        was = self._pump_signals
        if was.mode_owned:
            self._pump_signals = replace(was, mode_observed=False)
        try:
            return real(self)
        finally:
            self._pump_signals = was
    Coord._commanded_split = split

c0, t0 = time.process_time(), time.thread_time()
X = {"compressor_freq_entity": FREQ, "freq_control_mode": "control", "mode_leg_heat_min_minutes": 0, "mode_leg_dhw_min_minutes": 0}
PLANS = {
    "charge_after_heat": ["partial", "dhw-only", "partial", "partial"],
    "heat_after_charge": ["dhw-only", "partial", "partial", "partial"],
    "long_charge": ["partial", "dhw-only", "dhw-only", "dhw-only"],
    "both_after_heat": ["full", "both", "full", "idle"],
    "alternating": ["dhw-only", "full", "dhw-only", "full"],
    "tour": tour(list(KW)),
}


def measure(name, seq, phase, **k):
    r = Rig(seq, unit="flow", tank=40, phase=phase, extra=X, **k)
    for hz in range(20, 101, 2):  # the production learner's own evidence, 20 Hz per kW
        for _ in range(40):
            r.coord._learned.observe_frequency(float(hz), hz / 20.0, 20.0, 100.0)
    due = {s: r.coord._learned.freq_map.recommend(sum(KW[s]), 20.0, 100.0) for s in KW}
    r.run(15 * len(seq) - (15 if name == "tour" else 0))
    wrong = kwh = n = 0
    for m, s in r.log:
        booked = seq[m // 15]
        if booked == "idle" or m < 6:  # the first five minutes are the write's own rate limit after a start
            continue
        n += 1
        gap = abs(float(s[FREQ]) - due[booked])
        wrong += gap > 0.6
        kwh += gap / 20.0 / 60.0 if gap > 0.6 else 0.0
    return wrong, kwh, n


cells = []
for name, seq in PLANS.items():
    for phase in (0, 10):
        w, e, n = measure(name, seq, phase)
        cells.append((w / n, name, phase))
        g, _, _ = measure(name, seq, phase, transport="gchv")
        o, _, _ = measure(name, seq, phase, drop=("heat_pump_mode_entity",))
        print(f"CELL plan={name} phase={phase} wrong={w}/{n} min gap={e:.2f} kWh null_gchv={g} null_no_select={o}")
        for k, v in (("w", w), ("g", g + o), ("e", e), ("n", n)):
            globals()[f"T{k}"] = globals().get(f"T{k}", 0) + v
sh = sorted(c[0] for c in cells)
print(f"RESULT wrong_minutes_control={Tw} min")
print(f"RESULT booked_minutes={Tn} min")
print(f"RESULT gap_kwh={Te:.2f} kWh")
print(f"RESULT null_wrong_minutes={Tg} min")
print(f"RESULT share_min={sh[0]:.3f} ratio\nRESULT share_max={sh[-1]:.3f} ratio\nRESULT share_mean_drop_worst={sum(sh[:-1]) / (len(sh) - 1):.3f} ratio")
tail_results(c0, t0)
