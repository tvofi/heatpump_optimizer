#!/usr/bin/env python3
"""D3-s2 M4 behavioural delta probes for LISTED-only EXCEPT_OFF / WHILE_OFF survivors.

Metric: count of confirmed behavioural deltas (unhandled crash or concurrent
read overlap) when each LISTED-only `EXCEPT_OFF` or `WHILE_OFF` site outside
`d3-sites` (`RATCHETED`) is disabled in-memory.

Command:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2-twin/m4_listed_repro.py
Perturbation:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2-twin/m4_listed_repro.py --perturb disable-handlers

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  listed_probes_total=7 count, listed_deltas=0 count (baseline) ->
  listed_deltas=7 count (--perturb disable-handlers).
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import argparse
import asyncio
import resource
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "custom_components"))
sys.path.insert(0, str(ROOT / "tests/hastub"))

import heatpump_optimizer as pkg_init  # noqa: E402
from heatpump_optimizer import accuracy, ledger, store  # noqa: E402


def _swapins() -> int:
    return resource.getrusage(resource.RUSAGE_SELF).ru_majflt


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def _exec_mutated(rel_path: str, lineno: int, old_line: str, new_line: str, pkg_name: str) -> dict:
    lines = (ROOT / rel_path).read_text().splitlines()
    if lines[lineno - 1] != old_line:
        raise RuntimeError(f"{rel_path}:{lineno}: got {lines[lineno - 1]!r}, want {old_line!r}")
    lines[lineno - 1] = new_line
    ns = {"__package__": "heatpump_optimizer", "__name__": pkg_name}
    exec(compile("\n".join(lines) + "\n", f"<mut:{rel_path}:{lineno}>", "exec"), ns)
    return ns


def _run_probes(mutated: bool) -> list[tuple[str, bool, str]]:
    out: list[tuple[str, bool, str]] = []
    t0 = datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc)

    # 1. ledger.py:1203 roll_receipts (`except Exception:` -> `except ():`)
    fn_rr = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/ledger.py", 1203,
            "        except Exception:  # noqa: BLE001 -- must never wedge the coordinator",
            "        except ():  # noqa: BLE001 -- must never wedge the coordinator",
            "heatpump_optimizer.ledger",
        )["roll_receipts"]
        if mutated else ledger.roll_receipts
    )
    ml = ledger.MonthlyLedger()
    ml.add(t0, "spot", kwh=1.0, sek=1.0)
    crashed = False
    try:
        def _boom(_m: str) -> dict:
            raise RuntimeError("corrupt month")
        kept, _ = fn_rr(ml, {}, "2026-07", _boom)
        ok = kept.get("2026-06") == {"month": "2026-06", "lines": {}}
    except RuntimeError:
        crashed = True
        ok = False
    out.append(("except-ledger-1203", crashed or not ok, f"crashed={crashed}"))

    # 2. store.py:427 async_peek (`while ...:` -> `while False:`)
    cls_qs = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/store.py", 427,
            "        while self._reads.latest is not None and not self._reads.latest.done():",
            "        while False:",
            "heatpump_optimizer.store",
        )["QuarantiningStore"]
        if mutated else store.QuarantiningStore
    )

    async def _test_peek_overlap() -> bool:
        loop = asyncio.get_running_loop()
        gate = loop.create_future()
        reads_obj = store._Reads()
        reads_obj.latest = gate
        waited = False

        qs = object.__new__(cls_qs)
        qs._reads = reads_obj

        async def _fake_wait():
            nonlocal waited
            waited = True
            if not gate.done():
                gate.set_result(None)

        async def _fake_read():
            return {"ok": True}, False

        qs.async_wait_for_read = _fake_wait
        qs._async_read = _fake_read
        qs._store_key = "probe_peek_key"
        await qs.async_peek()
        return not waited

    overlap = asyncio.run(_test_peek_overlap())
    out.append(("while-store-427", overlap, f"bypassed_wait={overlap}"))

    # 3. store.py:300 save_held (`except Exception as err:` -> `except () as err:`)
    fn_sh = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/store.py", 300,
            "    except Exception as err:  # noqa: BLE001 - a lost save never breaks its caller",
            "    except () as err:  # noqa: BLE001 - a lost save never breaks its caller",
            "heatpump_optimizer.store",
        )["save_held"]
        if mutated else store.save_held
    )
    sh_crashed = False
    try:
        async def _bad_save():
            raise OSError("disk full")
        class _Owner:
            pass
        asyncio.run(fn_sh(_Owner(), "probe store", _bad_save))
    except OSError:
        sh_crashed = True
    out.append(("except-store-300", sh_crashed, f"crashed={sh_crashed}"))

    # 4. store.py:278 load_mapping (`except Exception as err:` -> `except () as err:`)
    fn_lm = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/store.py", 278,
            "    except Exception as err:  # noqa: BLE001",
            "    except () as err:  # noqa: BLE001",
            "heatpump_optimizer.store",
        )["load_mapping"]
        if mutated else store.load_mapping
    )
    lm_crashed = False
    try:
        class _BadStore:
            async def async_load(self):
                raise RuntimeError("corrupt json")
        asyncio.run(fn_lm(_BadStore(), "probe mapping"))
    except RuntimeError:
        lm_crashed = True
    out.append(("except-store-278", lm_crashed, f"crashed={lm_crashed}"))

    # 5. __init__.py:165 _take_fresh_handover (`except (AttributeError, TypeError):` -> `except ():`)
    fn_th = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/__init__.py", 165,
            "    except (AttributeError, TypeError):",
            "    except ():",
            "heatpump_optimizer",
        )["_take_fresh_handover"]
        if mutated else pkg_init._take_fresh_handover
    )
    fake_hass = SimpleNamespace(data={})
    pkg_init._plan_handovers(fake_hass)["e1"] = {"p": 1}
    pkg_init._handover_stamps(fake_hass)["e1"] = "not-a-datetime"
    th_crashed = False
    try:
        fn_th(fake_hass, "e1", 30.0)
    except (AttributeError, TypeError):
        th_crashed = True
    out.append(("except-init-165", th_crashed, f"crashed={th_crashed}"))

    # 6. accuracy.py:583 plan_promise (`except (TypeError, ValueError):` -> `except ():`)
    fn_pp = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/accuracy.py", 583,
            "    except (TypeError, ValueError):  # a None step: the plan priced nothing there",
            "    except ():  # a None step: the plan priced nothing there",
            "heatpump_optimizer.accuracy",
        )["plan_promise"]
        if mutated else accuracy.plan_promise
    )
    pp_crashed = False
    try:
        fn_pp(t0, 0.25, [20.0, 20.5], [1.0], [], ["bad"])  # type: ignore[list-item]
    except (TypeError, ValueError):
        pp_crashed = True
    out.append(("except-acc-583", pp_crashed, f"crashed={pp_crashed}"))

    # 7. accuracy.py:664 _stored_promise (`except (TypeError, ValueError, KeyError, OverflowError):` -> `except ():`)
    fn_sp = (
        _exec_mutated(
            "custom_components/heatpump_optimizer/accuracy.py", 664,
            "    except (TypeError, ValueError, KeyError, OverflowError):",
            "    except ():",
            "heatpump_optimizer.accuracy",
        )["_stored_promise"]
        if mutated else accuracy._stored_promise
    )
    sp_crashed = False
    try:
        fn_sp({"start": t0.isoformat()})
    except (TypeError, ValueError, KeyError, OverflowError):
        sp_crashed = True
    out.append(("except-acc-664", sp_crashed, f"crashed={sp_crashed}"))

    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=("none", "disable-handlers"), default="none")
    args = ap.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    res = _run_probes(mutated=(args.perturb == "disable-handlers"))
    n_delta = sum(1 for _n, hit, _d in res if hit)
    for name, hit, detail in res:
        print(f"PROBE {name} delta={int(hit)} {detail}")

    t_proc = time.process_time() - t_proc0
    t_thr = max(time.thread_time() - t_thr0, 1e-9)
    print(f"RESULT perturb={args.perturb} mode")
    print(f"RESULT listed_probes_total={len(res)} count")
    print(f"RESULT listed_deltas={n_delta} count")
    print(f"RESULT thread_factor={t_proc / t_thr:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
