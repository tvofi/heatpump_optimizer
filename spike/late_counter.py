"""A heat counter that reports late: what the span hands the house learner (#5132).

METRIC: closed spans with a space figure, and that figure's error against the true space heat, kW. True space heat is 2 kW throughout;
a 10 min hot-water charge at 6 kW sits at minute 20-30 of every hour. Reads every 5 min; the counter shows its heat `late` minutes on.
ARMS: seen (the mode entity names the charge), unseen (the charge starts and ends between two reads, the mode's last_changed moved),
none (no charge: the null). COMMAND: PYTHONPATH=tests/hastub:custom_components python3 late_counter.py"""
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import heat_energy as he
T0 = datetime(2026, 1, 5, tzinfo=timezone.utc)
NO = lambda *a: a

def run(arm, late, every=5, hours=12):
    m = he.HeatEnergyMeter(); got = []; length = 4 if arm == "unseen" else 10
    charge = lambda t: arm != "none" and 21 <= t % 60 < 21 + length
    heat = [0.0]
    for t in range(hours * 60): heat.append(heat[-1] + (6.0 if charge(t) else 2.0) / 60)
    changed = T0 - timedelta(hours=9); was = False; duty_at = lambda t: charge(t)
    for t in range(0, hours * 60 + 1, every):
        for u in range(max(1, t - every + 1), t + 1):
            if charge(u) != charge(u - 1): changed = T0 + timedelta(minutes=u)
        at = T0 + timedelta(minutes=t)
        m.observe_mode(at, he.MODE_DHW if charge(t) else he.MODE_HEAT, True, changed)
        shown = heat[max(0, (t - late) // (late or 1) * (late or 1) if late else t)]
        m.observe_counters(at, round(shown, 3), None, configured=True, cadence_h=every / 60, bounds_h=(0.2, 1.5), max_heat_kw=12.0)
        c = he.close_span(m, {"lower": True, "house": True, "cop": True}, (1.0, 0.0), "s", at, 3.0, "u", NO, "b")
        if c.heat_kw is not None: got.append(c.space_kw)
    figs = [x for x in got if x is not None]
    return len(got), len(figs), max((abs(x - 2.0) for x in figs), default=0.0), sum(figs) / len(figs) - 2.0 if figs else 0.0

for arm in ("none", "seen", "unseen"):
    for late in (0, 5, 10, 15):
        n, f, worst, mean = run(arm, late)
        print(f"RESULT {arm} late={late} spans={n} with_space_figure={f} worst_error={worst:.2f} mean_error={mean:+.2f} kW")
