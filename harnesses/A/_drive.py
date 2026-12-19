"""Shared driver for the D4-k2 seat A harnesses (config flow, M2). Not a harness.

Renders every config-flow and options-flow page through the stub the way
tests/entities.py's options loops and tests/golden.py:capture_config_flow do,
flattens sectioned schemas, builds the untouched answers a browser posts, and
submits a page through its own data_schema first (as Home Assistant's flow
manager does) and then through the step method.

Run from the repository root with PYTHONPATH=tests/hastub. Baseline
20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import json
import logging
import sys
import time

logging.disable(logging.CRITICAL)
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from harness import FakeEntry, FakeHass  # noqa: E402
from heatpump_optimizer import config_flow as cf  # noqa: E402

STRINGS = json.load(open("custom_components/heatpump_optimizer/strings.json"))
ENTRY_DATA = {"tibber_token": "x", "weather_entity": "weather.home"}
CONFIG_FLOW = cf.HeatPumpOptimizerConfigFlow
OPTIONS_FLOW = cf.HeatPumpOptimizerOptionsFlow


def universe():
    """Every step method of both flows: (flow, step) pairs, sorted."""
    out = []
    for tag, cls in (("config", CONFIG_FLOW), ("options", OPTIONS_FLOW)):
        out += [(tag, n[len("async_step_"):]) for n in sorted(dir(cls)) if n.startswith("async_step_")]
    return out


def run(coro):
    return asyncio.run(coro)


def new_config():
    f = CONFIG_FLOW()
    f.hass = FakeHass()
    return f


def new_options(options=None):
    f = OPTIONS_FLOW(FakeEntry(data=dict(ENTRY_DATA), options=dict(options or {})))
    f.hass = FakeHass()
    return f


def _inner(value):
    sch = getattr(value, "schema", None)
    return sch if sch is not None and hasattr(sch, "schema") else None


def fields(schema):
    """Ordered (section, key, marker, validator) over a schema, sections flattened."""
    out = []
    if schema is None:
        return out
    for key, value in schema.schema.items():
        inner = _inner(value)
        if inner is not None:
            out += [(str(key), k, m, v) for _s, k, m, v in fields(inner)]
        else:
            out.append((None, str(key), key, value))
    return out


def default_of(marker):
    try:
        d = marker.default()
    except Exception:
        d = None
    if type(d).__name__ == "Undefined":
        d = None
    if d is None:
        desc = getattr(marker, "description", None)
        if isinstance(desc, dict):
            d = desc.get("suggested_value")
    return d


def is_required(marker):
    return type(marker).__name__ == "Required"


def kind(validator):
    return validator.__name__ if isinstance(validator, type) else type(validator).__name__


def untouched(schema, overrides=None):
    """The nested answers an untouched browser posts, with ``overrides`` (flat keys)."""
    overrides = overrides or {}
    answers = {}
    for key, value in (schema.schema.items() if schema else ()):
        inner = _inner(value)
        if inner is not None:
            answers[str(key)] = untouched(inner, overrides)
            continue
        name = str(key)
        if name in overrides:
            answers[name] = overrides[name]
            continue
        d = default_of(key)
        if d is not None:
            answers[name] = d
    return answers


def submit(flow, step, overrides=None, schema=None):
    """Render ``step``, then post the untouched answers plus ``overrides``.

    Returns ("schema", message) when the page's own schema refuses the post
    (Home Assistant shows the selector's generic message, no error key),
    ("error", {field: key}) when the step re-renders with errors, or
    ("accepted", result_type) otherwise.
    """
    if schema is None:
        first = run(getattr(flow, f"async_step_{step}")(None))
        schema = first.get("data_schema")
    answers = untouched(schema, overrides)
    try:
        validated = schema(answers)
    except Exception as exc:  # voluptuous Invalid or the selector's ValueError
        return ("schema", str(exc)[:120])
    result = run(getattr(flow, f"async_step_{step}")(validated))
    if result.get("type") == "form" and result.get("step_id") == step and result.get("errors"):
        return ("error", dict(result["errors"]))
    return ("accepted", result.get("type"))


def footer(t0, c0):
    """The harness contract's closing RESULT lines (no timing RESULT is quoted)."""
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = float("nan")
    tt = time.thread_time()
    pt = time.process_time()
    print(f"RESULT thread_factor={pt / tt if tt else 1.0:.3f}")
    print(f"RESULT load1={load1:.2f}")
    swap = 0
    try:
        for line in open("/proc/vmstat"):
            if line.startswith("pswpin "):
                swap = int(line.split()[1])
    except OSError:
        pass
    print(f"RESULT swapins={swap}")
