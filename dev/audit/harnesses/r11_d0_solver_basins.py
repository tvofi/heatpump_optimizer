#!/usr/bin/env python3
"""R11-D0-SOLVER-BASINS (D0-s1-01): which seed of the DHW path's first space multi-start wins, and can a cheaper descent reach it.

Records the first ``optimizer._multi_start_minimize`` call that carries
``args`` (the DHW path's ``_solve_space`` multi-start) on each cell, with its
objective, bounds, candidates and the reference thermostat's schedule, then
drives that same callable. Because the solve memo is evaluation-only, a seed
set's result is the minimum over its seeds refined alone, so a per-seed
refinement says which set holds the winning basin.

  probe   every production candidate (prodN), the clipped reference (ref), and
          the reference-energy price-ranked seeds at 1.0x, 0.35x and 0.2x
          (refrankF: the thermostat-anchored seeds the space-only path has
          and the DHW path lacks). It also tests the guess-energy 0.2x seed
          (guessdeep), refining each alone through production's
          ``_multi_start_minimize``. One CELL line (prod = the shipped
          first-call objective) and one seed line per seed: refined objective
          and d = refined - prod.

  screen  truncated-descent screening: every probe seed K L-BFGS-B
          iterations (K in 5, 10, 20), then the top 3 or 5 by short value
          refined in full. A cell with d < 0 at every K is a screen that finds
          the winning basin; cpu is the screen plus the refinement.

  conv    iterated polish: each production seed and the two thermostat
          seeds through six successive ``_lbfgsb_run`` restarts, printing the
          objective after each and the first and last stop message.

Cells: winter_typical and winter_moderate (the finder's two-zone cells), and
flat two-zone (the null control: no thermostat seed should beat the shipped
plan where the prices hold no arbitrage). Other cells are flat-48h, combi,
priced-stops, wood-coil and wood-coil-unsensed (the other DHW arms the seed set serves).

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_d0_solver_basins.py probe [cell ...]
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_d0_solver_basins.py screen [cell ...]
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_d0_solver_basins.py conv cell [cell ...]

Count key: the call's own objective at the x production returns, never an
input attribute. Values are BLAS-dependent floats: run under
``tools/audit/seat/cloud-setup.sh`` (OPENBLAS_CORETYPE pinned) and compare
runs from one kernel class. cpu figures are process seconds on a shared box.
Writes nothing.
"""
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

import os
import sys
import time
from unittest import mock

ROOT = repo_root(__file__)
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "custom_components")]

import numpy as np  # noqa: E402

import golden  # noqa: E402
from profiles import DT, solve_inputs  # noqa: E402
import heatpump_optimizer.optimizer as m  # noqa: E402

REAL = m._multi_start_minimize
WOOD = dict(golden.SCENARIOS["wood_coil"])
CELLS = {
    "winter_typical": dict(two_zone=True, price_profile="winter_typical"),
    "winter_moderate": dict(two_zone=True, price_profile="winter_moderate"),
    "flat": dict(two_zone=True, price_profile="flat"),
    "flat-48h": dict(price_profile="flat", hours=48),
    "combi": dict(config_overrides={
        "mixing_valve_mode": "smart_write", "combi_potable_volume_l": 40.0,
        "combi_store": "unasked", "buffer_tank_volume": 272.0, "dhw_tank_volume": 272.0, "buffer_cooling_rate": 0.1586304011911672, "dhw_cooling_rate": 0.1586304011911672}),
    "priced-stops": dict(two_zone=True, opt_overrides={
        "cycling_cost": 0.5, "duty_switch_stop_probability": (0.3, 0.3),
        "duty_switch_off_seconds": (600.0, 600.0)}),
    "wood-coil": WOOD,
    "wood-coil-unsensed": dict(WOOD, state_overrides=dict(
        WOOD["state_overrides"], wood_tank_temperature=None)),
}


def record(spec):
    """Solve one cell, keeping the first multi-start call that has ``args``."""
    s = golden.make(dhw=True, **spec)
    o = s["optimizer"]
    first = {}
    real_base = o._compute_baseline_power

    def rec_ms(objective, candidates, bounds, *a, **kw):
        t = time.process_time()
        res = REAL(objective, candidates, bounds, *a, **kw)
        if "objective" not in first and kw.get("args"):
            first.update(objective=objective, candidates=list(candidates), bounds=bounds,
                         kw=dict(kw), x=np.asarray(res.x, float), cpu=time.process_time() - t)
        return res

    def rec_base(*a, **kw):
        out = real_base(*a, **kw)
        first.setdefault("reference", np.asarray(out[0], float))
        return out

    t0 = time.process_time()
    with mock.patch.object(m, "_multi_start_minimize", rec_ms), \
            mock.patch.object(o, "_compute_baseline_power", rec_base):
        o.optimize(inputs=solve_inputs(
            initial_state=s["state"], prices=s["prices"], outdoor_temps=s["outdoor"],
            wind_speeds=s["wind"], precipitation=s["rain"], solar_radiation=s["solar"],
            start_time=golden.START))
    first["solve_cpu"] = time.process_time() - t0
    first["prices"] = s["prices"]
    first["p_max"] = o.model.params.max_electrical_power
    return first


def seeds_of(f, fractions):
    """Production's candidates, then the reference- and guess-anchored seeds."""
    lo, hi = (np.array(b, float) for b in zip(*f["bounds"]))
    p = f["prices"][:len(lo)]
    seeds = {f"prod{i}": c for i, c in enumerate(f["candidates"])}
    if "reference" in f:
        ref = f["reference"][:len(lo)]
        e = float(np.sum(np.minimum(ref, hi)) * DT)
        if 1.0 in fractions:
            seeds["ref"] = np.clip(ref, lo, hi)
        for fr in fractions:
            seeds[f"refrank{fr}"] = np.clip(m._price_ranked_start(p, e * fr, f["p_max"], DT), lo, hi)
    if 1.0 in fractions:
        gk = float(np.sum(f["candidates"][0]) * DT)
        seeds["guessdeep"] = np.clip(m._price_ranked_start(
            p, gk * m._DEEP_LOW_ENERGY_START_FRACTION, f["p_max"], DT), lo, hi)
    return seeds


FULL = (1.0, m._LOW_ENERGY_START_FRACTION, m._DEEP_LOW_ENERGY_START_FRACTION)


def probe(name):
    f = record(CELLS[name])
    obj, args = f["objective"], f["kw"]["args"]
    prod = float(obj(f["x"], *args))
    print(f"CELL {name} prod={prod:.6f} ncand={len(f['candidates'])} "
          f"first_cpu={f['cpu']:.2f}s solve_cpu={f['solve_cpu']:.2f}s", flush=True)
    for k, c in seeds_of(f, FULL).items():
        t = time.process_time()
        r = REAL(obj, [c], f["bounds"], **f["kw"])
        v = float(obj(np.asarray(r.x, float), *args))
        print(f"  seed {k:14s} start={float(obj(c, *args)):12.4f} refined={v:.6f} "
              f"d={v - prod:+.6f} cpu={time.process_time() - t:.2f}s", flush=True)


def screen(name):
    f = record(CELLS[name])
    kw = f["kw"]
    obj, args = f["objective"], kw["args"]
    prod = float(obj(f["x"], *args))
    seeds = seeds_of(f, FULL)
    print(f"CELL {name} prod={prod:.6f} first_cpu={f['cpu']:.2f} maxiter={kw.get('maxiter')}", flush=True)
    for K in (5, 10, 20):
        t = time.process_time()
        short = {}
        for k, c in seeds.items():
            r = m._lbfgsb_run(obj, kw.get("batch_objective"), c, f["bounds"], args, K)
            short[k] = (float(obj(r.x, *args)), np.asarray(r.x, float))
        tshort = time.process_time() - t
        order = sorted(short, key=lambda k: short[k][0])
        for keep in (3, 5):
            t = time.process_time()
            res = REAL(obj, [short[k][1] for k in order[:keep]], f["bounds"], **kw)
            v = float(obj(res.x, *args))
            print(f"  K={K:2d} keep={keep} top={order[:keep]} result={v:.6f} d={v - prod:+.6f} "
                  f"cpu={tshort + time.process_time() - t:.2f}", flush=True)


def conv(name):
    f = record(CELLS[name])
    kw = f["kw"]
    obj, args = f["objective"], kw["args"]
    lo, hi = (np.array(b, float) for b in zip(*f["bounds"]))
    seeds = seeds_of(f, (m._LOW_ENERGY_START_FRACTION, m._DEEP_LOW_ENERGY_START_FRACTION))
    print(f"CELL {name} n={len(lo)} maxiter={kw.get('maxiter')}", flush=True)
    for k, c in seeds.items():
        x, vals, info = c, [], []
        for _ in range(6):
            r = m._lbfgsb_run(obj, kw.get("batch_objective"), x, f["bounds"], args, kw.get("maxiter", 300))
            x = np.asarray(r.x, float)
            vals.append(float(obj(x, *args)))
            info.append(f"{r.nit}/{str(r.message)[:22]}")
        interior = int(np.sum((x > lo + 1e-6) & (x < hi - 1e-6)))
        print(f"  {k:12s} " + " ".join(f"{v:.4f}" for v in vals)
              + f" interior={interior} | {info[0]} | {info[-1]}", flush=True)


def main(argv):
    if not argv or argv[0] not in ("probe", "screen", "conv"):
        sys.exit(__doc__)
    cmd, cells = argv[0], argv[1:]
    if cmd == "conv" and not cells:
        sys.exit("conv needs at least one cell: " + ", ".join(CELLS))
    for name in cells or list(CELLS):
        if name not in CELLS:
            sys.exit(f"unknown cell {name!r}: " + ", ".join(CELLS))
        {"probe": probe, "screen": screen, "conv": conv}[cmd](name)


if __name__ == "__main__":
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    main(sys.argv[1:])
