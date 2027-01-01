#!/usr/bin/env python3
"""Measure retained bytes (tracemalloc + deep getsizeof) and subprocess ru_maxrss.

Metric: tracemalloc and deep sys.getsizeof of every coordinator collection
(d9-collections), coordinator helper object, and WeakKeyDictionary side table
across N cycles of a replay fixture, as slope per cycle after 200 warm-up cycles,
plus clean subprocess ru_maxrss and attributable RSS.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2-twin/h_retained.py --fixture synthetic --cycles 1100
Expected: post-warmup slope <= 199 B/cycle (B4) and subprocess ru_maxrss <= 128 MiB (B5); tolerance exact for counts, provisional for RSS/CPU.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, 15 GiB RAM (shared cloud container).
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import argparse
import asyncio
import gc
import importlib
import json
import resource
import subprocess
import sys
import tempfile
import time
import tracemalloc
import weakref
from collections.abc import Mapping
from datetime import timedelta
from pathlib import Path
from typing import Any

for _p in ("tests/hastub", "tests", "custom_components"):
    if _p not in sys.path:
        sys.path.insert(0, _p)

_D9_COLLECTIONS = (
    "_ecl110_last_payload",
    "_energy_totals",
    "_immersion_events",
    "_month_reports",
    "_pending_prediction",
    "_prices",
    "_pv_summary",
    "_score_day",
    "_solar_radiation_forecast",
    "_weather_forecast",
)


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return 0.0


def _deep_size(obj: Any, seen: set[int] | None = None) -> int:
    if seen is None:
        seen = set()
    oid = id(obj)
    if oid in seen:
        return 0
    seen.add(oid)
    try:
        size = sys.getsizeof(obj)
    except TypeError:
        size = 0
    if isinstance(obj, (str, bytes, bytearray, memoryview, int, float, complex, bool, type(None))):
        return size
    if isinstance(obj, Mapping):
        for k, v in list(obj.items()):
            size += _deep_size(k, seen) + _deep_size(v, seen)
    elif isinstance(obj, (list, tuple, set, frozenset)):
        for item in list(obj):
            size += _deep_size(item, seen)
    elif type(obj).__name__ == "deque":
        for item in list(obj):
            size += _deep_size(item, seen)
    elif hasattr(obj, "nbytes") and type(obj).__module__ == "numpy":
        size += int(getattr(obj, "nbytes", 0))
    elif hasattr(obj, "__dict__"):
        size += _deep_size(vars(obj), seen)
    elif hasattr(obj, "__slots__"):
        for slot in obj.__slots__:
            if isinstance(slot, str) and hasattr(obj, slot):
                size += _deep_size(getattr(obj, slot), seen)
    return size


def _weak_tables() -> list[tuple[str, weakref.WeakKeyDictionary[Any, Any]]]:
    import heatpump_optimizer as pkg

    found: list[tuple[str, weakref.WeakKeyDictionary[Any, Any]]] = []
    pkg_dir = Path(pkg.__file__).resolve().parent
    for py in sorted(pkg_dir.glob("*.py")):
        mod_name = f"heatpump_optimizer.{py.stem}"
        mod = sys.modules.get(mod_name)
        if mod is None:
            continue
        for attr, val in list(vars(mod).items()):
            if isinstance(val, weakref.WeakKeyDictionary):
                found.append((f"{py.stem}:{attr}", val))
    return found


def _measure_weak_entries(owners: tuple[Any, ...]) -> dict[str, int]:
    out: dict[str, int] = {}
    owner_ids = {id(o) for o in owners}
    for label, table in _weak_tables():
        total = 0
        for owner in owners:
            try:
                val = table.get(owner)
            except TypeError:
                val = None
            if val is not None:
                total += _deep_size(val, set(owner_ids))
        if total:
            out[label] = total
    return out


def _slope(xs: list[int], ys: list[int]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mx = sum(xs) / n
    my = sum(ys) / n
    den = sum((x - mx) ** 2 for x in xs)
    if den == 0:
        return 0.0
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den


def _run_baseline_rss() -> None:
    import numpy as np  # noqa: F401
    import scipy.optimize  # noqa: F401
    from heatpump_optimizer import coordinator as cm  # noqa: F401

    ru = resource.getrusage(resource.RUSAGE_SELF)
    print(f"RESULT baseline_ru_maxrss_kb={ru.ru_maxrss} KiB")


def _run_worker(args: argparse.Namespace) -> None:
    import replay as rp
    from harness import EndedTask, FakeEntry, FakeHass, FakeState
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import const, coordinator as cm
    from heatpump_optimizer.price_model import entity_priced
    import heatpump_optimizer as integration

    fixture_map = {
        "synthetic": Path("tests/replay/synthetic-dhw-only.json"),
        "owner": Path("tests/replay/install-away.json"),
    }
    path = fixture_map[args.fixture]
    fixture = json.loads(path.read_text())
    rec = rp.Recording(fixture["states"])
    entry_data = dict(fixture["entry"]["data"])
    entry_options = dict(fixture["entry"]["options"])
    config = {**entry_data, **entry_options}
    start = dt_util.as_utc(rp._ts(fixture["window"]["start"]))
    end = dt_util.as_utc(rp._ts(fixture["window"]["end"]))
    span_s = max(1.0, (end - start).total_seconds())
    step = timedelta(
        minutes=int(
            config.get(const.CONF_OPTIMIZATION_INTERVAL, const.DEFAULT_OPTIMIZATION_INTERVAL)
        )
    )
    if args.perturb_cap is not None:
        from heatpump_optimizer import accuracy as acc_mod

        acc_mod.HISTORY_LENGTH = int(args.perturb_cap)

    _worker = rp.InProcessWorker()
    cm._ensure_worker = lambda: _worker

    class RestoringHass(FakeHass):
        restores: list[Any] = []

        def async_create_task(self, coro: Any, name: str | None = None, eager_start: Any = None) -> Any:
            if getattr(coro, "__name__", "") != "restore_session":
                return super().async_create_task(coro)
            self.restores.append(coro)
            return EndedTask()

    hass = RestoringHass()
    weather_id = config.get(const.CONF_WEATHER_ENTITY)

    async def forecasts(call: Any) -> dict[str, Any]:
        now = dt_util.now()
        rows = rec.after(weather_id, now)
        out = []
        for h in range(48):
            t = dt_util.as_utc(now) + timedelta(hours=h)
            row = next((r for r in reversed(rows) if r[0] <= t), rows[0] if rows else None)
            if row is None:
                break
            attrs = row[2]
            out.append(
                {
                    "datetime": t.isoformat(),
                    "temperature": attrs.get("temperature"),
                    "wind_speed": attrs.get("wind_speed", 0.0),
                    "precipitation": attrs.get("precipitation", 0.0),
                    "condition": row[1],
                }
            )
        return {weather_id: {"forecast": out}} if out else {}

    if weather_id:
        hass.services.async_register("weather", "get_forecasts", forecasts)

    entry = FakeEntry(data=entry_data, options=entry_options)
    coord = cm.HeatPumpOptimizerCoordinator(hass, entry)
    entry.runtime_data = coord
    while hass.restores:
        asyncio.run(hass.restores.pop(0))

    price_series = fixture.get("price_series_entity")

    async def no_solar() -> None:
        coord._open_meteo = None

    coord._fetch_solar_forecast = no_solar
    if not entity_priced(config):

        async def recorded_prices() -> None:
            now = dt_util.now()
            day0 = now.replace(hour=0, minute=0, second=0, microsecond=0)
            span = 2 if now.hour >= 13 else 1
            rows = []
            t = dt_util.as_utc(day0)
            while t < day0 + timedelta(days=span):
                ref_t = start + timedelta(seconds=(t - start).total_seconds() % span_s)
                row = rec.at(price_series, ref_t) if price_series else None
                value = rp._num(row[1]) if row else None
                if value is not None:
                    rows.append(
                        {
                            "total": value,
                            "starts_at": dt_util.as_local(t).isoformat(),
                            "level": "NORMAL",
                        }
                    )
                t += timedelta(minutes=15)
            if rows:
                coord._prices = rows

        coord._fetch_tibber_prices = recorded_prices

    entities: list[Any] = []
    for pl in integration.PLATFORM_LIST:
        mod = importlib.import_module(f"heatpump_optimizer.{str(pl)}")
        asyncio.run(mod.async_setup_entry(hass, entry, entities.extend))

    # Optionally track accuracy.record calls
    acc_records = [0]
    real_record = coord._accuracy.record

    def _hooked_record(sample: Any) -> Any:
        acc_records[0] += 1
        return real_record(sample)

    coord._accuracy.record = _hooked_record

    p_cpu0 = time.process_time()
    t_cpu0 = time.thread_time()
    swap0 = _swapins()
    wall0 = time.monotonic()

    if not args.no_tracemalloc and args.tm_from is None:
        tracemalloc.start()
    owners = (coord, entry, hass)
    owner_ids = {id(o) for o in owners}
    tm_snap_start: tracemalloc.Snapshot | None = None
    tm_snap_diff: list[str] = []
    sample_xs: list[int] = []
    tm_ys: list[int] = []
    d9_ys: dict[str, list[int]] = {k: [] for k in _D9_COLLECTIONS}
    acc_len_ys: list[int] = []
    weak_series: dict[str, list[tuple[int, int]]] = {}
    helper_names = (
        "_accuracy",
        "_dhw_accuracy",
        "_ledger",
        "_peak_tracker",
        "_peak_guard",
        "_defrost_window",
        "_sysid",
        "_comfort_learner",
        "_price_learner",
        "_learned",
        "_dhw_learner",
        "_legionella",
        "_snapshot_ring",
        "_start_counter",
        "_fuse",
        "_freq_watchdog",
        "_external_heat",
        "_valve_target",
        "_away_state",
        "_immersion_log",
    )
    helper_ys: dict[str, list[int]] = {k: [] for k in helper_names}

    sample_every = max(1, args.sample_every)
    if args.fixture == "owner":
        sample_every = 1

    for i in range(args.cycles):
        if args.tm_from is not None and i == args.tm_from:
            gc.collect()
            tracemalloc.start()
            tm_snap_start = tracemalloc.take_snapshot()
        now = start + step * i
        ref_now = start + timedelta(seconds=(now - start).total_seconds() % span_s)
        dt_util.freeze(now)
        for entity_id in fixture["inputs"]:
            row = rec.at(entity_id, ref_now)
            if row is None:
                continue
            updated, state, attrs, reported = row
            delta = now - ref_now
            if delta and isinstance(attrs, dict) and ("raw_today" in attrs or "raw_tomorrow" in attrs):
                shifted = dict(attrs)
                for rk in ("raw_today", "raw_tomorrow"):
                    rows_p = attrs.get(rk)
                    if isinstance(rows_p, list):
                        out_p = []
                        for item in rows_p:
                            if isinstance(item, dict):
                                ni = dict(item)
                                for tk in ("start", "end"):
                                    tv = ni.get(tk)
                                    if isinstance(tv, str):
                                        try:
                                            ni[tk] = (rp._ts(tv) + delta).isoformat()
                                        except Exception:  # noqa: BLE001
                                            pass
                                out_p.append(ni)
                            else:
                                out_p.append(item)
                        shifted[rk] = out_p
                attrs = shifted
            last_updated = updated + delta
            last_reported = min(now, (reported + delta) if reported else last_updated)
            hass.states.set(
                entity_id,
                FakeState(
                    state,
                    last_updated=last_updated,
                    last_reported=last_reported,
                    attributes=attrs,
                ),
            )
        data = asyncio.run(coord._async_update_data())
        coord.data = data
        if i % sample_every == 0 or i == args.cycles - 1 or i == args.warmup:
            gc.collect()
            cur_tm = tracemalloc.get_traced_memory()[0] if tracemalloc.is_tracing() else 0
            sample_xs.append(i)
            tm_ys.append(cur_tm)
            acc_len_ys.append(len(coord._accuracy.samples))
            for k in _D9_COLLECTIONS:
                d9_ys[k].append(_deep_size(getattr(coord, k, None), set(owner_ids)))
            for k in helper_names:
                helper_ys[k].append(_deep_size(getattr(coord, k, None), set(owner_ids)))
            wt = _measure_weak_entries(owners)
            for wk, wv in wt.items():
                weak_series.setdefault(wk, []).append((i, wv))
        if (i + 1) % 200 == 0:
            print(
                f"# progress cycle={i + 1}/{args.cycles} elapsed_s={time.monotonic() - wall0:.1f} "
                f"acc={len(coord._accuracy.samples)} rss_kb={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss}",
                file=sys.stderr,
                flush=True,
            )

    dt_util.freeze(None)
    gc.collect()
    if tracemalloc.is_tracing():
        cur_tm_end, peak_tm_end = tracemalloc.get_traced_memory()
        if tm_snap_start is not None:
            tm_snap_end = tracemalloc.take_snapshot()
            diffs = tm_snap_end.compare_to(tm_snap_start, "lineno")
            for st in diffs[:10]:
                frame = st.traceback[0]
                name = Path(frame.filename).name
                tm_snap_diff.append(f"{name}:{frame.lineno} delta={st.size_diff}B count_diff={st.count_diff}")
        tracemalloc.stop()
    else:
        cur_tm_end = peak_tm_end = 0

    p_cpu = time.process_time() - p_cpu0
    t_cpu = time.thread_time() - t_cpu0
    tf = p_cpu / t_cpu if t_cpu > 0 else 0.0
    ru_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    wall_s = time.monotonic() - wall0

    post_idx = [j for j, x in enumerate(sample_xs) if x >= args.warmup]
    px = [sample_xs[j] for j in post_idx]
    ptm = [tm_ys[j] for j in post_idx]
    tm_slope = _slope(px, ptm)

    print(f"RESULT fixture={args.fixture} name")
    print(f"RESULT cycles={args.cycles} cycles")
    print(f"RESULT warmup={args.warmup} cycles")
    print(f"RESULT tracemalloc_enabled={int(not args.no_tracemalloc or args.tm_from is not None)} flag")
    if args.tm_from is not None:
        print(f"RESULT tm_from={args.tm_from} cycle")
        for idx_d, line_d in enumerate(tm_snap_diff):
            print(f"# tm_diff_{idx_d}: {line_d}")
    print(f"RESULT wall_s={wall_s:.2f} s")
    print(f"RESULT accuracy_record_calls={acc_records[0]} count")
    print(f"RESULT accuracy_samples_final={len(coord._accuracy.samples)} count")
    print(f"RESULT accuracy_samples_max={max(acc_len_ys) if acc_len_ys else 0} count")
    print(f"RESULT accuracy_lead_pending_final={len(coord._accuracy.lead_pending)} count")
    print(f"RESULT accuracy_promises_final={len(coord._accuracy.promises)} count")
    print(f"RESULT dhw_accuracy_samples_final={len(coord._dhw_accuracy.samples)} count")
    print(f"RESULT tracemalloc_current_end={cur_tm_end} B")
    print(f"RESULT tracemalloc_peak={peak_tm_end} B")
    print(f"RESULT tracemalloc_post_warmup_slope={tm_slope:.2f} B/cycle")
    print(f"RESULT ru_maxrss_kb={ru_kb} KiB")
    print(f"RESULT ru_maxrss_mib={ru_kb / 1024.0:.2f} MiB")

    # Per d9-collection slope and final size
    d9_total_post = [sum(d9_ys[k][j] for k in _D9_COLLECTIONS) for j in post_idx]
    print(f"RESULT d9_collections_total_end={sum(d9_ys[k][-1] for k in _D9_COLLECTIONS)} B")
    print(f"RESULT d9_collections_post_warmup_slope={_slope(px, d9_total_post):.2f} B/cycle")
    for k in _D9_COLLECTIONS:
        ys_post = [d9_ys[k][j] for j in post_idx]
        sl = _slope(px, ys_post)
        print(f"RESULT col_{k}_end={d9_ys[k][-1]} B")
        print(f"RESULT col_{k}_slope={sl:.2f} B/cycle")

    # Top helper objects by post-warmup slope
    helper_slopes = []
    for k in helper_names:
        ys_post = [helper_ys[k][j] for j in post_idx]
        sl = _slope(px, ys_post)
        helper_slopes.append((sl, helper_ys[k][-1], k))
    helper_slopes.sort(reverse=True)
    for sl, end_b, k in helper_slopes[:10]:
        print(f"RESULT helper_{k}_end={end_b} B")
        print(f"RESULT helper_{k}_slope={sl:.2f} B/cycle")

    # Top WeakKeyDictionary side tables by post-warmup slope
    wt_slopes = []
    for wk, pts in weak_series.items():
        wpx = [x for x, _ in pts if x >= args.warmup]
        wpy = [y for x, y in pts if x >= args.warmup]
        wt_slopes.append((_slope(wpx, wpy), pts[-1][1], wk))
    wt_slopes.sort(reverse=True)
    for sl, end_b, wk in wt_slopes[:10]:
        safe = wk.replace(":", "__")
        print(f"RESULT weak_{safe}_end={end_b} B")
        print(f"RESULT weak_{safe}_slope={sl:.2f} B/cycle")

    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - swap0} count")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fixture", choices=("synthetic", "owner"), default="synthetic")
    ap.add_argument("--cycles", type=int, default=1100)
    ap.add_argument("--warmup", type=int, default=200)
    ap.add_argument("--sample-every", type=int, default=50)
    ap.add_argument("--perturb-cap", type=int, default=None)
    ap.add_argument("--no-tracemalloc", action="store_true")
    ap.add_argument("--tm-from", type=int, default=None)
    ap.add_argument("--_worker", action="store_true")
    ap.add_argument("--_baseline", action="store_true")
    args = ap.parse_args()

    if args._baseline:
        _run_baseline_rss()
        return 0
    if args._worker:
        _run_worker(args)
        return 0

    with tempfile.TemporaryDirectory(prefix="hpo-d9-ret-") as tmp:
        env = dict(os.environ)
        env["TMPDIR"] = tmp
        base_out = subprocess.check_output(
            [sys.executable, "-u", __file__, "--_baseline"],
            env=env,
            text=True,
        )
        base_kb = 0
        for line in base_out.splitlines():
            print(line)
            if line.startswith("RESULT baseline_ru_maxrss_kb="):
                base_kb = int(line.split("=")[1].split()[0])
        cmd = [
            sys.executable,
            "-u",
            __file__,
            "--_worker",
            "--fixture",
            args.fixture,
            "--cycles",
            str(args.cycles),
            "--warmup",
            str(args.warmup),
            "--sample-every",
            str(args.sample_every),
        ]
        if args.perturb_cap is not None:
            cmd += ["--perturb-cap", str(args.perturb_cap)]
        if args.no_tracemalloc:
            cmd.append("--no-tracemalloc")
        if args.tm_from is not None:
            cmd += ["--tm-from", str(args.tm_from)]
        work_out = subprocess.check_output(cmd, env=env, text=True)
        work_kb = 0
        for line in work_out.splitlines():
            print(line)
            if line.startswith("RESULT ru_maxrss_kb="):
                work_kb = int(line.split("=")[1].split()[0])
        attrib_kb = max(0, work_kb - base_kb)
        print(f"RESULT rss_attrib_kb={attrib_kb} KiB")
        print(f"RESULT rss_attrib_mib={attrib_kb / 1024.0:.2f} MiB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
