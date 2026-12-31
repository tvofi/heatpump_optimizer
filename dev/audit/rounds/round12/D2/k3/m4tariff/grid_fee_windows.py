"""M4 grid-fee-windows: grid-fee day, night and weekday windows applied piecewise.

Metric (one line): per grid_fee_mode, over one week of 15-min plan steps (Mon 12 Jan
2026 .. Sun 18 Jan, Europe/Stockholm), the number of steps where the real
`HeatPumpOptimizerCoordinator._price_series` price minus spot differs (>1e-12) from
the fee the configured schedule states for that step's real local wall time, plus the
number of probe instants where `_current_grid_fee` differs. Rules spec (additive):
"Mon-Fri 06:00-22:00 = 0.30, 22:00-06:00 = 0.10, Nov-Mar Mon-Fri 07:00-20:00 = 0.25", fixed 0.02.
Entity: fee sensor "25" "öre/kWh" + fixed 0.02 -> 0.27 SEK/kWh, held flat (documented).
none: fee 0 even with a fixed 0.05 configured.
Off-grid operating point (rules2, "Mon-Fri 06:10-21:50 = 0.30"): max |step fee - time
mean of the stated fee over the step| (piecewise within a step).
Count key: the per-step price the production seam delivers.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/k3/m4tariff/grid_fee_windows.py [--perturb utc|rawunit|nonefixed] [--rules2 "Mon-Fri 06:15-21:45 = 0.30"]
Expected: mismatches 0 in all three modes (integers, exact); rules2 reported as measured.
Perturbations: utc (FeeRule.applies reads UTC wall time) moves rules > 0; rawunit
(entity value read without unit conversion) moves entity > 0; nonefixed (mode none
keeps the fixed component) moves none > 0. --rules2 "Mon-Fri 06:15-21:45 = 0.30"
(window edges on the step grid) moves rules2_offgrid_steps to 0.
Baseline SHA: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: shared Linux sandbox.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _rig  # noqa: E402
from _rig import np, datetime, timedelta, dt_util, STHLM, UTC  # noqa: E402
from unittest import mock  # noqa: E402
import heatpump_optimizer.coordinator as C  # noqa: E402
import heatpump_optimizer.grid_fee as G  # noqa: E402
from harness import FakeState  # noqa: E402

PERTURB = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
MON = datetime(2026, 1, 12, tzinfo=STHLM)
N = 7 * 96
RULES = "Mon-Fri 06:00-22:00 = 0.30, 22:00-06:00 = 0.10, Nov-Mar Mon-Fri 07:00-20:00 = 0.25"
RULES2 = (sys.argv[sys.argv.index("--rules2") + 1] if "--rules2" in sys.argv
          else "Mon-Fri 06:10-21:50 = 0.30")
_r2 = RULES2.split()[1].split("-")
R2_LO = int(_r2[0][:2]) + int(_r2[0][3:5]) / 60
R2_HI = int(_r2[1][:2]) + int(_r2[1][3:5]) / 60


def stated_rules(loc):
    h = loc.hour + loc.minute / 60
    wk = loc.weekday() < 5
    fee = 0.02
    if wk and 6 <= h < 22:
        fee += 0.30
    if h >= 22 or h < 6:
        fee += 0.10
    if wk and loc.month in (11, 12, 1, 2, 3) and 7 <= h < 20:
        fee += 0.25
    return fee


def stated_rules2(loc):
    h = loc.hour + loc.minute / 60
    return 0.30 if (loc.weekday() < 5 and R2_LO <= h < R2_HI) else 0.0


def spot(t):
    return 1.0 + 0.001 * (int((t.astimezone(UTC) - MON.astimezone(UTC)).total_seconds() // 900) % 500)


def build(mode, rules=RULES, fixed=0.02):
    entries = _rig.entries_from(spot, (MON - timedelta(days=1)).astimezone(UTC), 9 * 24, 15)
    states = {}
    cfg = {"grid_fee_mode": mode, "grid_fee_fixed": fixed}
    if mode == "rules":
        cfg["grid_fee_rules"] = rules
    if mode == "entity":
        cfg["grid_fee_entity"] = "sensor.fee"
        states["sensor.fee"] = FakeState("25", unit="öre/kWh")
    return _rig.coord(entries, states=states, **cfg)


def series(c):
    dt_util.freeze(MON.replace(minute=7))
    try:
        out = c._price_series(N, MON, 0)
    finally:
        dt_util.freeze(None)
    starts = C.utc_step_starts(MON, N, C.FORECAST_STEP, 0)
    fee = out[0] - np.array([spot(s) for s in starts])
    return starts, fee


def probes(c, fn):
    bad = 0
    for k in range(0, N, 7):  # probe instants off the step grid
        t = (MON.astimezone(UTC) + timedelta(minutes=15 * k + 3)).astimezone(STHLM)
        if abs(c._current_grid_fee(t) - fn(t)) > 1e-12:
            bad += 1
    return bad


patches = []
if PERTURB == "utc":
    orig = G.FeeRule.applies
    patches.append(mock.patch.object(G.FeeRule, "applies", lambda self, when: orig(self, when.astimezone(UTC))))
elif PERTURB == "rawunit":
    patches.append(mock.patch.object(C, "price_per_kwh", lambda raw, unit: float(raw)))
elif PERTURB == "nonefixed":
    orig_fc = G.GridFeeSchedule.from_config.__func__

    def keep_fixed(cls, config):
        s = orig_fc(cls, config)
        if s.mode == G.MODE_NONE:
            return cls(mode=G.MODE_RULES, fixed=float(config.get("grid_fee_fixed", 0.0)), rules=[])
        return s
    patches.append(mock.patch.object(G.GridFeeSchedule, "from_config", classmethod(keep_fixed)))
for p in patches:
    p.start()

print(f"RESULT perturb={PERTURB}")
# rules
c = build("rules")
starts, fee = series(c)
want = np.array([stated_rules(s.astimezone(STHLM)) for s in starts])
bad_rules = int(np.sum(np.abs(fee - want) > 1e-12)) + probes(c, stated_rules)
print(f"cell grid_fee_mode=rules: steps={N} distinct_fees={sorted(set(np.round(fee, 6)))} mismatches={bad_rules}")
print(f"RESULT rules_mismatches={bad_rules} count")
# entity
c = build("entity")
starts, fee = series(c)
bad_ent = int(np.sum(np.abs(fee - 0.27) > 1e-12)) + probes(c, lambda t: 0.27)
print(f"cell grid_fee_mode=entity: fee range=[{fee.min():.4f},{fee.max():.4f}] mismatches={bad_ent}")
print(f"RESULT entity_mismatches={bad_ent} count")
# none
c = build("none", fixed=0.05)
starts, fee = series(c)
bad_none = int(np.sum(np.abs(fee) > 1e-12)) + probes(c, lambda t: 0.0)
print(f"cell grid_fee_mode=none: max|fee|={np.max(np.abs(fee)):.3e} mismatches={bad_none}")
print(f"RESULT none_mismatches={bad_none} count")
# off-grid operating point: step value vs time mean of the stated fee over the step
c = build("rules", rules=RULES2, fixed=0.0)
starts, fee = series(c)
means = np.array([np.mean([stated_rules2((s.astimezone(UTC) + timedelta(minutes=m)).astimezone(STHLM))
                           for m in range(15)]) for s in starts])
dev = np.abs(fee - means)
print(f"operating point rules2 (off-grid 06:10/21:50): steps_off={int(np.sum(dev > 1e-12))} max_dev={dev.max():.4f} SEK/kWh "
      f"week_energy_weighted_bias={(fee - means).sum() * 0.25:+.4f} SEK per kW constant")
print(f"RESULT rules2_offgrid_steps={int(np.sum(dev > 1e-12))} count")
print(f"RESULT rules2_offgrid_max_dev={dev.max():.4f} SEK/kWh")
for p in patches:
    p.stop()
_rig.footer()
