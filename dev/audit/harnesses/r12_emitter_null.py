"""R12-OWNER-EMITTER-CONDUCTANCE: at evidence 0, and wherever a stay holds, the model is the base's to the bit.

Over the rows of tests/generality_matrix.py's covering array, each from ``ThermalParameters.from_config``:
(a) 24 h of a fixed 15 min schedule of three power levels through ``simulate_trajectory`` (rooms, tanks),
(b) ``flow_target_for_indoor(21, t)`` and ``curve_flow_temp(t)`` at -20, -5 and 10 degC,
(c) one ``optimize()`` over 6 h at 30 min where the row allows it (else the refusal's text).
This tree at ``emitter_evidence`` 0 against ``--base``, floats compared as hex; then this tree at 1 against
itself at 0. Two floors of one kind stand still, and the array answers both floors alike, so copies of its
valve rows with radiators above and floor heating below are added to the second part through the config keys.

usage: PYTHONPATH=tests/hastub:tests:custom_components OPENBLAS_NUM_THREADS=1 python3 dev/audit/harnesses/r12_emitter_null.py --base <other checkout>
The population is this tree's; where it cannot be read here, the base's, and the output says so.

The claim is false where ``differing`` is not 0, or where ``stays_differing`` is not 0. A trajectory or flow call that raises exits 1 too. ``moved=0``
proves nothing either way (the harness was not looking) and exits 1."""
import argparse
import dataclasses as dc
import json
import os
import subprocess
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
             "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np  # noqa: E402


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)
TEMPS = (-20.0, -5.0, 10.0)
WORKERS = 2


def _paths(repo):
    return [str(repo / p) for p in ("tests/hastub", "tests", "custom_components")]


def _exact(x):
    a = np.asarray(x)
    if a.dtype.kind not in "fiub":
        return None
    return [float(v).hex() for v in a.astype(float).ravel()]


def measure(job):
    """One config's results as {name: hex floats or text}; ``evidence`` None leaves the params as built."""
    config, climate, shape, evidence = job
    from profiles import prices, solve_inputs, weather

    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries

    params = ThermalParameters.from_config(config)
    info = {}
    if evidence is not None:
        from heatpump_optimizer.emitters import evidence_stay

        params = dc.replace(params, emitter_evidence=evidence)
        info["stay"] = evidence_stay(params)
    model = ThermalModel(params)
    out = {}

    def attempt(name, fn):
        try:
            out.update({k: v for k, v in fn().items() if v is not None})
        except Exception as exc:
            out[name] = f"{type(exc).__name__}: {exc}"

    when = __import__("datetime").datetime(2026, 1, 15)
    ot, wi, ra, so = (np.asarray(a, dtype=float) for a in weather(climate, when))
    price = np.asarray(prices(shape, when), dtype=float)

    def state():
        return ThermalState(
            room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(ot[0]), dhw_temperature=50.0,
            dhw_hours_since_legionella=20.0, upper_floor_temperature=21.0, lower_floor_temperature=21.0,
            buffer_tank_temperature=40.0, wood_tank_temperature=45.0 if params.wood_tank_configured else None)

    def trajectory():
        power = np.repeat(np.tile([1.0, 0.0, 0.5], 8), 4) * params.max_electrical_power
        tracks = model.simulate_trajectory(state(), power, WeatherSeries(
            outdoor_temps=ot[:96], wind_speeds=wi[:96], precipitation=ra[:96], solar_radiation=so[:96]), dt_hours=0.25)
        return {f"track{i}": None if t is None else _exact(t) for i, t in enumerate(tracks)}

    def flows():
        curve = [model.curve_flow_temp(t) for t in TEMPS]
        return {"flow_target": _exact([model.flow_target_for_indoor(21.0, t) for t in TEMPS]),
                "curve_flow": [None if c is None else float(c).hex() for c in curve]}

    def solve():
        base = OptimizationConfig.from_mapping(config)
        keep = ("target_temp", "min_temp", "max_temp", "comfort_temp_day", "comfort_temp_night", "day_start_hour",
                "day_end_hour", "price_weight", "comfort_weight", "clamp_planned_levels")
        cfg = OptimizationConfig(horizon_hours=6.0, time_step_minutes=30, **{k: getattr(base, k) for k in keep})
        sl = slice(0, 24, 2)
        res = HeatPumpOptimizer(model, cfg).optimize(inputs=solve_inputs(
            initial_state=state(), prices=price[sl], outdoor_temps=ot[sl], wind_speeds=wi[sl], precipitation=ra[sl],
            solar_radiation=so[sl], start_time=when))
        got = {}
        for f in dc.fields(res):
            if any(w in f.name for w in ("duration", "elapsed", "solve_time", "seconds")):
                continue
            v = getattr(res, f.name)
            if isinstance(v, (int, float, list, tuple, np.ndarray)) and (hexed := _exact(v)) is not None:
                got[f"opt.{f.name}"] = hexed
        got["opt.status"] = str(res.status)
        return got

    attempt("trajectory", trajectory)
    attempt("flows", flows)
    attempt("optimize", solve)
    return {"values": out, "slab_direct": bool(params.slab_fed_direct and params.two_zone_enabled), **info}


def pooled(jobs):
    with ProcessPoolExecutor(WORKERS) as pool:
        return list(pool.map(measure, jobs, chunksize=4))


def in_base(base, jobs):
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(_paths(base))}
    x = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--child"], input=json.dumps(jobs),
                       capture_output=True, text=True, cwd=base, env=env)
    if x.returncode:
        sys.exit(f"base run failed:\n{x.stderr[-3000:]}")
    return json.loads(x.stdout.splitlines()[-1])


def differences(a, b):
    """{name: largest relative difference, or None where not two equal-length float lists}."""
    got = {}
    for k in sorted(set(a) | set(b)):
        x, y = a.get(k), b.get(k)
        if x == y:
            continue
        rel = None
        if isinstance(x, list) and isinstance(y, list) and len(x) == len(y) and None not in x + y:
            p, q = (np.array([float.fromhex(v) for v in s]) for s in (x, y))
            rel = float(np.max(np.abs(p - q) / np.maximum(np.maximum(np.abs(p), np.abs(q)), 1e-300)))
        got[k] = rel
    return got


def shown(diff):
    return " ".join(f"{k}({'shape/text' if r is None else f'{r:.1e}'})" for k, r in diff.items())


def rows_of(base):
    """(label, config, climate, price shape) per covering-array row."""
    sys.path[:0] = [*_paths(ROOT), str(ROOT / "tests")]
    import generality_matrix as g

    try:
        axes, _, spec = g.load_population(ROOT)
    except Exception as exc:
        print(f"POPULATION read from --base: this tree's cannot be read ({exc})", flush=True)
        axes, _, spec = g.load_population(base)
    return [(f"row_{i:03d}", g.row_to_config(row, spec), row["climate"], row["price_shape"])
            for i, row in enumerate(g.generate_covering_array(axes))]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", type=Path, required=True)
    base = ap.parse_args().base.resolve()
    rows = rows_of(base)

    jobs = [(c, cl, sh, None) for _, c, cl, sh in rows]
    theirs = in_base(base, jobs)
    zero = pooled([(c, cl, sh, 0.0) for _, c, cl, sh in rows])

    differing, last_bit = 0, []
    for (label, *_), here, there in zip(rows, zero, theirs):
        diff = differences(here["values"], there["values"])
        if not diff:
            continue
        differing += 1
        flow = diff.get("flow_target")
        if here["slab_direct"] and flow is not None and flow <= 1e-15:
            last_bit.append(flow)
        print(f"DIFFERS {label} slab_direct={int(here['slab_direct'])}: {shown(diff)}")
    print(f"DIRECT_SLAB_LAST_BIT rows={len(last_bit)} max_rel={max(last_bit, default=0.0):.3e} unit=flow_target")
    refused = Counter(k for r in zero for k in ("trajectory", "flows", "optimize") if k in r["values"])
    print(f"RAISED_HERE {dict(refused)}")
    print(f"RESULT rows={len(rows)} differing={differing} unit=count", flush=True)

    from heatpump_optimizer import const, mixing_valve
    from heatpump_optimizer.thermal_model import ThermalParameters

    extra = []
    for label, c, cl, sh in rows:
        p = ThermalParameters.from_config(c)
        if p.two_zone_enabled and mixing_valve.is_throttling(p.mixing_valve_mode):
            answered = {**c, const.CONF_UPPER_EMITTER: "radiators", const.CONF_LOWER_EMITTER: "floor"}
            extra.append((label + "+answers", answered, cl, sh))
    zero_x = pooled([(c, cl, sh, 0.0) for _, c, cl, sh in extra])
    everything = rows + extra
    one = pooled([(c, cl, sh, 1.0) for _, c, cl, sh in everything])

    moved, stay_diff, stays, free = 0, 0, Counter(), Counter()
    for (label, *_), at0, at1 in zip(everything, zero + zero_x, one):
        diff = differences(at0["values"], at1["values"])
        moved += bool(diff)
        kind = "copy" if "+" in label else "array"
        if at1["stay"] is None:
            free[kind, "moved" if diff else "same"] += 1
            continue
        stays[at1["stay"]] += 1
        if diff:
            stay_diff += 1
            print(f"STAY DIFFERS {label} {at1['stay']}: {shown(diff)}")
    for why, n in sorted(stays.items()):
        print(f"STAY {why} rows={n}")
    for (kind, what), n in sorted(free.items()):
        print(f"NO_STAY {kind} {what} rows={n}")
    print(f"ADDED copies={len(extra)}")
    print(f"RESULT forced_rows={len(everything)} moved={moved} stays_differing={stay_diff} unit=count")
    if not moved:
        print("it was not looking: no row moved at evidence 1")
    return 1 if differing or stay_diff or not moved or refused["trajectory"] or refused["flows"] else 0


if __name__ == "__main__":
    if "--child" in sys.argv:
        print(json.dumps(pooled(json.load(sys.stdin))))
    else:
        sys.exit(main())
