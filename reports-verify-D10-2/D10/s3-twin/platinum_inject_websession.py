#!/usr/bin/env python3
# Metric: count of Platinum inject-websession violations across package AST and runtime HTTP hooks (0 = pass)
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s3-twin/platinum_inject_websession.py
# Expected: inject_ws_violations=0 count (exact); with --perturb: inject_ws_violations=1 count
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: linux x86_64 (provisional for any timing fields)
"""Check Platinum rule `inject-websession` over custom_components/heatpump_optimizer."""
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
import ast
import asyncio
import pathlib
import resource
import sys
import time
from datetime import datetime, timezone
from typing import Any
from unittest import mock

PKG = pathlib.Path("custom_components/heatpump_optimizer")


class _FakeResponse:
    def __init__(self, status: int, body: dict[str, Any]) -> None:
        self.status = status
        self._body = body

    async def json(self, content_type: str | None = None) -> dict[str, Any]:
        return self._body

    async def __aenter__(self) -> "_FakeResponse":
        return self

    async def __aexit__(self, *args: object) -> None:
        return None


class _FakeSession:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []
        self.closed = False

    def post(self, url: str, **kwargs: Any) -> _FakeResponse:
        self.calls.append(("POST", url))
        return _FakeResponse(200, {"data": {"viewer": {"name": "ok"}}})

    def get(self, url: str, **kwargs: Any) -> _FakeResponse:
        self.calls.append(("GET", url))
        return _FakeResponse(200, {"hourly": {"time": [], "shortwave_radiation": []}})

    async def close(self) -> None:
        self.closed = True


def _scan_trees(trees: dict[str, ast.Module]) -> dict[str, Any]:
    private_sessions: list[str] = []
    session_closes: list[str] = []
    verify_ssl_false: list[str] = []
    shared_session_calls: list[str] = []
    session_http_calls: list[str] = []

    for name, tree in sorted(trees.items()):
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                func = node.func
                attr = func.attr if isinstance(func, ast.Attribute) else ""
                fid = func.id if isinstance(func, ast.Name) else ""
                if attr == "ClientSession" or fid == "ClientSession":
                    private_sessions.append(f"{name}:{node.lineno}")
                if fid == "async_get_clientsession" or attr == "async_get_clientsession":
                    shared_session_calls.append(f"{name}:{node.lineno}")
                if isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name) and func.value.id == "session":
                    if func.attr == "close":
                        session_closes.append(f"{name}:{node.lineno}")
                    elif func.attr in ("get", "post", "put", "patch", "delete", "request"):
                        session_http_calls.append(f"{name}:{node.lineno}:session.{func.attr}")
                for kw in node.keywords:
                    if kw.arg == "verify_ssl" and isinstance(kw.value, ast.Constant) and kw.value.value is False:
                        verify_ssl_false.append(f"{name}:{node.lineno}")
            elif isinstance(node, ast.AsyncWith):
                for item in node.items:
                    if isinstance(item.context_expr, ast.Name) and item.context_expr.id == "session":
                        session_closes.append(f"{name}:{node.lineno}:async with session")

    violations = len(private_sessions) + len(session_closes) + len(verify_ssl_false)
    return {
        "private_sessions": private_sessions,
        "session_closes": session_closes,
        "verify_ssl_false": verify_ssl_false,
        "shared_session_calls": shared_session_calls,
        "session_http_calls": session_http_calls,
        "violations": violations,
    }


async def _drive_runtime_hooks() -> tuple[int, int]:
    root = str(pathlib.Path.cwd())
    if root not in sys.path:
        sys.path.insert(0, root)
    from custom_components.heatpump_optimizer import config_flow, open_meteo, price_model

    verified = 0
    closed_count = 0

    s_cf = _FakeSession()
    with mock.patch.object(config_flow, "async_get_clientsession", return_value=s_cf):
        verdict = await config_flow.validate_tibber_token(object(), "dummy")  # type: ignore[arg-type]
    if verdict == "ok" and len(s_cf.calls) == 1 and not s_cf.closed:
        verified += 1
    closed_count += int(s_cf.closed)

    s_om = _FakeSession()
    with mock.patch.object(open_meteo, "async_get_clientsession", return_value=s_om):
        client = open_meteo.OpenMeteoSolar(object(), 59.3, 18.0)  # type: ignore[arg-type]
        await client.async_refresh(datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc), force=True)
    if len(s_om.calls) == 2 and not s_om.closed:
        verified += 1
    closed_count += int(s_om.closed)

    s_pm = _FakeSession()
    await price_model.pull_prices(
        s_pm,
        {"price_source": "tibber", "tibber_token": "dummy"},
    )
    if len(s_pm.calls) >= 1 and not s_pm.closed:
        verified += 1
    closed_count += int(s_pm.closed)

    return verified, closed_count


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true", help="Inject in-memory aiohttp.ClientSession()")
    args = parser.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    trees = {p.name: ast.parse(p.read_text(encoding="utf-8"), str(p)) for p in sorted(PKG.glob("*.py"))}
    if args.perturb:
        trees["__perturbed_probe__.py"] = ast.parse(
            "import aiohttp\ns = aiohttp.ClientSession()\n", "__perturbed_probe__.py"
        )

    res = _scan_trees(trees)
    verified, closed_rt = asyncio.run(_drive_runtime_hooks())

    d_proc = time.process_time() - t_proc0
    d_thr = time.thread_time() - t_thr0
    tf = (d_proc / d_thr) if d_thr > 0 else 1.0
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = 0.0
    swapins = int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)

    print(f"shared_session_calls={res['shared_session_calls']}")
    print(f"session_http_calls={res['session_http_calls']}")
    print(f"RESULT private_client_sessions={len(res['private_sessions'])} count")
    print(f"RESULT session_closed_sites={len(res['session_closes']) + closed_rt} count")
    print(f"RESULT verify_ssl_false_sites={len(res['verify_ssl_false'])} count")
    print(f"RESULT shared_session_sites={len(res['shared_session_calls'])} count")
    print(f"RESULT session_http_call_sites={len(res['session_http_calls'])} count")
    print(f"RESULT injected_calls_verified={verified} count")
    print(f"RESULT inject_ws_violations={res['violations'] + closed_rt} count")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
