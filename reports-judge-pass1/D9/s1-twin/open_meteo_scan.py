#!/usr/bin/env python3
"""Measure Open-Meteo IrradianceSeries.mean_over linear-scan CPU per cycle.

Metric definition:
  ``time.thread_time()`` on the event-loop thread inside
  ``coordinator._apply_open_meteo`` + ``open_meteo.overlay_humidity_snow``
  (and total ``IrradianceSeries.mean_over`` loop iterations) per cycle.

Command:
  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D9/s1-twin/open_meteo_scan.py
Perturbation:
  --perturb scale_10x   (10x forecast/observed series points; expected up: ~10x mean_over iters and loop_ms)
  --perturb horizon_48h (192 steps instead of 96; expected up: ~2x mean_over iters and loop_ms)
  --perturb null_empty  (empty OpenMeteoSolar series; expected to_zero: 0 iterations)

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  24h/1x (288 forecast + 432 observed + 72 hourly): ~30 ms host (~0.15 s Pi at F=5)
  48h/1x: ~60 ms host (~0.30 s Pi at F=5)
  24h/10x: ~300 ms host (~1.50 s Pi at F=5, exceeds B3 0.5 s)

Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Intel Xeon @ 2.00GHz, 4 vCPU, Python 3.14.7, numpy 2.5.5, scipy 1.18.1
"""
from __future__ import annotations

import os

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import argparse
import resource
import sys
import time
from datetime import datetime, timedelta, timezone

import numpy as np

sys.path.insert(0, "tests/hastub")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import harness
from heatpump_optimizer import open_meteo
from heatpump_optimizer.open_meteo import IrradianceSeries, OpenMeteoSolar, overlay_humidity_snow


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except OSError:
        return 0


def _load1() -> float:
    return float(os.getloadavg()[0])


def _make_client(hass, now: datetime, scale: int, empty: bool = False) -> OpenMeteoSolar:
    client = OpenMeteoSolar(hass, 59.33, 18.06)
    if empty:
        return client
    base = now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=2)
    f_n, h_n, o_n = 288 * scale, 72 * scale, 432 * scale
    f_step = timedelta(minutes=15) / scale
    h_step = timedelta(hours=1) / scale
    o_step = timedelta(minutes=10) / scale
    client._forecast = IrradianceSeries(
        tuple(base + f_step * (i + 1) for i in range(f_n)),
        tuple(float(max(0.0, 400.0 * np.sin(np.pi * (i % 96) / 96.0))) for i in range(f_n)),
        f_step,
    )
    client._humidity = IrradianceSeries(
        tuple(base + h_step * (i + 1) for i in range(h_n)),
        tuple(75.0 for _ in range(h_n)),
        h_step,
    )
    client._snowfall = IrradianceSeries(
        tuple(base + h_step * (i + 1) for i in range(h_n)),
        tuple(0.2 if i % 6 == 0 else 0.0 for i in range(h_n)),
        h_step,
    )
    client._observed = IrradianceSeries(
        tuple(base - timedelta(days=2) + o_step * (i + 1) for i in range(o_n)),
        tuple(float(max(0.0, 350.0 * np.sin(np.pi * (i % 144) / 144.0))) for i in range(o_n)),
        o_step,
    )
    return client


def _measure(scale: int, n_steps: int, empty: bool = False, repeats: int = 5) -> dict[str, float]:
    hass = harness.FakeHass()
    now = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    step = timedelta(minutes=15)
    client = _make_client(hass, now, scale, empty=empty)

    calls = 0
    iters = 0
    orig = IrradianceSeries.mean_over

    def hooked(self_s: IrradianceSeries, start: datetime, end: datetime):
        nonlocal calls, iters
        calls += 1
        iters += len(self_s.times)
        return orig(self_s, start, end)

    IrradianceSeries.mean_over = hooked
    try:
        # Warm 1 pass
        for i in range(n_steps):
            client.irradiance_for(midnight + step * i, step)
        overlay_humidity_snow(client, [80.0] * n_steps, [0.0] * n_steps, midnight, step, 0)

        calls = 0
        iters = 0
        p0 = time.process_time()
        t0 = time.thread_time()
        w0 = time.perf_counter()
        for _ in range(repeats):
            for i in range(n_steps):
                client.irradiance_for(midnight + step * i, step)
            overlay_humidity_snow(client, [80.0] * n_steps, [0.0] * n_steps, midnight, step, 0)
        wall_ms = (time.perf_counter() - w0) * 1000.0 / repeats
        proc_ms = (time.process_time() - p0) * 1000.0 / repeats
        thr_ms = (time.thread_time() - t0) * 1000.0 / repeats
    finally:
        IrradianceSeries.mean_over = orig

    return {
        "scale": scale,
        "n_steps": n_steps,
        "calls": calls / repeats,
        "iters": iters / repeats,
        "wall_ms": wall_ms,
        "proc_ms": proc_ms,
        "thr_ms": thr_ms,
        "pi_s": proc_ms * 5.0 / 1000.0,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=("none", "scale_10x", "horizon_48h", "null_empty"), default="none")
    args = ap.parse_args()

    if args.perturb != "none":
        scale = 10 if args.perturb == "scale_10x" else 1
        n_steps = 192 if args.perturb == "horizon_48h" else 96
        empty = args.perturb == "null_empty"
        r = _measure(scale, n_steps, empty=empty)
        print(f"RESULT perturb={args.perturb} label")
        print(f"RESULT mean_over_calls={int(r['calls'])} count")
        print(f"RESULT mean_over_iters={int(r['iters'])} count")
        print(f"RESULT loop_thread_ms={r['thr_ms']:.3f} ms")
        print(f"RESULT pi_s={r['pi_s']:.4f} s")
        tf = r["proc_ms"] / r["thr_ms"] if r["thr_ms"] > 0 else 1.0
        print(f"RESULT thread_factor={tf:.4f} ratio")
        print(f"RESULT load1={_load1():.3f} load")
        print(f"RESULT swapins={_swapins()} count")
        return

    rows = [
        ("null_empty_24h", _measure(1, 96, empty=True)),
        ("base_1x_24h", _measure(1, 96)),
        ("base_1x_48h", _measure(1, 192)),
        ("base_2x_24h", _measure(2, 96)),
        ("base_5x_24h", _measure(5, 96)),
        ("base_10x_24h", _measure(10, 96, repeats=3)),
    ]
    tot_p = sum(r["proc_ms"] for _, r in rows)
    tot_t = sum(r["thr_ms"] for _, r in rows)
    for label, r in rows:
        print(f"{label:18s} steps={r['n_steps']:3d} scale={r['scale']:2d}x calls={int(r['calls']):3d} iters={int(r['iters']):7d} thr={r['thr_ms']:7.3f}ms pi={r['pi_s']:.4f}s")
    by = dict(rows)
    print(f"RESULT null_mean_over_iters={int(by['null_empty_24h']['iters'])} count")
    print(f"RESULT base_1x_24h_iters={int(by['base_1x_24h']['iters'])} count")
    print(f"RESULT base_1x_24h_ms={by['base_1x_24h']['thr_ms']:.3f} ms")
    print(f"RESULT base_1x_24h_pi_s={by['base_1x_24h']['pi_s']:.4f} s")
    print(f"RESULT base_1x_48h_iters={int(by['base_1x_48h']['iters'])} count")
    print(f"RESULT base_1x_48h_ms={by['base_1x_48h']['thr_ms']:.3f} ms")
    print(f"RESULT base_1x_48h_pi_s={by['base_1x_48h']['pi_s']:.4f} s")
    print(f"RESULT base_10x_24h_iters={int(by['base_10x_24h']['iters'])} count")
    print(f"RESULT base_10x_24h_ms={by['base_10x_24h']['thr_ms']:.3f} ms")
    print(f"RESULT base_10x_24h_pi_s={by['base_10x_24h']['pi_s']:.4f} s")
    print(f"RESULT ratio_10x_to_1x={by['base_10x_24h']['thr_ms']/max(by['base_1x_24h']['thr_ms'],1e-6):.2f} ratio")
    tf = tot_p / tot_t if tot_t > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.3f} load")
    print(f"RESULT swapins={_swapins()} count")


if __name__ == "__main__":
    main()
