#!/usr/bin/env python3
# RV-D3 verifier's own V2 harness (round 11 schema re-intake), one scenario per finding.
# Metric (one line): per finding, the number of scenario cases (own inputs, not the finder's) whose public-symbol
#   output differs between the unedited module and the WHOLE module re-compiled from disk with the finding's exact
#   one-line old->new edit (spec.json beside this file); plus a null case where the edit cannot matter (must be 0).
# Command: PYTHONPATH=tests/hastub python3 $HOME/rv-D3/seat/rv_v2.py <id> [<id> ...]   (cwd: the tree under test root)
# Expected: moved>=1 and null=0 for every id whose mutant is behavioural; exact counts, tolerance exact.
# SHA: main c6e70c0b9ca71d907797db0bc0810bc0f5a48e22 (seat head). Machine: cloud seat, Linux x86_64, nproc 4, venv-ci CPython 3.14.
# Perturbation: the edit itself (mutant arm) vs none (base arm); null arm per id named in its RESULT.
# Count key: the value the production function returns (labels, parsed rules, bias, windows, kW, kWh, accept flag).
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import importlib, json, sys, tempfile, time, types
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

_P0, _T0 = time.process_time(), time.thread_time()
ROOT = Path.cwd()
assert (ROOT / "custom_components/heatpump_optimizer/manifest.json").is_file(), "run from the repo root"
sys.path.insert(0, str(ROOT))
os.environ.setdefault("TMPDIR", tempfile.mkdtemp(prefix="rv_v2_"))
SPEC = {s["name"].split("_")[0]: s for s in json.load(open(Path(__file__).with_name("v2") / "spec.json"))}
PKG = "custom_components.heatpump_optimizer"
import numpy as np  # noqa: E402


def mutant_module(fid):
    """The finding's module, re-compiled whole from disk with its edit, as a fresh module object."""
    s = SPEC[fid]
    path = ROOT / s["file"]
    src = path.read_text()
    assert src.count(s["old"]) == 1, (fid, "old text not unique")
    modname = PKG + "." + path.stem
    importlib.import_module(modname)
    m = types.ModuleType(modname + "__rv_mut")
    m.__file__, m.__package__ = str(path), PKG
    sys.modules[m.__name__] = m  # dataclasses resolve their module by name
    exec(compile(src.replace(s["old"], s["new"], 1), str(path), "exec"), m.__dict__)
    return importlib.import_module(modname), m


def r62():
    base, mut = mutant_module("D3-s1-62")
    bad = ["0.5", "Mon-Fri 0.5", "06:00-22:00 0,3", "Jan-Mar Mon-Fri 06-22 0.4"]
    good = ["Mon-Fri 06:00-22:00 = 0.5"]
    moved = sum(int(base.spec_problem(t) != mut.spec_problem(t)) for t in bad)
    null = sum(int(base.spec_problem(t) != mut.spec_problem(t)) for t in good)
    return {"moved": moved, "of": len(bad), "null": null,
            "example": f"spec_problem('0.5') base={base.spec_problem('0.5')} mutant={mut.spec_problem('0.5')}"}


def _gf_sched(m, fixed, rules):
    from custom_components.heatpump_optimizer import const
    return m.GridFeeSchedule.from_config({const.CONF_GRID_FEE_MODE: "rules", const.CONF_GRID_FEE_FIXED: fixed,
                                          const.CONF_GRID_FEE_RULES: rules})


def r63():
    base, mut = mutant_module("D3-s1-63")
    ties = [(0.40, "Mon-Fri 06-22 = 0.40"), (0.10, "Jan-Mar = 0.1\nApr-Dec = 0.05"), (1.0, "00-24 = -1.0")]
    moved = sum(int(base.max_abs_component(_gf_sched(base, f, r)) != mut.max_abs_component(_gf_sched(base, f, r))) for f, r in ties)
    null = int(base.max_abs_component(_gf_sched(base, 0.1, "= 0.4")) != mut.max_abs_component(_gf_sched(base, 0.1, "= 0.4")))
    s = _gf_sched(base, 0.40, "Mon-Fri 06-22 = 0.40")
    return {"moved": moved, "of": len(ties), "null": null,
            "example": f"tie 0.40: base={base.max_abs_component(s)} mutant={mut.max_abs_component(s)}"}


def r64():
    base, mut = mutant_module("D3-s1-64")
    ties = [(-0.40, "Mon-Fri 06-22 = -0.40"), (0.10, "Jan-Mar = 0.1"), (0.0, "00-24 = 0")]
    moved = sum(int(base.min_component(_gf_sched(base, f, r)) != mut.min_component(_gf_sched(base, f, r))) for f, r in ties)
    null = int(base.min_component(_gf_sched(base, 0.1, "= -0.4")) != mut.min_component(_gf_sched(base, 0.1, "= -0.4")))
    neg = [(f, r) for f, r in ties if f < 0]
    moved_neg = sum(int(base.min_component(_gf_sched(base, f, r)) != mut.min_component(_gf_sched(base, f, r))) for f, r in neg)
    return {"moved": moved, "of": len(ties), "moved_negative_ties": moved_neg, "null": null}


def _bias(m, residuals, curve=30.0):
    b = m.FlowCurveBias()
    for r in residuals:
        b.observe(curve + r, curve)
    return round(b.bias_k, 6)


def r65():
    base, mut = mutant_module("D3-s1-65")
    seqs = [[1.0] * 5 + [4.0] * 3, [-2.0] * 5 + [3.0] * 10, [0.5] * 20]
    moved = sum(int(_bias(base, s) != _bias(mut, s)) for s in seqs)
    null = int(_bias(base, [3.0] * 4) != _bias(mut, [3.0] * 4))
    return {"moved": moved, "of": len(seqs), "null": null,
            "example": f"seq0 base={_bias(base, seqs[0])} mutant={_bias(mut, seqs[0])} K"}


def r66():
    base, mut = mutant_module("D3-s1-66")
    seqs = [[1.0] * 5 + [7.0], [0.0] * 5 + [-4.0, 2.0], [2.0] * 6]
    moved = sum(int(_bias(base, s) != _bias(mut, s)) for s in seqs)
    null = int(_bias(base, [1.0] * 3 + [5.0]) != _bias(mut, [1.0] * 3 + [5.0]))
    return {"moved": moved, "of": len(seqs), "null": null,
            "example": f"seq0 base={_bias(base, seqs[0])} mutant={_bias(mut, seqs[0])} K"}


def r67():
    base, mut = mutant_module("D3-s1-67")
    from custom_components.heatpump_optimizer import const
    k = const.CONF_HOLIDAY_DHW_WINDOWS
    unset = [{}, {k: ""}, {k: None}, {k: []}]
    moved = sum(int(base._holiday_dhw_windows(c) != mut._holiday_dhw_windows(c)) for c in unset)
    null = int(base._holiday_dhw_windows({k: "06:00-07:00"}) != mut._holiday_dhw_windows({k: "06:00-07:00"}))
    # through the public from_config: the stored attribute (mutant module's from_config uses its own helper)
    fc_b = base.ThermalParameters.from_config({}).dhw_holiday_windows
    fc_m = mut.ThermalParameters.from_config({}).dhw_holiday_windows
    return {"moved": moved, "of": len(unset), "null": null, "from_config_empty": f"base={fc_b} mutant={fc_m}"}


def r68():
    base, mut = mutant_module("D3-s1-68")
    from custom_components.heatpump_optimizer import mixing_valve

    def deliv(m, vol, tb, dt):
        p = replace(m.ThermalParameters(), mixing_valve_mode=mixing_valve.MODE_MANUAL, mixing_valve_target=40.0,
                    buffer_tank_volume=vol)
        st = m.ThermalState(buffer_tank_temperature=tb, upper_floor_temperature=20.0, slab_temperature=21.0)
        qr, qf, *_ = m._valve_two_zone_delivery(p, st, 0.0, 0.0, 0.0, 40.0, -5.0, (0.15, 0.1), dt, False)
        return round(qr + qf, 6)
    cases = [(30.0, 23.0, 0.25), (15.0, 26.0, 0.5), (50.0, 22.0, 1.0)]
    moved = sum(int(deliv(base, *c) != deliv(mut, *c)) for c in cases)
    null = int(deliv(base, 500.0, 70.0, 0.25) != deliv(mut, 500.0, 70.0, 0.25))
    return {"moved": moved, "of": len(cases), "null": null,
            "example": f"30L@23C dt0.25 base={deliv(base, *cases[0])} mutant={deliv(mut, *cases[0])} kW"}


def r69():
    base, mut = mutant_module("D3-s1-69")
    from custom_components.heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
    params = ThermalParameters(dhw_enabled=True, dhw_tank_volume=200.0, dhw_cooling_rate=0.3)
    opt = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(
        horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=17.0, max_temp=23.0))
    N = 16

    def kwh(m, prices):
        planner = m.DhwPlanner(opt.model, opt.config, opt._pv_surplus, opt._price_known)
        ctx = m._DhwPlanContext(prices=prices, import_prices=prices, outdoor_temps=np.full(N, 0.0), humidity=None,
                                n_steps=N, dt=0.5, store=replace(params.dhw_store, capacity_kwh_per_c=0.232),
                                p_dhw_max=3.0, min_run_power=0.1, max_lead_steps=24, tank_exo_kw=None)
        plan = planner._plan_dhw_min_cost(ctx, 50.0, np.full(N, 55.0), np.zeros(N), np.full(N, 55.0))
        return float("nan") if plan is None else round(float(plan.sum()) * 0.5, 6)
    grid = {"realistic_SEK": np.linspace(0.2, 6.0, N), "negative_hours": np.r_[np.full(8, -0.5), np.full(8, 4.0)],
            "ore_scale_peak": np.r_[np.full(15, 4500.0), 0.0], "absurd": np.r_[np.full(15, 1e5), 0.0]}
    out = {k: (kwh(base, v), kwh(mut, v)) for k, v in grid.items()}
    moved = sum(int(abs(a - b) > 1e-9) for a, b in out.values())
    null = int(abs(kwh(base, np.full(N, 2.0)) - kwh(mut, np.full(N, 2.0))) > 1e-9)
    return {"moved": moved, "of": len(grid), "null": null, "cells": {k: f"{a}->{b}" for k, (a, b) in out.items()}}


def r70():
    base, mut = mutant_module("D3-s1-70")
    from custom_components.heatpump_optimizer.power_guard import GuardState
    from custom_components.heatpump_optimizer.tariff import CapacityTariff, PeakTracker
    t0 = datetime(2026, 2, 10, 18, 0, tzinfo=timezone.utc)

    def drive(m, tariff, peak):
        tr = PeakTracker()
        tr.month, tr.peaks, tr.peak_days = "2026-02", [peak], ["2026-02-02"]
        g = GuardState()
        seen = []
        real = g.update

        def spy(now, key, proj, thr, margin, *, floor_hold):
            seen.append((round(proj, 6), thr))
            return real(now, key, proj, thr, margin, floor_hold=floor_hold)
        g.update = spy
        me = SimpleNamespace(_peak_guard=g, _peak_tracker=tr, _guard_last_fold=None,
                             _config=SimpleNamespace(peak_guard_margin_kw=0.3), _capacity_tariff=lambda: tariff,
                             _fuse_kw=lambda: 16.0, _guard_floor_hold=lambda: False, publish=lambda *a, **k: None,
                             _spawn=lambda *a, **k: None, _async_peak_guard_transition=lambda: None)
        ev = SimpleNamespace(data={"new_state": SimpleNamespace(state="7.0", attributes={"unit_of_measurement": "kW"})})
        times = iter([t0, t0 + timedelta(seconds=30), t0 + timedelta(seconds=60)])
        with mock.patch.object(m.dt_util, "now", lambda: next(times)):
            for _ in range(3):
                m.HeatPumpOptimizerCoordinator._on_power_event(me, ev)
        return seen[-1], g.suppressing
    moving = {"disabled_stale_peak4": CapacityTariff(enabled=False),
              "enabled_masked_month": CapacityTariff(enabled=True, months=frozenset({7}))}
    out = {k: (drive(base, t, 4.0), drive(mut, t, 4.0)) for k, t in moving.items()}
    moved = sum(int(a != b) for a, b in out.values())
    null = int(drive(base, CapacityTariff(enabled=True), 4.0) != drive(mut, CapacityTariff(enabled=True), 4.0))
    return {"moved": moved, "of": len(moving), "null": null, "cells": {k: f"{a}->{b}" for k, (a, b) in out.items()}}


def r71():
    base, mut = mutant_module("D3-s1-71")
    when = datetime(2026, 3, 4, 0, 0)
    days = {"exact_1e-6_quarters": [0.0] * 48 + [2e-6] * 48, "exact_1e-6_hours": [0.0] * 12 + [2e-6] * 12,
            "realistic_low": list(np.full(96, 0.02))}

    def acc(m, prices):
        mod = m.PriceShapeModel()
        return bool(mod.observe_day_quarters(when, prices) if len(prices) == 96 else mod.observe_day(when, prices))
    out = {k: (acc(base, v), acc(mut, v)) for k, v in days.items()}
    moved = sum(int(a != b) for a, b in out.values())
    null = int(acc(base, [0.0] * 96) != acc(mut, [0.0] * 96))
    return {"moved": moved, "of": len(days), "null": null, "cells": {k: f"{a}->{b}" for k, (a, b) in out.items()}}


FNS = {"D3-s1-%d" % i: globals()["r%d" % i] for i in range(62, 72)}
ids = sys.argv[1:] or list(FNS)
for fid in ids:
    try:
        r = FNS[fid]()
        print(f"RESULT {fid} moved={r['moved']}/{r['of']} null={r['null']} detail={json.dumps({k: v for k, v in r.items() if k not in ('moved', 'of', 'null')})}")
    except Exception as e:  # report, do not hide
        print(f"RESULT {fid} ERROR {type(e).__name__}: {e}")
pc, tc = time.process_time() - _P0, time.thread_time() - _T0
print(f"RESULT thread_factor={pc / tc if tc else 1.0:.2f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
