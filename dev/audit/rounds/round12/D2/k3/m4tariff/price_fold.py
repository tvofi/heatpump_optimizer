"""M4 price-folding: 15-minute and hourly prices fold into plan steps without loss.

Metric (one line): per cell (price_shape x resolution), on the real coordinator's
`HeatPumpOptimizerCoordinator._price_series` (grid fee off), (a) max |step price -
price of the entry covering the step's real start|, (b) |sum(step price * 0.25 h) -
integral of the entry series over the same known span| relative, (c) known steps minus
the steps the published entries cover (tail not truncated nor extended).
Count key: the step price the production seam delivers (prices[0][k]).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m4tariff/price_fold.py [--perturb shift|tail]
Expected (baseline): maxabs=0 SEK/kWh, integral_rel=0 (tol 1e-12), known_gap=0 steps in all 16 cells.
Perturbations: --perturb shift (covering index - 1) moves maxabs > 0 in every non-flat cell;
--perturb tail (last entry spans 15 min) moves known_gap to -3 in every hourly cell.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _rig  # noqa: E402  (thread pin, HASTUB_TZ, sys.path)
from _rig import np, datetime, timedelta, dt_util, STHLM, UTC, PROFILES  # noqa: E402
from unittest import mock  # noqa: E402
import profiles  # noqa: E402  tests/profiles.py
import heatpump_optimizer.coordinator as C  # noqa: E402

PERTURB = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None

DAY = datetime(2026, 1, 14, tzinfo=STHLM)  # a plain Wednesday, no DST
NOW = DAY.replace(hour=7, minute=7)
MIDNIGHT = DAY
N = 192
OFFSET = 28  # step at 07:00
FIRST = (DAY - timedelta(days=1)).astimezone(UTC)
END = (DAY + timedelta(days=2)).astimezone(UTC)  # entries stop at tomorrow 24:00 local

_cache = {}


def quarter_value(profile, t_utc, res):
    loc = t_utc.astimezone(STHLM)
    day0 = loc.replace(hour=0, minute=0, second=0, microsecond=0)
    key = (profile, day0.date())
    if key not in _cache:
        _cache[key] = profiles.prices(profile, day0.replace(tzinfo=None))
    q = (loc.hour * 60 + loc.minute) // 15
    base = float(_cache[key][q])
    if res == "15min":
        return base + 0.013 * ((q % 4) - 1.5)  # zero-mean intra-hour structure
    return float(np.mean(_cache[key][(q // 4) * 4:(q // 4) * 4 + 4]))


orig_ci = C.covering_index


def shifted(starts, now, lone, last=None):
    i = orig_ci(starts, now, lone, last)
    return None if i is None else max(0, i - 1)


def tail15(starts, now, lone, last=None):
    return orig_ci(starts, now, lone, timedelta(minutes=15))


def run_cell(profile, res):
    minutes = 15 if res == "15min" else 60
    hours = (END - FIRST).total_seconds() / 3600
    entries = _rig.entries_from(lambda t: quarter_value(profile, t, res), FIRST, hours, minutes)
    c = _rig.coord(entries)
    dt_util.freeze(NOW)
    try:
        patch = {"shift": shifted, "tail": tail15}.get(PERTURB)
        if patch:
            with mock.patch.object(C, "covering_index", patch):
                out = c._price_series(N, MIDNIGHT, OFFSET)
        else:
            out = c._price_series(N, MIDNIGHT, OFFSET)
    finally:
        dt_util.freeze(None)
    prices, known = out[0], out[1]
    starts = C.utc_step_starts(MIDNIGHT, N, C.FORECAST_STEP, OFFSET)
    nk = int(np.sum(known))
    truth = np.array([quarter_value(profile, s.astimezone(UTC), res) for s in starts[:nk]])
    maxabs = float(np.max(np.abs(prices[:nk] - truth))) if nk else float("nan")
    # integral of the entry series over the known span, at 1-minute resolution
    t0 = starts[0].astimezone(UTC)
    integ = sum(quarter_value(profile, t0 + timedelta(minutes=m), res) for m in range(nk * 15)) / 60.0
    stepsum = float(np.sum(prices[:nk]) * 0.25)
    rel = abs(stepsum - integ) / max(abs(integ), 1e-12)
    expected_known = int((END - t0).total_seconds() // 900)
    return maxabs, rel, nk - expected_known


worst = {"maxabs": 0.0, "rel": 0.0, "gap": 0}
for prof in PROFILES:
    for res in ("15min", "hourly"):
        m, r, g = run_cell(prof, res)
        print(f"cell price_shape={prof} resolution={res}: maxabs={m:.3e} integral_rel={r:.3e} known_gap={g}")
        worst["maxabs"] = max(worst["maxabs"], m)
        worst["rel"] = max(worst["rel"], r)
        worst["gap"] = min(worst["gap"], g) if g < 0 else max(worst["gap"], g)
print(f"RESULT perturb={PERTURB}")
print(f"RESULT max_step_price_error={worst['maxabs']:.3e} SEK/kWh")
print(f"RESULT max_integral_rel_error={worst['rel']:.3e} ratio")
print(f"RESULT worst_known_gap={worst['gap']} steps")
_rig.footer()
