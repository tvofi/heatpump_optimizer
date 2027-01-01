#!/usr/bin/env python3
"""D10-s3 (round 13): inject-websession and async-dependency, executed.

METRIC (websession): requests the integration sends through the session async_get_clientsession hands it, against
    aiohttp.ClientSession objects it builds itself, over its three HTTP callers driven once each.
METRIC (dependency): socket, subprocess, and file-open audit events raised by numpy/scipy while one real
    optimizer:_scoped_minimize solve and one linprog solve run.
RUN (export root): PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D10/s3/io_paths.py
EXPECTED (exact): callers_injected=3, own_sessions=0, session_sites_ast=3, own_sessions_ast=0, dep_io_events=0,
    blocking_calls_in_async_def=0, foreign_http_imports=0.
PERTURBATION: the harness swaps config_flow.async_get_clientsession for one that builds a ClientSession
    (own_sessions_perturbed 0 -> 1), and gives the solver an objective that opens a file (dep_io_events_perturbed up).
BASELINE: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. MACHINE: 4-vCPU Linux x86_64 cloud box.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast
import asyncio
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
import aiohttp
import numpy as np
from harness import FakeEntry, FakeHass
from heatpump_optimizer import config_flow, coordinator, open_meteo, optimizer
from scipy.optimize import linprog

PKG = Path("custom_components/heatpump_optimizer")


class Resp:
    status = 500

    async def __aenter__(self):
        return self

    async def __aexit__(self, *a):
        return False


class Session:
    def __init__(self):
        self.calls = []

    def post(self, url, **k):
        self.calls.append(url)
        return Resp()

    get = post


async def drive(name):
    """One caller driven once: (requests through the injected session, sessions built by the package)."""
    s, own = Session(), []
    real = aiohttp.ClientSession.__init__

    def built(self, *a, **k):
        own.append(name)
        return real(self, *a, **k)

    mod = {"config_flow": config_flow, "coordinator": coordinator, "open_meteo": open_meteo}[name.split("!")[0]]
    made = []

    def private(hass):
        made.append(aiohttp.ClientSession())
        return s

    give = private if name.endswith("!private") else lambda hass: s
    with mock.patch.object(aiohttp.ClientSession, "__init__", built), mock.patch.object(mod, "async_get_clientsession", give):
        if mod is config_flow:
            await config_flow.validate_tibber_token(FakeHass({}), "x")
        elif mod is open_meteo:
            await open_meteo.OpenMeteoSolar(FakeHass({}), 59.0, 18.0).async_refresh(datetime.now(timezone.utc), force=True)
        else:
            c = coordinator.HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data={
                "tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
                "outdoor_temp_entity": "sensor.outdoor"}))
            try:
                await c._fetch_tibber_prices()
            except Exception as err:  # the 500 answer is the point: the request went out
                print("  coordinator raised", type(err).__name__)
    for m in made:
        await m.close()
    return len(s.calls), len(own)


events, armed = [], [False]


def hook(ev, args):
    if armed[0] and (ev == "open" or ev.startswith(("socket.", "subprocess.", "os.exec", "os.posix_spawn"))):
        events.append((ev, str(args[:1])))


def solve(touch):
    def f(x):
        if touch:
            open("/dev/null").close()
        return float(np.sum((x - 0.3) ** 2) + np.sum(np.diff(x) ** 2))
    events.clear()
    armed[0] = True
    try:
        r = optimizer._scoped_minimize(f, np.zeros(96), method="L-BFGS-B", bounds=[(0, 1)] * 96)
        q = linprog(np.linspace(1, 2, 96), A_ub=-np.ones((1, 96)), b_ub=[-10], bounds=[(0, 1)] * 96)
    finally:
        armed[0] = False
    print(f"  solve nfev={r.nfev} linprog status={q.status}")
    return len(events)


def source():
    sites = own = foreign = blocking = 0
    for p in sorted(PKG.glob("*.py")):
        if p.name.startswith("._"):
            continue
        t = ast.parse(p.read_text(encoding="utf-8"))
        for n in ast.walk(t):
            if isinstance(n, ast.Call):
                fn = ast.unparse(n.func).split(".")[-1]
                sites += fn == "async_get_clientsession"
                own += fn in ("ClientSession", "async_create_clientsession")
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                mods = [a.name for a in n.names] if isinstance(n, ast.Import) else [n.module or ""] if not n.level else []
                foreign += sum(m.split(".")[0] in ("requests", "httpx", "socket", "http") or m == "urllib.request" for m in mods)

        def walk(node, on_loop):
            nonlocal blocking
            for c in ast.iter_child_nodes(node):
                if isinstance(c, ast.AsyncFunctionDef):
                    walk(c, True)
                elif isinstance(c, (ast.FunctionDef, ast.Lambda)):
                    walk(c, False)
                else:
                    if on_loop and isinstance(c, ast.Call):
                        fn = ast.unparse(c.func)
                        if fn in ("open", "time.sleep", "subprocess.run", "subprocess.Popen") or fn.split(".")[-1] in (
                                "read_text", "write_text", "read_bytes", "write_bytes"):
                            blocking += 1
                            print("  BLOCKING", p.name, c.lineno, fn)
                    walk(c, on_loop)
        walk(t, False)
    return sites, own, foreign, blocking


sys.addaudithook(hook)
injected = built_total = 0
for name in ("config_flow", "coordinator", "open_meteo"):
    calls, own = asyncio.run(drive(name))
    print(f"CALLER {name}: requests via injected session {calls}, own sessions {own}")
    injected += calls > 0
    built_total += own
print(f"RESULT callers_injected={injected} count")
print(f"RESULT own_sessions={built_total} count")
print(f"RESULT own_sessions_perturbed={asyncio.run(drive('config_flow!private'))[1]} count")
solve(False)  # warm: lazy imports inside scipy are file opens of the interpreter, not of the solve
print(f"RESULT dep_io_events={solve(False)} count", events[:3])
print(f"RESULT dep_io_events_perturbed={solve(True)} count")
for k, v in zip(("session_sites_ast", "own_sessions_ast", "foreign_http_imports", "blocking_calls_in_async_def"), source()):
    print(f"RESULT {k}={v} count")
print("manifest requirements:", json.loads((PKG / "manifest.json").read_text())["requirements"])
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=" + next(x.split()[1] for x in open("/proc/vmstat") if x.startswith("pswpin ")) + " count")
