#!/usr/bin/env python3
"""The architecture score still measures today's tree (R9-EG-A1).

tests/arch_score.py measures a pinned tree and stored history, so it cannot notice the instrument
going blind on the tree it is run against: a coordinator renamed, a role the engine no longer finds, a
module the metrics cannot parse. This is that check, and it is the only part that reads the working tree
-- so it is its own script, and a change to the integration selects it and not the calibration.

  * every score metric and every tripwire is a number on this tree;
  * a tree compared with itself reads NULL, and the report names no metric;
  * the coordinator class the metrics key on is the one ``tests/structure.py`` keys on;
  * nothing the scheduled cycle, the what-if or an event callback reaches writes the coordinator's
    three hubs, except the producers CYCLE_HUB_WRITERS names (#1736), the pre-solve steps included;
  * the payload census reaches the away view, which today's tree publishes through an annotated
    parameter (counter C14, D7-s3-51).

    PYTHONPATH=tests/hastub python3 tests/arch_score_head.py
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT / "tools" / "audit"))

from harness import Results  # noqa: E402

from archscore import counters, score, vector  # noqa: E402
from archscore.metrics import common, footprint, hub_solve_writes, untyped_payload_keys  # noqa: E402

R = Results("architecture score on today's tree (R9-EG-A1)")

#: #1736: a solve plans from one record built on the loop, so every hub write
#: the scheduled cycle reaches (hub_solve_writes' roots: the cycle and the
#: what-if, R9-EG-A4) is a producer moving live state at the event that changed
#: it. The thermal parameters' producers -- a reading, a learner's adoption,
#: the cycle's carried corrections -- publish a new snapshot instead
#: (``_publish_params``, D7-s1-82), which is no site, so none is a row. Keyed
#: writer -> (the hub fields it writes, why). A writer or field outside this
#: table writes a solve-scoped value into shared state (#1736's class),
#: wherever in the cycle it sits. For example, #1887's round-1 review moved
#: one into the pre-solve step, which the solve-only roots did not reach.
_C = "coordinator:HeatPumpOptimizerCoordinator."
#: Empty since R11-SEAM-cycle-reporting (ADR-003, D7-s2-03): the comfort weight,
#: the one row this held, is published in a new context, which is no site.
CYCLE_HUB_WRITERS: dict[str, tuple[set[str], str]] = {}
LISTED = {(w, f) for w, (fields, _why) in CYCLE_HUB_WRITERS.items() for f in fields}
#: The planted writes the controls add: one in ``_solve_record``, which
#: the solve reaches through ``_pipeline``'s callables, one as the pre-solve step's last (#1887's round-1 probe).
_PLANT_AT = '        ctx = getattr(self, "_ctx", self)\n        n = len(horizon.prices)\n'
_PLANT = '        ctx._opt_config.peak_count = 3\n'
_PRESOLVE_AT = '        _publish_params(self, **self._model_corrections(dt_util.now()))\n'
_PRESOLVE = '        getattr(self, "_ctx", self)._opt_config.peak_count = 3\n'

#: #1776: the fragment-chain guard. ``params_over_10`` is a count, so a split
#: that decomposes nothing RAISES it (the pre-study's perturbation B3c), and a
#: keyword bag does not lower it (counter C11). The functions this group left
#: over the line are rows here, each with why; the ones the round converted
#: take the horizon, the weather series or a frozen record of their related
#: arrays instead of positional lists. A site the instrument returns that is
#: not a row is red, and a row the instrument no longer returns is red too --
#: the table shrinks only by a deliberate edit that says the function went
#: under. Keyed ``module.qualname``, never a line number.
PARAMS_OVER_10_LEFT = {
    "thermal_learning.replay_step":
        "the process-pool interval worker; pinned positional replay arguments "
        "when no room source is configured keep its scalar/optional signature",
    "optimizer.HeatPumpOptimizer._build_result":
        "keyword-only already, and every optional is one published result "
        "field; the OptimizationResult it assembles IS the record",
    "thermal_model.ThermalModel._simulate_step_single":
        "the per-step hot path takes scalars; a frozen per-step record "
        "allocated one object per simulated step, and the sysid rollout was "
        "already priced out of its harness budget once by per-sub-step work",
    "thermal_model.ThermalModel._simulate_step_two_zone":
        "the two-zone step twin; same per-step path, same disposition",
    "thermal_model.ThermalModel.simulate_step":
        "the public per-step entry, 12 production and 27 test call sites; "
        "its step conditions travel as scalars into the two models above",
    "emitter_learning.make_sample":
        "the cycle emitter-sample builder; every argument is an observed "
        "channel reading unpacked from the coordinator cycle",
    "optimizer._thermostat_demand_single":
        "the per-step single-zone baseline demand kernel; scalars avoid "
        "per-step allocation inside the optimizer rollout",
    "thermal_model.ThermalModel.simulate_trajectory_with_dhw":
        "the public coupled space+DHW rollout entry; carries optional "
        "horizon series alongside the base trajectory signature",
    "topology.rank_sensor_gaps":
        "a keyword-only scenario probe for the diagnostics estimate, every "
        "parameter an independent knob with a published default; a record "
        "would move those defaults into a second home",
    "valve_store.valve_two_zone_batch":
        "the per-step vectorized two-zone throttled store kernel; unpacked "
        "array arguments keep the hot batch solve allocation-free",
    "zone_physics.step_legacy_two_zone":
        "the per-step legacy two-zone scalar rollout helper; unpacked step "
        "arguments avoid per-sub-step record allocation",
    "valve_store.single_valve_rates":
        "the single-zone mixing-valve step law; existing positional callers "
        "fix its ten leading arguments while room_heat_kw extends free heat",
    "emitter_learning.make_sample":
        "keyword-only cycle/test sample constructor; every optional is one "
        "field of the Sample NamedTuple it assembles",
    "optimizer._thermostat_demand_single":
        "per-step single-zone thermostat demand kernel taking pre-extracted "
        "scalars in the inner loop without allocating a per-step record",
    "thermal_model.ThermalModel.simulate_trajectory_with_dhw":
        "public trajectory simulator taking initial state, schedules, weather "
        "and optional physical overrides; splitting would duplicate defaults",
    "valve_store.valve_two_zone_batch":
        "vectorized two-zone store step kernel taking pre-extracted arrays in "
        "the hot solver loop where per-step record allocation regresses CPU",
    "zone_physics.step_legacy_two_zone":
        "per-step two-zone physics kernel taking scalars and grouped tuples; "
        "same hot-path disposition as _simulate_step_two_zone",
}

#: The seven planted parameters the control appends to hold_demand_kw's
#: signature (four plus seven crosses the line).
_PARAM_PLANT = "".join(
    f"    extra_unplanned_{i}: float | None = None,\n" for i in range(7))
_PARAM_PLANT_AT = "    solar_mean: float = 0.0,\n) -> float:"


def param_sites(root: Path) -> list[str]:
    """``module.qualname`` for every function the fragment-chain guard counts."""
    pkg = common.load(str(root))
    trees = {m.name: m.tree for m in pkg.mods.values() if "." not in m.name}
    return footprint.params_over_10_sites(trees)


def planted_param_site() -> tuple[bool, list[str]]:
    """The positive control: today's package with one parameter planted on
    ``hold_demand_kw``. ``(planted, sites)``."""
    with tempfile.TemporaryDirectory(prefix="archscore-params-") as tmp:
        root = Path(tmp)
        shutil.copytree(ROOT / counters.PKG, root / counters.PKG,
                        ignore=shutil.ignore_patterns("__pycache__"))
        opt = root / counters.PKG / "optimizer.py"
        text = opt.read_text()
        if _PARAM_PLANT_AT not in text:
            return False, []
        opt.write_text(text.replace(_PARAM_PLANT_AT,
                                    _PARAM_PLANT + _PARAM_PLANT_AT, 1))
        return True, param_sites(root)


def hub_writers(root: Path) -> set[tuple[str, str]]:
    """(writer, hub.field) for every hub write the solve roots reach in ``root``."""
    with tempfile.TemporaryDirectory(prefix="archscore-hubs-") as tmp:
        flat = Path(tmp)
        counters.flatten(root, flat, inline=True)
        pkg = common.load(str(flat))
        eng = common.engine(pkg)
        out: set[tuple[str, str]] = set()
        for q in hub_solve_writes.roots(pkg):
            out |= {(x[4], f"{x[2]}.{x[3]}") for x in hub_solve_writes._sites(eng, q)}
        return out


def planted_writers(at: str, cut_after: str, plant: str) -> tuple[bool, set[tuple[str, str]]]:
    """A positive control: today's package with ``plant`` inserted after
    ``cut_after``, the head of the one occurrence of ``at``. ``(planted, writers)``."""
    with tempfile.TemporaryDirectory(prefix="archscore-plant-") as tmp:
        root = Path(tmp)
        shutil.copytree(ROOT / counters.PKG, root / counters.PKG,
                        ignore=shutil.ignore_patterns("__pycache__"))
        coord = root / counters.PKG / "coordinator.py"
        text = coord.read_text()
        if text.count(at) != 1:
            return False, set()
        cut = text.find(at) + len(cut_after)
        coord.write_text(text[:cut] + plant + text[cut:])
        return True, hub_writers(root)


def main() -> int:
    here = vector.measure(ROOT)
    missing = [m for m in (*vector.SCORE_METRICS, *vector.GATE_ONLY) if not isinstance(here.get(m), int)]
    R.check("every score metric and tripwire measures on today's tree", not missing,
            f"no value for {missing}; errors {[v for k, v in here.items() if k.endswith('_error')]}")
    R.check("a tree against itself reads NULL", score.delta(here, here)["verdict"] == "NULL")
    R.check("a tree against itself reports no metric moved",
            score.report(here, here).count("\n") == 0, score.report(here, here))
    structure = vector.load_structure(ROOT)
    R.check("the metrics and tests/structure.py key on the same coordinator class",
            common.COORD_CLASS == structure.COORDINATOR_CLASS_NAME,
            f"{common.COORD_CLASS} vs {structure.COORDINATOR_CLASS_NAME}")
    trees = structure.module_trees()
    shared, adjacent = structure.duplicate_clones(trees), counters.gapped_clones(structure, trees, gap=0)
    R.check("the score's clone census with no gap is the ratchet's census (C3 only widens it)",
            adjacent == shared, f"{len(adjacent)} classes vs {len(shared)}")
    wide = counters.gapped_clones(structure, trees)
    R.check("...and with any gap it keeps every class the ratchet finds",
            all(any(set(g) <= set(w) for w in wide) for g in shared))
    writers = hub_writers(ROOT)
    R.check("nothing the scheduled cycle reaches writes a hub but its listed producers (#1736)",
            writers <= LISTED,
            f"unlisted: {sorted(writers - LISTED)}: put the value in the solve's record, or "
            "list the producer with the event that moves it")
    for name, (at, cut_after, plant, writer) in {
        "where the solve builds its record": (_PLANT_AT, '        ctx = getattr(self, "_ctx", self)\n', _PLANT,
                                    _C + "_solve_record"),
        "in the pre-solve step": (_PRESOLVE_AT, _PRESOLVE_AT, _PRESOLVE, _C + "_refresh_model_corrections"),
    }.items():
        planted, seen = planted_writers(at, cut_after, plant)
        R.check(f"the hub check refuses a write planted {name}, and lists only it",
                planted and seen - LISTED == {(writer, "_opt_config.peak_count")},
                f"planted={planted}; unlisted {sorted(seen - LISTED)}")
    R.check("every listed producer is still reached, so the table holds no stale row",
            LISTED <= writers, f"stale: {sorted(LISTED - writers)}")
    common.reset_caches()
    pkg = common.load(str(ROOT))
    flow = untyped_payload_keys.Flow(pkg, common.engine(pkg))
    produced = flow.returned_keys(f"{common.COORD_MODULE}:{common.COORD_CLASS}._async_update_data")[0]
    away = flow.returned_keys("away:AwayState.as_dict")[0] if "away:AwayState.as_dict" in pkg.funcs else {}
    R.check("the payload census sees every key AwayState.as_dict publishes (C14: `_fold_away(state: AwayState)`)",
            bool(away) and set(away) <= set(produced),
            f"unseen {sorted(set(away) - set(produced))} of {len(away)}: the census lost a published dict, "
            "or the away view left the payload (then drop this check)")
    sites = param_sites(ROOT)
    R.check("the head census does not out-count the score's own guard (C4 can only add copies)",
            len(sites) <= here["params_over_10"],
            f"census {len(sites)} vs guard {here['params_over_10']}")
    R.check("every function over ten parameters is a dispositioned row (#1776)",
            set(sites) <= set(PARAMS_OVER_10_LEFT),
            f"unlisted: {sorted(set(sites) - set(PARAMS_OVER_10_LEFT))}: take the horizon, "
            "the weather series or a frozen record of the related arrays, or row the "
            "function here with why it stays over the line")
    R.check("every dispositioned row is still over the line, so the table holds no stale row",
            set(PARAMS_OVER_10_LEFT) <= set(sites),
            f"stale: {sorted(set(PARAMS_OVER_10_LEFT) - set(sites))}: drop the row -- the "
            "function went under the line")
    R.check("the guard's round target holds: no more than 14 over the line",
            len(sites) <= 14, f"{len(sites)} sites")
    planted, psites = planted_param_site()
    R.check("the guard refuses a parameter planted on a four-parameter function, and lists only it",
            planted and psites and sorted(set(psites) - set(sites)) == ["optimizer.hold_demand_kw"],
            f"planted={planted}; new {sorted(set(psites) - set(sites))}")
    # `calibrate.py --record --only` (#2373 friction): a subset record must not erase the other rows
    from archscore import calibrate
    old = {"a": {"verdict": "NULL"}, "b": {"verdict": "WORSENS"}, "_sensitivity": {"w x2.0": ["b"]}}
    got = {"a": {"verdict": "IMPROVES"}, "c": {"verdict": "NULL"}, "_sensitivity": {}}
    merged = calibrate.merged_record(old, got, {"a", "d"})
    R.check("a subset record replaces only its own cases' rows, and keeps every other row and _sensitivity",
            merged == {"a": {"verdict": "IMPROVES"}, "b": {"verdict": "WORSENS"},
                       "_sensitivity": {"w x2.0": ["b"]}}, f"{merged}")
    R.check("...and a listed case the run did not measure keeps no invented row",
            "d" not in merged and "c" not in merged, f"{sorted(merged)}")
    return R.close("ARCHITECTURE SCORE HEAD CHECKS")


if __name__ == "__main__":
    raise SystemExit(main())
