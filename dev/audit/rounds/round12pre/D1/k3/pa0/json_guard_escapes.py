#!/usr/bin/env python3
"""D1-k3-pa0: JSON-text parsers whose guard admits RecursionError / OverflowError.

Metric: escapes_<seam> = number of hostile payloads (of the seam's set) for which
  the real production parser raises instead of returning its refusal value
  (assistant: a _ParsedSuggestions with .error or a refused item; debugger:
  None / a load that completes). Key: the exception escaping the production
  call, nothing else.
Instrumented symbols:
  heatpump_optimizer.assistant.parse_setup_answer -> parse_tuning_answer ->
    _parse_json_envelope (json.loads guarded by (ValueError, TypeError) only) and
    _validate_parsed_entry -> _validate_number (float(val) on a JSON int)
  heatpump_optimizer.assistant.parse_tuning_answer (the options-flow/service seam)
  heatpump_optimizer.debugger._parsed via DebugCollector.async_load (setup path)
Command (from repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D1/k3/pa0/json_guard_escapes.py [--perturb]
Expected at baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 (linux sandbox, CPython 3.14):
  escapes_envelope_deep=2 (setup + tuning parsers, 200000-deep array),
  escapes_number_bigint=2 (setup + tuning parsers, a 400-digit JSON int value),
  escapes_debugger_load=1, null_escapes=0 (well-formed answer, 50-deep nesting,
  1e400 float -> refused cleanly). --perturb (the guard widened: json.loads in
  assistant and debugger also maps RecursionError to ValueError; _validate_number
  maps OverflowError to out-of-range): every escapes_* = 0. Exact counts.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import json
import sys
import tempfile
import time
import types
from unittest import mock

sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
sys.path.insert(0, os.path.join(os.getcwd(), "custom_components"))
_TMP = tempfile.mkdtemp(prefix="pa0_json_")
os.environ.setdefault("HPO_PLANDATA", _TMP)
_t0p, _t0t = time.process_time(), time.thread_time()

from harness import FakeHass  # noqa: E402
from heatpump_optimizer import assistant, debugger  # noqa: E402
from homeassistant.helpers import storage as _storage  # noqa: E402

PERTURB = "--perturb" in sys.argv
FMT = assistant.ANSWER_FORMAT_VERSION
NUM_KEY = assistant.CONF_HEATED_AREA if hasattr(assistant, "CONF_HEATED_AREA") else "heated_area_m2"


def _answer(value):
    return json.dumps({"format": FMT, "items": [{"key": NUM_KEY, "value": value, "reason": "r"}]})


DEEP = "[" * 200000
BIGINT = '{"format": "%s", "items": [{"key": "%s", "value": 1%s, "reason": "r"}]}' % (FMT, NUM_KEY, "0" * 400)
NULLS = [_answer(120), "[" * 50 + "]" * 50,
         '{"format": "%s", "items": [{"key": "%s", "value": 1e400, "reason": "r"}]}' % (FMT, NUM_KEY)]

# A setup-shaped catalog for the tuning parser: the same items the setup flow uses.
_CAT = assistant.CatalogSnapshot(items=assistant._SETUP_CATALOG,
                                 marked_keys=frozenset(assistant._SETUP_CATALOG),
                                 all_option_keys=assistant._SETUP_ALL_KEYS,
                                 owning_pages={k: "quick_setup" for k in assistant._SETUP_CATALOG})


def _tuning(raw):
    return assistant.parse_tuning_answer(raw, _CAT, {}, lambda _c: (False,) * 5)


def _escapes(fn, payloads):
    n = 0
    for raw in payloads:
        try:
            fn(raw)
        except Exception as err:  # noqa: BLE001 - counted
            n += 1
            print(f"# escape {fn.__name__}: {type(err).__name__}")
    return n


async def _debugger_load(text):
    _storage._reset_store_disk()
    hass = FakeHass()
    store = debugger._store(hass, "pa0")
    await store.async_save({"started_at": "2026-12-01T00:00:00+00:00", "final": False,
                            "rows": [], "snapshots": [], "lifecycle": [], "self_tests": text})
    collector = debugger.DebugCollector(hass, "pa0", lambda coro: coro.close())
    await collector.async_load()


def _perturb_patches():
    real_loads = json.loads

    def loads(*a, **k):
        try:
            return real_loads(*a, **k)
        except RecursionError as err:
            raise ValueError("too deep") from err

    shim = types.SimpleNamespace(**{n: getattr(json, n) for n in dir(json) if not n.startswith("__")})
    shim.loads = loads
    real_num = assistant._validate_number

    def number(item, val):
        try:
            return real_num(item, val)
        except OverflowError:
            return False, "out-of-range", "overflow"

    validators = dict(assistant._KIND_VALIDATORS, number=number)
    return [mock.patch.object(assistant, "json", shim), mock.patch.object(debugger, "json", shim),
            mock.patch.object(assistant, "_KIND_VALIDATORS", validators)]


def main():
    patches = _perturb_patches() if PERTURB else []
    for p in patches:
        p.start()
    try:
        deep = _escapes(assistant.parse_setup_answer, [DEEP]) + _escapes(_tuning, [DEEP])
        big = _escapes(assistant.parse_setup_answer, [BIGINT]) + _escapes(_tuning, [BIGINT])

        def debugger_load(text):
            asyncio.run(_debugger_load(text))
        dbg = _escapes(debugger_load, [DEEP])
        null = (_escapes(assistant.parse_setup_answer, NULLS) + _escapes(_tuning, NULLS)
                + _escapes(debugger_load, ['{"ok": true}']))
        print(f"# null parses: {[assistant.parse_setup_answer(n).error for n in NULLS]}")
    finally:
        for p in patches:
            p.stop()
    print(f"RESULT escapes_envelope_deep={deep} of 2")
    print(f"RESULT escapes_number_bigint={big} of 2")
    print(f"RESULT escapes_debugger_load={dbg} of 1")
    print(f"RESULT null_escapes={null} of 7")
    print(f"RESULT perturb={int(PERTURB)}")
    proc, thr = time.process_time() - _t0p, time.thread_time() - _t0t
    print(f"RESULT thread_factor={proc / thr if thr else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        with open("/proc/vmstat") as fh:
            swp = next((ln.split()[1] for ln in fh if ln.startswith("pswpin")), "0")
    except OSError:
        swp = "0"
    print(f"RESULT swapins={swp}")


if __name__ == "__main__":
    main()
