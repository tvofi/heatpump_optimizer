#!/usr/bin/env python3
"""Measure synchronous event-loop stall of prefill_offer.offered / name_match.matches.

Metric definition:
  Event-loop thread CPU (``time.thread_time()``) and asyncio 1 ms heartbeat
  max gap when ``prefill_offer.offered`` runs synchronously on the event loop
  (as called by ``config_flow.py:2891`` during fresh setup).

Command:
  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D9/s1-twin/name_match_loop.py
Perturbation:
  --perturb entities_300   (300 temp entities across 10 devices vs 20; expected up: ~15x score_name calls and loop ms)
  --perturb null_humidity  (300 humidity entities failing hard unit/class filter; expected to_zero: 0 score_name calls)

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  20 temp entities: ~75 ms host (~0.38 s Pi at F=5)
  100 temp entities: ~380 ms host (~1.9 s Pi at F=5, exceeds B2 100 ms even on Xeon!)
  300 temp entities: ~1150 ms host (~5.8 s Pi at F=5)
  null_humidity (300 entities): 0 score_name calls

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
import asyncio
import resource
import sys
import time

sys.path.insert(0, "tests/hastub")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from heatpump_optimizer import device_prefill, name_match, prefill_offer


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except OSError:
        return 0


def _load1() -> float:
    return float(os.getloadavg()[0])


def _make_registry(n_entities: int, n_devices: int, *, humidity_only: bool = False) -> dict[str, list[device_prefill.EntityRecord]]:
    devices: dict[str, list[device_prefill.EntityRecord]] = {}
    for i in range(n_entities):
        did = f"device_{i % n_devices:02d}"
        if humidity_only:
            rec = device_prefill.EntityRecord(
                platform="zigbee2mqtt",
                unique_id=f"z2m_hum_{i}",
                entity_id=f"sensor.room_{i}_humidity",
                original_name=f"Room {i} Humidity",
                translation_key="humidity",
                device_class="humidity",
                unit="%",
                state_class="measurement",
            )
        else:
            rec = device_prefill.EntityRecord(
                platform="generic_modbus",
                unique_id=f"dev_{i % n_devices}_probe_{i}",
                entity_id=f"sensor.dev{i % n_devices}_probe_{i}_temperature",
                original_name=f"Device {i % n_devices} Probe {i} Temperature",
                translation_key=f"probe_{i}_temperature",
                device_class="temperature",
                unit="°C",
                state_class="measurement",
            )
        devices.setdefault(did, []).append(rec)
    return devices


async def _measure_on_loop(devices: dict[str, list[device_prefill.EntityRecord]]) -> dict[str, float]:
    score_calls = 0
    token_calls = 0
    orig_score = name_match.score_name
    orig_tokens = name_match.tokens

    def w_score(name: str, phrase: str) -> float:
        nonlocal score_calls
        score_calls += 1
        return orig_score(name, phrase)

    def w_tokens(text: str):
        nonlocal token_calls
        token_calls += 1
        return orig_tokens(text)

    gaps_ms: list[float] = []
    done = False

    async def _hb():
        prev = time.perf_counter()
        while not done:
            await asyncio.sleep(0.001)
            now = time.perf_counter()
            gaps_ms.append((now - prev) * 1000.0)
            prev = now

    name_match.score_name = w_score
    name_match.tokens = w_tokens
    try:
        hb = asyncio.create_task(_hb())
        await asyncio.sleep(0.005)
        gaps_ms.clear()
        p0 = time.process_time()
        t0 = time.thread_time()
        w0 = time.perf_counter()
        # Synchronous call on the event loop thread, matching config_flow.py:2891!
        found = prefill_offer.offered(devices)
        wall_ms = (time.perf_counter() - w0) * 1000.0
        proc_ms = (time.process_time() - p0) * 1000.0
        thr_ms = (time.thread_time() - t0) * 1000.0
        await asyncio.sleep(0.005)
        done = True
        await hb
    finally:
        name_match.score_name = orig_score
        name_match.tokens = orig_tokens

    return {
        "devices": len(devices),
        "entities": sum(len(v) for v in devices.values()),
        "offered": len(found),
        "score_calls": score_calls,
        "token_calls": token_calls,
        "wall_ms": wall_ms,
        "proc_ms": proc_ms,
        "thr_ms": thr_ms,
        "max_gap_ms": max(gaps_ms) if gaps_ms else 0.0,
        "pi_s": proc_ms * 5.0 / 1000.0,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=("none", "entities_300", "null_humidity"), default="none")
    args = ap.parse_args()

    if args.perturb != "none":
        hum = args.perturb == "null_humidity"
        n_ent = 300
        r = asyncio.run(_measure_on_loop(_make_registry(n_ent, 10, humidity_only=hum)))
        print(f"RESULT perturb={args.perturb} label")
        print(f"RESULT score_name_calls={int(r['score_calls'])} count")
        print(f"RESULT tokens_calls={int(r['token_calls'])} count")
        print(f"RESULT loop_thread_ms={r['thr_ms']:.3f} ms")
        print(f"RESULT max_gap_ms={r['max_gap_ms']:.2f} ms")
        print(f"RESULT pi_s={r['pi_s']:.4f} s")
        tf = r["proc_ms"] / r["thr_ms"] if r["thr_ms"] > 0 else 1.0
        print(f"RESULT thread_factor={tf:.4f} ratio")
        print(f"RESULT load1={_load1():.3f} load")
        print(f"RESULT swapins={_swapins()} count")
        return

    configs = [
        ("null_humidity_300", 300, 10, True),
        ("temp_20_1dev", 20, 1, False),
        ("temp_50_5dev", 50, 5, False),
        ("temp_100_10dev", 100, 10, False),
        ("temp_300_10dev", 300, 10, False),
    ]
    rows = []
    for label, n_ent, n_dev, hum in configs:
        r = asyncio.run(_measure_on_loop(_make_registry(n_ent, n_dev, humidity_only=hum)))
        rows.append((label, r))
        print(f"{label:18s} ent={r['entities']:3d} dev={r['devices']:2d} score={r['score_calls']:6d} tok={r['token_calls']:7d} thr={r['thr_ms']:7.2f}ms gap={r['max_gap_ms']:7.2f}ms pi={r['pi_s']:.3f}s")

    by = dict(rows)
    print(f"RESULT null_score_name_calls={by['null_humidity_300']['score_calls']} count")
    print(f"RESULT temp_20_score_calls={by['temp_20_1dev']['score_calls']} count")
    print(f"RESULT temp_20_thr_ms={by['temp_20_1dev']['thr_ms']:.2f} ms")
    print(f"RESULT temp_20_pi_s={by['temp_20_1dev']['pi_s']:.3f} s")
    print(f"RESULT temp_100_thr_ms={by['temp_100_10dev']['thr_ms']:.2f} ms")
    print(f"RESULT temp_100_max_gap_ms={by['temp_100_10dev']['max_gap_ms']:.2f} ms")
    print(f"RESULT temp_100_pi_s={by['temp_100_10dev']['pi_s']:.3f} s")
    print(f"RESULT temp_300_score_calls={by['temp_300_10dev']['score_calls']} count")
    print(f"RESULT temp_300_tokens_calls={by['temp_300_10dev']['token_calls']} count")
    print(f"RESULT temp_300_thr_ms={by['temp_300_10dev']['thr_ms']:.2f} ms")
    print(f"RESULT temp_300_max_gap_ms={by['temp_300_10dev']['max_gap_ms']:.2f} ms")
    print(f"RESULT temp_300_pi_s={by['temp_300_10dev']['pi_s']:.3f} s")
    tot_p = sum(r["proc_ms"] for _, r in rows)
    tot_t = sum(r["thr_ms"] for _, r in rows)
    tf = tot_p / tot_t if tot_t > 0 else 1.0
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.3f} load")
    print(f"RESULT swapins={_swapins()} count")


if __name__ == "__main__":
    main()
