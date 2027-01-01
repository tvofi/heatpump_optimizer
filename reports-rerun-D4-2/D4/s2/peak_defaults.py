"""D4-s2: the price-peak blueprint's shipped thresholds, 0.4 and 0.25 'in your currency per kWh', against real price levels.

METRIC: days, of the project's seven non-flat price profiles, on which the untouched thresholds switch the mode at all, in SEK and
  with the same day converted to EUR.
COMMAND: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2/peak_defaults.py
EXPECTED: the RESULT lines in REPORT.md, exact. BASELINE 9b111749abb5. MACHINE: cloud box B6, 4 cores.
INSTRUMENTED: blueprints/automation/economy_mode_on_price_peak.yaml triggers and defaults, currency:money_scale
PERTURBATION: --perturb raises the thresholds to 1.6 / 1.2 and the count changes; in every run the percentile arm sets them at the day's own 75th and 40th percentile -> every non-flat day switches.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import rig, bp, inspect
import numpy as np
import profiles
from heatpump_optimizer.currency import money_scale
NAMES = ("winter_typical", "winter_extreme", "winter_narrow", "winter_moderate", "shoulder", "summer_typical", "summer_negative")
from datetime import datetime, timezone
eur = 1 / 11.0  # SEK per EUR, a round figure: the arm shows the level of a euro price, not a day's rate
print("integration money_scale EUR", money_scale("EUR"), "SEK", money_scale("SEK"))
def day(name):
    return np.asarray(profiles.prices(name, datetime(2026, 1, 15, tzinfo=timezone.utc)), dtype=float).ravel()[:96]
def crossings(p, hi, lo):
    """numeric_state triggers fire on crossing only: (rises above hi, falls below lo) over the day repeated twice."""
    s = np.concatenate([p, p]); up = np.sum((s[1:] > hi) & (s[:-1] <= hi)); dn = np.sum((s[1:] < lo) & (s[:-1] >= lo)); return int(up), int(dn)
d = bp.load("economy_mode_on_price_peak", **({"price_high": 1.6, "price_back_down": 1.2} if "--perturb" in sys.argv else {}))["trigger"]
hi, lo = float(d[0]["above"]), float(d[1]["below"])
n = {"SEK": 0, "EUR": 0, "pct": 0}; stuck = 0; above = 0; names = list(NAMES)
for k in names:
    p = day(k); q = p * eur
    a, b, c = crossings(p, hi, lo), crossings(q, hi, lo), crossings(p, np.percentile(p, 75) - 1e-9, np.percentile(p, 40) + 1e-9)
    n["SEK"] += min(a) > 0; n["EUR"] += min(b) > 0; n["pct"] += min(c) > 0
    above += bool(np.all(p >= lo)); stuck += a[0] > 0 and a[1] == 0
    print(f"CELL {k}: SEK {p.min():.2f}..{p.max():.2f} share>0.4 {np.mean(p > hi):.2f} crossings {a}; EUR {q.min():.3f}..{q.max():.3f} crossings {b}; percentile {c}")
for k, v in n.items(): print(f"RESULT days_switching_{k}={v}/{len(names)} count")
print(f"RESULT days_never_cheap_again_SEK={above}/{len(names)} count")
print(f"RESULT days_entering_economy_and_staying={stuck}/{len(names)} count")
rig.tail()
