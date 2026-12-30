"""R11-NIGHTLY-COLD-RANK P2 (#4183): the all-off arm's coil-absent cells, and how often the arm withdraws.

    PYTHONPATH=tests/hastub:tests:custom_components \\
        python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py digest
    PYTHONPATH=tests/hastub:tests:custom_components \\
        python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py withdrawals -- <script> [args...]
    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py section
    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py combi

Run from a tree's root; the modules come from that tree's ``custom_components``, so the same file run
from a ``git worktree`` at another commit measures that commit.

  digest       one line per D12 cell the design keeps byte-identical. It runs the tests/golden.py
               ``wood_coil`` scenario with the P1 fade-8 kW external heat (tests/features_model.py),
               its top wood probe stale (``wood_tank_temperature`` None) with and without a bottom
               probe. It also tests priced stops (stop probability (1, 0), 501 s off, cycling cost 0.3), and
               the same house with the coil off, unclamped and clamped. Each prints the sha256 of the
               shipped space and hot-water schedules' ``tobytes()``, the status and the achieved
               objective's ``repr``: equal lines at two commits are byte-identical plans.

  withdrawals  runs ``<script>`` as ``__main__`` with ``optimizer._published_walk`` counted: the
               solves whose all-off arm took the coil path, and the ones that withdrew it (``None``).
               Prints ``withdrawals <withdrawn> of <coil cycles> (<all-off arms>)``, then ``hot-water
               withdrawals <n> of <all-off arms>``: the arms ``optimizer._off_breaches_hot_water`` withdrew
               (``n/a`` on a tree without it).

  section      runs tests/features_plan.py's header (everything before its first ``R.section``) and
               then its all-off arm section alone (T1-T7, the scope row, the pure rows), exiting with
               that section's ``R.close``: the killing check of the section's mutation proof.

  combi        the combi-off-ship ruling's figures: tests/features_plan.py's ``_SA_ROWS`` combi store
               house (clamped levels, no approach) solved at 0 degC. Prints each arm ``_lowest_arm`` ran
               with its achieved objective (``withdrawn`` for ``None``) and its published walk's worst hot-water
               shortfall under its own requirement (K, above zero a breach). It then prints the shipped plan's
               ``predicted_cost``, its room minimum and its space energy. A tree without the all-off
               arm prints the descended arms only.
"""
from __future__ import annotations

import hashlib
import runpy
import sys

import numpy as np

import heatpump_optimizer.optimizer as om
from golden import START, SCENARIOS, make
from profiles import solve_inputs

_PRICED = {"cycling_cost": 0.3, "duty_switch_stop_probability": (1.0, 0.0), "duty_switch_off_seconds": (501.0, 0.0)}


def _solve(config=None, state=None, opt=None):
    sc = dict(SCENARIOS["wood_coil"])
    sc["config_overrides"] = {**sc["config_overrides"], **(config or {})}
    sc["state_overrides"] = {**sc["state_overrides"], **(state or {})}
    b = make(**sc, opt_overrides=opt)
    ext = np.zeros(len(b["prices"]))
    ext[:96] = 8.0 * (1.0 - np.arange(min(96, ext.size)) / 96.0)
    return b["optimizer"].optimize(inputs=solve_inputs(
        initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
        precipitation=b["rain"], solar_radiation=b["solar"], start_time=START, external_heat_kw=ext))


def digest() -> None:
    cells = (
        ("coil, top probe stale, no bottom", {}, {"wood_tank_temperature": None}, _PRICED),
        ("coil, top probe stale, bottom", {"wood_tank_bottom_entity": "sensor.wood_bottom"},
         {"wood_tank_temperature": None}, _PRICED),
        ("no coil, unclamped", {"dhw_wood_coil_enabled": False}, {}, None),
        ("no coil, clamped", {"dhw_wood_coil_enabled": False}, {}, {"clamp_planned_levels": True}),
    )
    for name, config, state, opt in cells:
        res = _solve(config, state, opt)
        blob = np.asarray(res.power_schedule, float).tobytes() + np.asarray(res.dhw_power_schedule, float).tobytes()
        print(f"{name:34s} {hashlib.sha256(blob).hexdigest()[:16]} {res.status} {float(res.objective_value)!r}")


_SECTION = 'R.section("The all-off arm prices its hot water at its own walk'


def section() -> None:
    path = "tests/features_plan.py"
    src = open(path, encoding="utf-8").read()
    head = src[: src.index("\nR.section(") + 1]
    body = src[src.index(_SECTION): src.rindex("sys.exit(R.close(")]
    sys.path[:0] = ["tests", "custom_components"]
    code = head + body + 'sys.exit(R.close("ALL-OFF ARM SECTION CHECKS"))\n'
    exec(compile(code, path, "exec"), {"__name__": "__main__", "__file__": path})


def combi() -> None:
    from datetime import datetime, timezone

    tp = om.ThermalParameters(
        min_electrical_power=0.53, max_electrical_power=3.0, one_store=True, dhw_effectiveness=0.85,
        combi_potable_volume_l=40.0, buffer_tank_volume=272.0, mixing_valve_mode="smart_write", valve_write_configured=True,
        dhw_enabled=True, dhw_tank_volume=272.0)
    opt = om.HeatPumpOptimizer(om.ThermalModel(tp), om.OptimizationConfig(clamp_planned_levels=True))
    n, real, arms = opt.config.n_steps, om._lowest_arm, []

    def lowest(o, through, branch):
        def seen(arm, first):
            got = through(arm, first)
            gap = None if got is None else float(np.max(np.asarray(got.kept[1]) - np.asarray(got.walk[4])[1:len(got.kept[1]) + 1]))
            arms.append((arm, None if got is None else float(got.objective_value), gap))
            return got
        return real(o, seen, branch)

    state = om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0)
    inputs = solve_inputs(initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
                          outdoor_temps=np.full(n, 0.0), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc))
    om._lowest_arm = lowest
    try:
        res = opt.optimize(inputs=inputs)
    finally:
        om._lowest_arm = real
    for arm, value, gap in arms:
        print(f"arm {arm:8s} {'withdrawn' if value is None else f'{value:.2f} dhw_shortfall_k {gap:.3f}'}")
    print(f"predicted_cost {float(res.predicted_cost):.2f} room_min {float(np.min(res.room_temp_trajectory)):.3f} "
          f"space_kwh {float(np.sum(res.power_schedule)) * 0.25:.3f}")


def withdrawals(argv: list[str]) -> None:
    real, seen = om._published_walk, {"off": 0, "coil": 0, "withdrawn": 0, "hot_water": 0}
    real_breach = getattr(om, "_off_breaches_hot_water", None)

    def breach(*a):
        out = real_breach(*a)
        seen["hot_water"] += bool(out)
        return out

    def counted(*a):
        out = real(*a)
        if a[7] == om._OFF:
            seen["off"] += 1
            seen["coil"] += a[8] is not None
            seen["withdrawn"] += out is None
        return out

    om._published_walk, sys.argv = counted, argv
    if real_breach is not None:
        om._off_breaches_hot_water = breach
    try:
        runpy.run_path(argv[0], run_name="__main__")
    except SystemExit:
        pass
    finally:
        om._published_walk = real
        if real_breach is not None:
            om._off_breaches_hot_water = real_breach
        print(f"withdrawals {seen['withdrawn']} of {seen['coil']} ({seen['off']} all-off arms)")
        print(f"hot-water withdrawals {seen['hot_water'] if real_breach else 'n/a'} of {seen['off']} all-off arms")


if __name__ == "__main__":
    if sys.argv[1:2] == ["section"]:
        section()
    elif sys.argv[1:2] == ["combi"]:
        combi()
    elif sys.argv[1:2] == ["digest"]:
        digest()
    elif sys.argv[1:3] == ["withdrawals", "--"] and len(sys.argv) > 3:
        withdrawals(sys.argv[3:])
    else:
        sys.exit(__doc__)
