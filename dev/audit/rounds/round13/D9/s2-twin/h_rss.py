#!/usr/bin/env python3
"""Measure clean subprocess ru_maxrss and rss_attrib_mb without tracemalloc overhead.

Metric: subprocess ru_maxrss (MiB) and attributable RSS above import baseline
(rss_attrib_mb = max(0, rss_peak - baseline)) for (a) the actual solving child
process (process_worker.py running optimize_in_process) and (b) the coordinator
process over N cycles without tracemalloc, plus tests/stress.py:reference_solve
timing on this host as the D9 ruler.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2-twin/h_rss.py --mode worker --fixture owner
Expected: rss_attrib_mb <= 32 MiB and solving process rss_peak_mb <= 128 MiB (B5); provisional on shared host.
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
import json
import pickle
import resource
import subprocess
import sys
import tempfile
import time
from datetime import timedelta
from pathlib import Path
from typing import Any

for _p in ("tests/hastub", "tests", "custom_components"):
    if _p not in sys.path:
        sys.path.insert(0, _p)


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


def _run_ruler() -> None:
    import stress

    p0, t0, sw0 = time.process_time(), time.thread_time(), _swapins()
    wall_ms, cpu_ms, thread_ms = stress.reference_solve()
    p_cpu, t_cpu = time.process_time() - p0, time.thread_time() - t0
    tf = p_cpu / t_cpu if t_cpu > 0 else 0.0
    print(f"RESULT ruler_wall_ms={wall_ms:.2f} ms")
    print(f"RESULT ruler_cpu_ms={cpu_ms:.2f} ms")
    print(f"RESULT ruler_thread_ms={thread_ms:.2f} ms")
    print(f"RESULT ruler_ru_maxrss_kb={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} KiB")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")


def _run_baseline(kind: str) -> None:
    if kind == "optimizer":
        import numpy  # noqa: F401
        import scipy.optimize  # noqa: F401
        from heatpump_optimizer.optimizer import optimize_in_process  # noqa: F401
    else:
        import numpy  # noqa: F401
        import scipy.optimize  # noqa: F401
        from heatpump_optimizer import coordinator  # noqa: F401
    kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(f"RESULT baseline_{kind}_ru_maxrss_kb={kb} KiB")
    print(f"RESULT baseline_{kind}_ru_maxrss_mib={kb / 1024.0:.2f} MiB")


def _run_worker_child(args: argparse.Namespace) -> None:
    """Measure process_worker.py child ru_maxrss on a captured optimize_in_process job."""
    import replay as rp
    from harness import EndedTask, FakeEntry, FakeHass, FakeState
    from homeassistant.util import dt as dt_util
    from heatpump_optimizer import const, coordinator as cm, worker_pipe
    from heatpump_optimizer.optimizer import optimize_in_process
    from heatpump_optimizer.price_model import entity_priced

    fixture_map = {
        "synthetic": Path("tests/replay/synthetic-dhw-only.json"),
        "owner": Path("tests/replay/install-away.json"),
    }
    fixture = json.loads(fixture_map[args.fixture].read_text())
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

    captured: list[tuple[Any, Any]] = []
    _inproc = rp.InProcessWorker()

    class CapturingWorker:
        def poll(self) -> None:
            return None

        def submit(self, fn: Any, a: Any) -> Any:
            return fn(*a)

    # Intercept coordinator._run_in_process directly so we can replay the exact pickled job
    # inside a fresh process_worker.py child and read its exact ru_maxrss via wait4.
    real_run = cm._run_in_process

    def _cap_run(fn: Any, a: tuple[Any, ...], cancelled: Any = None) -> Any:
        if fn is optimize_in_process:
            captured.append((fn, a))
        return real_run(fn, a, cancelled)

    cm._ensure_worker = lambda: _inproc
    cm._run_in_process = _cap_run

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
                        {"total": value, "starts_at": dt_util.as_local(t).isoformat(), "level": "NORMAL"}
                    )
                t += timedelta(minutes=15)
            if rows:
                coord._prices = rows

        coord._fetch_tibber_prices = recorded_prices

    for i in range(max(1, args.cycles)):
        now = start + step * i
        ref_now = start + timedelta(seconds=(now - start).total_seconds() % span_s)
        dt_util.freeze(now)
        for entity_id in fixture["inputs"]:
            row = rec.at(entity_id, ref_now)
            if row is None:
                continue
            updated, state, attrs, reported = row
            hass.states.set(
                entity_id,
                FakeState(
                    state,
                    last_updated=updated,
                    last_reported=min(now, reported if reported else updated),
                    attributes=attrs,
                ),
            )
        coord.data = asyncio.run(coord._async_update_data())
        if captured:
            break
    dt_util.freeze(None)

    if not captured:
        print("RESULT error=no_optimize_in_process_captured flag")
        return

    # Serialize the captured optimize_in_process job and run process_worker.py from a fresh
    # stdlib-only parent (~12 MiB) so Linux fork() ru_maxrss inheritance does not contaminate it.
    fn, job_args = captured[0]
    blob = pickle.dumps((fn, job_args), protocol=pickle.HIGHEST_PROTOCOL)
    script = str(Path(cm.__file__).resolve().with_name("process_worker.py"))
    env = cm._worker_env()
    for k in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
    ):
        env.setdefault(k, "1")
    with tempfile.TemporaryDirectory(prefix="hpo-d9-job-") as tmp:
        job_path = Path(tmp) / "job.pkl"
        job_path.write_bytes(blob)
        runner_code = (
            "import os, pickle, subprocess, sys, time\n"
            "from pathlib import Path\n"
            "script, job_path, no_solve = sys.argv[1], sys.argv[2], int(sys.argv[3])\n"
            "blob = Path(job_path).read_bytes()\n"
            "def sw():\n"
            "    for line in Path('/proc/vmstat').read_text().splitlines():\n"
            "        if line.startswith('pswpin '): return int(line.split()[1])\n"
            "    return 0\n"
            "def vmhwm(pid):\n"
            "    try:\n"
            "        for line in Path(f'/proc/{pid}/status').read_text().splitlines():\n"
            "            if line.startswith('VmHWM:'): return int(line.split()[1])\n"
            "    except OSError: pass\n"
            "    return 0\n"
            "sw0 = sw(); t0 = time.monotonic()\n"
            "p = subprocess.Popen([sys.executable, '-u', script], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=None)\n"
            "if no_solve:\n"
            "    status, rlen = 'noop', 0\n"
            "else:\n"
            "    p.stdin.write(blob); p.stdin.flush()\n"
            "    status, payload = pickle.load(p.stdout)\n"
            "    rlen = len(pickle.dumps(payload, protocol=pickle.HIGHEST_PROTOCOL))\n"
            "hwm = vmhwm(p.pid)\n"
            "p.stdin.close()\n"
            "_, _, ru = os.wait4(p.pid, 0)\n"
            "wall = time.monotonic() - t0\n"
            "cpu = ru.ru_utime + ru.ru_stime\n"
            "print(f'status={status}')\n"
            "print(f'reply_len={rlen}')\n"
            "print(f'wall_s={wall:.2f}')\n"
            "print(f'cpu_s={cpu:.2f}')\n"
            "print(f'vmhwm_kb={hwm}')\n"
            "print(f'ru_kb={ru.ru_maxrss}')\n"
            "print(f'swapins={sw() - sw0}')\n"
        )
        out = subprocess.check_output(
            [sys.executable, "-u", "-c", runner_code, script, str(job_path), str(int(bool(args.no_solve)))],
            env=env,
            text=True,
        )
    kv = dict(line.split("=", 1) for line in out.strip().splitlines() if "=" in line)
    child_kb = int(kv.get("ru_kb", "0"))
    hwm_kb = int(kv.get("vmhwm_kb", "0"))
    wall_s = float(kv.get("wall_s", "0"))
    child_cpu = float(kv.get("cpu_s", "0"))
    tf = (child_cpu / wall_s) if wall_s > 0 else 0.0
    print(f"RESULT mode=worker name")
    print(f"RESULT fixture={args.fixture} name")
    print(f"RESULT no_solve={int(bool(args.no_solve))} flag")
    print(f"RESULT status={kv.get('status', 'err')} name")
    print(f"RESULT job_pickle_bytes={len(blob)} B")
    print(f"RESULT reply_pickle_bytes={int(kv.get('reply_len', '0'))} B")
    print(f"RESULT child_wall_s={wall_s:.2f} s")
    print(f"RESULT child_cpu_s={child_cpu:.2f} s")
    print(f"RESULT vmhwm_kb={hwm_kb} KiB")
    print(f"RESULT vmhwm_mib={hwm_kb / 1024.0:.2f} MiB")
    print(f"RESULT ru_maxrss_kb={child_kb} KiB")
    print(f"RESULT ru_maxrss_mib={child_kb / 1024.0:.2f} MiB")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={int(kv.get('swapins', '0'))} count")


def _run_coord_clean(args: argparse.Namespace) -> None:
    """Measure coordinator process ru_maxrss over N cycles WITHOUT tracemalloc."""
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
    fixture = json.loads(fixture_map[args.fixture].read_text())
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

    _inproc = rp.InProcessWorker()
    cm._ensure_worker = lambda: _inproc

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
                        {"total": value, "starts_at": dt_util.as_local(t).isoformat(), "level": "NORMAL"}
                    )
                t += timedelta(minutes=15)
            if rows:
                coord._prices = rows

        coord._fetch_tibber_prices = recorded_prices

    import importlib

    ents: list[Any] = []
    for pl in integration.PLATFORM_LIST:
        mod = importlib.import_module(f"heatpump_optimizer.{str(pl)}")
        asyncio.run(mod.async_setup_entry(hass, entry, ents.extend))

    p0, t0, sw0 = time.process_time(), time.thread_time(), _swapins()
    wall0 = time.monotonic()
    for i in range(args.cycles):
        now = start + step * i
        ref_now = start + timedelta(seconds=(now - start).total_seconds() % span_s)
        dt_util.freeze(now)
        for entity_id in fixture["inputs"]:
            row = rec.at(entity_id, ref_now)
            if row is None:
                continue
            updated, state, attrs, reported = row
            hass.states.set(
                entity_id,
                FakeState(
                    state,
                    last_updated=updated,
                    last_reported=min(now, reported if reported else updated),
                    attributes=attrs,
                ),
            )
        if not args.no_solve:
            coord.data = asyncio.run(coord._async_update_data())
    dt_util.freeze(None)
    wall_s = time.monotonic() - wall0
    p_cpu, t_cpu = time.process_time() - p0, time.thread_time() - t0
    tf = p_cpu / t_cpu if t_cpu > 0 else 0.0
    kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(f"RESULT mode=coord name")
    print(f"RESULT fixture={args.fixture} name")
    print(f"RESULT cycles={args.cycles} cycles")
    print(f"RESULT no_solve={int(bool(args.no_solve))} flag")
    print(f"RESULT wall_s={wall_s:.2f} s")
    print(f"RESULT ru_maxrss_kb={kb} KiB")
    print(f"RESULT ru_maxrss_mib={kb / 1024.0:.2f} MiB")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=("worker", "coord", "ruler"), default="worker")
    ap.add_argument("--fixture", choices=("synthetic", "owner"), default="owner")
    ap.add_argument("--cycles", type=int, default=5)
    ap.add_argument("--no-solve", action="store_true")
    ap.add_argument("--_child", action="store_true")
    ap.add_argument("--_baseline", choices=("optimizer", "coordinator"))
    args = ap.parse_args()

    if args._baseline:
        _run_baseline(args._baseline)
        return 0
    if args.mode == "ruler":
        _run_ruler()
        return 0
    if args._child:
        if args.mode == "worker":
            _run_worker_child(args)
        else:
            _run_coord_clean(args)
        return 0

    base_kind = "optimizer" if args.mode == "worker" else "coordinator"
    with tempfile.TemporaryDirectory(prefix="hpo-d9-rss-") as tmp:
        env = dict(os.environ)
        env["TMPDIR"] = tmp
        base_out = subprocess.check_output(
            [sys.executable, "-u", __file__, "--_baseline", base_kind],
            env=env,
            text=True,
        )
        base_kb = 0
        for line in base_out.splitlines():
            print(line)
            if line.startswith(f"RESULT baseline_{base_kind}_ru_maxrss_kb="):
                base_kb = int(line.split("=")[1].split()[0])
        cmd = [
            sys.executable,
            "-u",
            __file__,
            "--_child",
            "--mode",
            args.mode,
            "--fixture",
            args.fixture,
            "--cycles",
            str(args.cycles),
        ]
        if args.no_solve:
            cmd.append("--no-solve")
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
