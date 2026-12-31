#!/usr/bin/env python3
"""D3-s2 M2 mutant pre-screen harness (isolated worktree copy, row-hiding anti-vacuity).

Metric: survival count across a named set of D3-s2 mutants (all 13 debt:D3-s2
ratcheted mutants plus selected LISTED-only EXCEPT_OFF/WHILE_OFF mutants and a
comment-only null control) driven against measured-closure scripts via
`tests/mutation_table.py`'s own `killed()` rule, hiding any ledger rows that
the mutant itself invalidates so `tests/entities.py` cannot register a vacuous
staleness kill.

Command:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2-twin/m2_prescreen.py \
    --only debt-all --drivers fast --baseline-sha 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Perturbation:
  Pass `--only null-comment` (must survive every driver: 0 kills) vs a live
  mutant id (e.g. `debt-inputs-684` or `except-ledger-1203`).

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  null-comment survives all drivers (killed=0); debt and EXCEPT_OFF/WHILE_OFF
  outcomes are printed verbatim per mutant with exact rc and failing counts.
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
import json
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tests"))
import mutation_table as mt  # noqa: E402

# Fast/medium closure drivers (skipping stress.py, edge.py, backtest.py per D3.md,
# plus node/arch/stub-only golden.py which duplicates env_drift.py).
FAST_DRIVERS = (
    "tests/wood_advisor.py",
    "tests/solar_alignment.py",
    "tests/boost_duration.py",
    "tests/debug_collect.py",
    "tests/deployment_shape.py",
    "tests/plan_view.py",
    "tests/features_cycle.py",
    "tests/assistant.py",
    "tests/block_duty.py",
    "tests/manual_plan.py",
    "tests/validate.py",
    "tests/structure.py",
    "tests/guard_pins.py",
    "tests/setup_check.py",
    "tests/config_flow_steps.py",
    "tests/features_inputs.py",
    "tests/finite_boundary.py",
    "tests/features_surface.py",
    "tests/class_ratchet.py",
    "tests/cycle_lane.py",
    "tests/features_dhw.py",
    "tests/optimality.py",
    "tests/boost_drift_replay.py",
    "tests/doc_claims.py",
    "tests/features_actuation.py",
)

# Exact single-line mutants keyed by short id.
MUTANTS: dict[str, dict[str, str | int]] = {
    "null-comment": {
        "file": "custom_components/heatpump_optimizer/ledger.py",
        "line": 1193,
        "kind": "NULL_COMMENT",
        "old": "    closed = sorted(k for k in ledger.months if k < current and k not in reports)",
        "new": "    closed = sorted(k for k in ledger.months if k < current and k not in reports)  # null",
    },
    # --- All 13 debt:D3-s2 ratcheted sites (10 unique anchors) ---
    "debt-acc-235": {
        "file": "custom_components/heatpump_optimizer/accuracy.py",
        "line": 235,
        "kind": "GUARD_OFF",
        "old": "        if promise is None:",
        "new": "        if False:",
    },
    "debt-acc-575a": {
        "file": "custom_components/heatpump_optimizer/accuracy.py",
        "line": 575,
        "kind": "CMP_BOUND",
        "old": "    if steps < 1 or (dhw and len(dhw) < steps):",
        "new": "    if steps <= 1 or (dhw and len(dhw) < steps):",
    },
    "debt-acc-575b": {
        "file": "custom_components/heatpump_optimizer/accuracy.py",
        "line": 575,
        "kind": "CMP_BOUND",
        "old": "    if steps < 1 or (dhw and len(dhw) < steps):",
        "new": "    if steps < 1 or (dhw and len(dhw) <= steps):",
    },
    "debt-acc-575g": {
        "file": "custom_components/heatpump_optimizer/accuracy.py",
        "line": 575,
        "kind": "GUARD_OFF",
        "old": "    if steps < 1 or (dhw and len(dhw) < steps):",
        "new": "    if False:",
    },
    "debt-acc-611a": {
        "file": "custom_components/heatpump_optimizer/accuracy.py",
        "line": 611,
        "kind": "CMP_BOUND",
        "old": "    span = [s for s in samples if start < s.when <= end]",
        "new": "    span = [s for s in samples if start <= s.when <= end]",
    },
    "debt-acc-611b": {
        "file": "custom_components/heatpump_optimizer/accuracy.py",
        "line": 611,
        "kind": "CMP_BOUND",
        "old": "    span = [s for s in samples if start < s.when <= end]",
        "new": "    span = [s for s in samples if start < s.when < end]",
    },
    "debt-acc-667": {
        "file": "custom_components/heatpump_optimizer/accuracy.py",
        "line": 667,
        "kind": "CMP_BOUND",
        "old": "            or len(room) != len(cost) or len(room) < 2",
        "new": "            or len(room) != len(cost) or len(room) <= 2",
    },
    "debt-inputs-684": {
        "file": "custom_components/heatpump_optimizer/inputs.py",
        "line": 684,
        "kind": "CMP_BOUND",
        "old": "    return step if step is not None and step > 0.0 else DEFAULT_SETPOINT_STEP",
        "new": "    return step if step is not None and step >= 0.0 else DEFAULT_SETPOINT_STEP",
    },
    "debt-ledger-1157": {
        "file": "custom_components/heatpump_optimizer/ledger.py",
        "line": 1157,
        "kind": "CMP_BOUND",
        "old": '                abs(reason_kwh - raw_spot["kwh"]) <= 0.05',
        "new": '                abs(reason_kwh - raw_spot["kwh"]) < 0.05',
    },
    "debt-ledger-1158": {
        "file": "custom_components/heatpump_optimizer/ledger.py",
        "line": 1158,
        "kind": "CMP_BOUND",
        "old": '                and abs(reason_sek - raw_spot["sek"]) <= 0.05',
        "new": '                and abs(reason_sek - raw_spot["sek"]) < 0.05',
    },
    "debt-ledger-1193": {
        "file": "custom_components/heatpump_optimizer/ledger.py",
        "line": 1193,
        "kind": "CMP_BOUND",
        "old": "    closed = sorted(k for k in ledger.months if k < current and k not in reports)",
        "new": "    closed = sorted(k for k in ledger.months if k <= current and k not in reports)",
    },
    "debt-ledger-1213": {
        "file": "custom_components/heatpump_optimizer/ledger.py",
        "line": 1213,
        "kind": "CLAMP_DROP",
        "old": "    for old in sorted(kept)[: max(0, len(kept) - KEEP_MONTHS)]:",
        "new": "    for old in sorted(kept)[: (0)]:",
    },
    "debt-store-134": {
        "file": "custom_components/heatpump_optimizer/store.py",
        "line": 134,
        "kind": "GUARD_OFF",
        "old": "    if isinstance(value, tuple):",
        "new": "    if False:",
    },
    # --- High-consequence LISTED-only EXCEPT_OFF / WHILE_OFF (outside d3-sites) ---
    "except-ledger-1203": {
        "file": "custom_components/heatpump_optimizer/ledger.py",
        "line": 1203,
        "kind": "EXCEPT_OFF",
        "old": "        except Exception:  # noqa: BLE001 -- must never wedge the coordinator",
        "new": "        except ():  # noqa: BLE001 -- must never wedge the coordinator",
    },
    "except-store-278": {
        "file": "custom_components/heatpump_optimizer/store.py",
        "line": 278,
        "kind": "EXCEPT_OFF",
        "old": "    except Exception as err:  # noqa: BLE001",
        "new": "    except () as err:  # noqa: BLE001",
    },
    "except-store-300": {
        "file": "custom_components/heatpump_optimizer/store.py",
        "line": 300,
        "kind": "EXCEPT_OFF",
        "old": "    except Exception as err:  # noqa: BLE001 - a lost save never breaks its caller",
        "new": "    except () as err:  # noqa: BLE001 - a lost save never breaks its caller",
    },
    "except-store-403": {
        "file": "custom_components/heatpump_optimizer/store.py",
        "line": 403,
        "kind": "EXCEPT_OFF",
        "old": "            except _DOWNGRADE:",
        "new": "            except ():",
    },
    "except-store-407": {
        "file": "custom_components/heatpump_optimizer/store.py",
        "line": 407,
        "kind": "EXCEPT_OFF",
        "old": "            except NotImplementedError:  # read, at a version no migration reads: a reset, saved",
        "new": "            except ():  # read, at a version no migration reads: a reset, saved",
    },
    "except-store-410": {
        "file": "custom_components/heatpump_optimizer/store.py",
        "line": 410,
        "kind": "EXCEPT_OFF",
        "old": "            except asyncio.CancelledError:  # nothing installed: a save is refused, and says so (a shutdown makes none)",
        "new": "            except ():  # nothing installed: a save is refused, and says so (a shutdown makes none)",
    },
    "except-store-413": {
        "file": "custom_components/heatpump_optimizer/store.py",
        "line": 413,
        "kind": "EXCEPT_OFF",
        "old": "            except Exception as err:",
        "new": "            except () as err:",
    },
    "while-store-427": {
        "file": "custom_components/heatpump_optimizer/store.py",
        "line": 427,
        "kind": "WHILE_OFF",
        "old": "        while self._reads.latest is not None and not self._reads.latest.done():",
        "new": "        while False:",
    },
    "except-services-659": {
        "file": "custom_components/heatpump_optimizer/services.py",
        "line": 659,
        "kind": "EXCEPT_OFF",
        "old": '    except (ValueError, OverflowError):  # "nan", "inf", 1e300: ``vol.Coerce(float)`` admits them',
        "new": '    except ():  # "nan", "inf", 1e300: ``vol.Coerce(float)`` admits them',
    },
    "except-climate-258": {
        "file": "custom_components/heatpump_optimizer/climate.py",
        "line": 258,
        "kind": "EXCEPT_OFF",
        "old": "        except Exception as err:",
        "new": "        except () as err:",
    },
    "except-button-248": {
        "file": "custom_components/heatpump_optimizer/button.py",
        "line": 248,
        "kind": "EXCEPT_OFF",
        "old": "        except ProcessWorkerUnavailable as err:",
        "new": "        except () as err:",
    },
    "except-diag-377": {
        "file": "custom_components/heatpump_optimizer/diagnostics.py",
        "line": 377,
        "kind": "EXCEPT_OFF",
        "old": "    except Exception:  # noqa: BLE001 -- diagnostics never breaks",
        "new": "    except ():  # noqa: BLE001 -- diagnostics never breaks",
    },
    "except-diag-408": {
        "file": "custom_components/heatpump_optimizer/diagnostics.py",
        "line": 408,
        "kind": "EXCEPT_OFF",
        "old": "    except Exception:  # noqa: BLE001 -- diagnostics never breaks",
        "new": "    except ():  # noqa: BLE001 -- diagnostics never breaks",
    },
    "except-init-165": {
        "file": "custom_components/heatpump_optimizer/__init__.py",
        "line": 165,
        "kind": "EXCEPT_OFF",
        "old": "    except (AttributeError, TypeError):",
        "new": "    except ():",
    },
    "except-init-313": {
        "file": "custom_components/heatpump_optimizer/__init__.py",
        "line": 313,
        "kind": "EXCEPT_OFF",
        "old": "    except Exception:  # noqa: BLE001 - version is cosmetic, never block setup",
        "new": "    except ():  # noqa: BLE001 - version is cosmetic, never block setup",
    },
    "except-acc-583": {
        "file": "custom_components/heatpump_optimizer/accuracy.py",
        "line": 583,
        "kind": "EXCEPT_OFF",
        "old": "    except (TypeError, ValueError):  # a None step: the plan priced nothing there",
        "new": "    except ():  # a None step: the plan priced nothing there",
    },
    "except-acc-664": {
        "file": "custom_components/heatpump_optimizer/accuracy.py",
        "line": 664,
        "kind": "EXCEPT_OFF",
        "old": "    except (TypeError, ValueError, KeyError, OverflowError):",
        "new": "    except ():",
    },
}

DEBT_IDS = [k for k in MUTANTS if k.startswith("debt-")]
LISTED_IDS = [k for k in MUTANTS if k.startswith(("except-", "while-"))]


def _swapins() -> int:
    return resource.getrusage(resource.RUSAGE_SELF).ru_majflt


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def _resolve_ids(spec: str) -> list[str]:
    out: list[str] = []
    for tok in spec.split(","):
        tok = tok.strip()
        if not tok:
            continue
        if tok == "debt-all":
            out.extend(DEBT_IDS)
        elif tok == "listed-all":
            out.extend(LISTED_IDS)
        elif tok in MUTANTS:
            out.append(tok)
        else:
            raise SystemExit(f"unknown mutant id: {tok}")
    return out


def _apply_line(src: str, lineno: int, old: str, new: str) -> str:
    lines = src.splitlines()
    if lineno < 1 or lineno > len(lines):
        raise RuntimeError(f"line {lineno} out of range (len={len(lines)})")
    if lines[lineno - 1] != old:
        raise RuntimeError(
            f"line {lineno} mismatch:\n  got:  {lines[lineno - 1]!r}\n  want: {old!r}"
        )
    lines[lineno - 1] = new
    return "\n".join(lines) + ("\n" if src.endswith("\n") else "")


def _hide_rows(tree: Path, rel_paths: list[str]) -> list[tuple[Path, bytes]]:
    saved: list[tuple[Path, bytes]] = []
    for rp in rel_paths:
        p = tree / rp
        if p.exists():
            saved.append((p, p.read_bytes()))
            p.unlink()
    return saved


def _restore_rows(saved: list[tuple[Path, bytes]]) -> None:
    for p, data in saved:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)


def _clone_tree(dest: Path) -> Path:
    """Create an isolated detached worktree preserving stripped deletions and overlays."""
    subprocess.run(
        ["git", "worktree", "add", "--detach", "--quiet", str(dest), "HEAD"],
        cwd=ROOT, check=True, capture_output=True,
    )
    deleted = subprocess.run(
        ["git", "ls-files", "-z", "--deleted"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout.split(b"\0")
    for raw in deleted:
        if raw:
            p = dest / raw.decode()
            if p.is_file() or p.is_symlink():
                p.unlink()
    listing = subprocess.run(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT, check=True, capture_output=True,
    ).stdout.split(b"\0")
    existing = b"\0".join(raw for raw in listing if raw and (ROOT / raw.decode()).exists()) + b"\0"
    tar = subprocess.run(
        ["tar", "-c", "--null", "-T", "-", "-f", "-"],
        cwd=ROOT, check=True, input=existing, stdout=subprocess.PIPE,
    ).stdout
    subprocess.run(["tar", "-x", "-C", str(dest)], input=tar, check=True)
    return dest


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", required=True, help="Comma-separated mutant ids, debt-all, or listed-all")
    ap.add_argument(
        "--drivers",
        default="fast",
        help="'fast', 'drift', or comma-separated script paths",
    )
    ap.add_argument("--baseline-sha", required=True)
    ap.add_argument("--timeout", type=int, default=240)
    ap.add_argument("--no-early-stop", action="store_true")
    ap.add_argument("--baseline-cache", default="")
    ap.add_argument("--json-out", default="")
    args = ap.parse_args()

    ids = _resolve_ids(args.only)
    if args.drivers == "fast":
        driver_list = list(FAST_DRIVERS)
    elif args.drivers == "drift":
        driver_list = ["tests/env_drift.py"]
    elif args.drivers == "fast+drift":
        driver_list = [*FAST_DRIVERS, "tests/env_drift.py"]
    else:
        driver_list = [d.strip() for d in args.drivers.split(",") if d.strip()]

    closures = mt.load_closures()
    budgets = mt.load_budgets()
    tmp_root = Path(tempfile.mkdtemp(prefix="hpo-m2-prescreen-"))
    clone = tmp_root / "wt"

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    records: list[dict] = []
    baseline_runs: dict[str, mt.ScriptRun] = {}
    killed_n = 0
    survived_n = 0
    bcache_path = Path(args.baseline_cache) if args.baseline_cache else None
    bcache: dict[str, dict] = {}
    if bcache_path and bcache_path.is_file():
        bcache = json.loads(bcache_path.read_text())

    try:
        _clone_tree(clone)
        needed_drivers: list[str] = []
        for mid in ids:
            m = MUTANTS[mid]
            for d in driver_list:
                if d == "tests/env_drift.py" or str(m["file"]) in closures.get(d, ()):
                    if d not in needed_drivers:
                        needed_drivers.append(d)

        for d in needed_drivers:
            if d == "tests/env_drift.py":
                baseline_runs[d] = mt.ScriptRun(0, 0, 0.0, "", "")
                continue
            if d in bcache:
                c = bcache[d]
                baseline_runs[d] = mt.ScriptRun(int(c["rc"]), int(c["failed"]), float(c["seconds"]), "", "")
                print(f"BASELINE_CACHED {d} rc={c['rc']} failed={c['failed']} wall_s={c['seconds']:.1f}")
                sys.stdout.flush()
                continue
            run = mt.run_script(d, clone, args.timeout)
            baseline_runs[d] = run
            if not run.timed_out:
                bcache[d] = {"rc": run.rc, "failed": run.failed, "seconds": round(run.seconds, 2)}
                if bcache_path:
                    bcache_path.write_text(json.dumps(bcache, indent=2) + "\n")
            print(f"BASELINE {d} rc={run.rc} failed={run.failed} timed_out={int(run.timed_out)} wall_s={run.seconds:.1f}")
            sys.stdout.flush()

        for mid in ids:
            m = MUTANTS[mid]
            rel = str(m["file"])
            ln = int(m["line"])
            old = str(m["old"])
            new = str(m["new"])
            src_path = clone / rel
            before = src_path.read_text()
            after = _apply_line(before, ln, old, new)
            inv_rows = mt.invalidated_rows(budgets, rel, before, after)
            applicable = [
                d for d in driver_list
                if d == "tests/env_drift.py" or rel in closures.get(d, ())
            ]

            t0 = time.monotonic()
            killer = None
            kills: list[dict] = []
            ran: list[dict] = []
            timed_out: list[str] = []
            baseline_red_n = 0
            saved_rows: list[tuple[Path, bytes]] = []
            try:
                mt._write_dropping_bytecode(src_path, after)
                for d in applicable:
                    base = baseline_runs[d]
                    if d != "tests/env_drift.py" and base.rc != 0 and base.failed == 0:
                        ran.append({"driver": d, "status": "baseline_red", "rc": base.rc})
                        baseline_red_n += 1
                        continue
                    extra_args, extra_env = (
                        (["--all", args.baseline_sha], {})
                        if d == "tests/env_drift.py"
                        else ([], {})
                    )
                    if d == "tests/entities.py" and inv_rows:
                        saved_rows = _hide_rows(clone, inv_rows)
                    try:
                        r = mt.run_script(
                            d, clone, args.timeout,
                            extra_args=extra_args, extra_env=extra_env,
                        )
                    finally:
                        if saved_rows:
                            _restore_rows(saved_rows)
                            saved_rows = []
                    is_kill = mt.killed(d, r, base)
                    item = {
                        "driver": d,
                        "rc": r.rc,
                        "failed": r.failed,
                        "wall_s": round(r.seconds, 2),
                        "timed_out": r.timed_out,
                        "killed": is_kill,
                    }
                    ran.append(item)
                    print(f"  DRIVER {mid} {d} rc={r.rc} failed={r.failed} killed={int(is_kill)} wall_s={r.seconds:.1f}")
                    sys.stdout.flush()
                    if r.timed_out:
                        timed_out.append(d)
                    if is_kill:
                        kills.append(item)
                        if killer is None:
                            killer = d
                        if not args.no_early_stop:
                            break
            finally:
                mt._write_dropping_bytecode(src_path, before)

            if killer:
                status = "killed"
            elif timed_out:
                status = "inconclusive_timeout"
            elif ran and baseline_red_n == len(ran):
                status = "inconclusive_baseline_red"
            else:
                status = "survived"
            if status == "killed":
                killed_n += 1
            elif status == "survived":
                survived_n += 1
            wall = round(time.monotonic() - t0, 2)
            rec = {
                "id": mid,
                "file": rel,
                "line": ln,
                "kind": m["kind"],
                "old": old,
                "new": new,
                "invalidated_rows_hidden": inv_rows,
                "status": status,
                "killer": killer,
                "kills": kills,
                "ran": ran,
                "timed_out": timed_out,
                "wall_s": wall,
            }
            records.append(rec)
            if args.json_out:
                Path(args.json_out).write_text(json.dumps(records, indent=2) + "\n")
            print(
                f"MUTANT {mid} status={status} killer={killer or 'none'} "
                f"ran={len(ran)}/{len(applicable)} hidden_rows={len(inv_rows)} wall_s={wall:.1f}"
            )
            sys.stdout.flush()
    finally:
        mt.drop_tree(clone)
        shutil.rmtree(tmp_root, ignore_errors=True)

    t_proc = time.process_time() - t_proc0
    t_thr = max(time.thread_time() - t_thr0, 1e-9)
    print(f"RESULT mutants_run={len(records)} count")
    print(f"RESULT killed={killed_n} count")
    print(f"RESULT survived={survived_n} count")
    print(f"RESULT thread_factor={t_proc / t_thr:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
