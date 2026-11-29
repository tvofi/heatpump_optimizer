# Review packet #3960
head: c2ca88df8f1df4987ba9a20983e1e174c2512257
base: 6d57b453b2496799f874235108acc80738722f11

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
CodeQL id=141236307588 success
arch-score / arch-score id=141235915537 in_progress
arm id=141234696084 skipped
budget-raise-gate / budget-raise-gate id=141235915483 in_progress
cancel-superseded id=141234701015 success
codeql id=141235916194 skipped
codeql / Analyze (actions) id=141235813041 success
codeql / Analyze (javascript-typescript) id=141235813082 success
codeql / Analyze (python) id=141235813066 success
governance id=141235916828 skipped
governance / env-matrix id=141235813004 in_progress
governance / instrument-self-tests id=141235813058 queued
governance / policy-docs id=141235813011 queued
governance / record id=141235813959 skipped
governance / wave-script id=141235813022 success
hassfest id=141235916527 skipped
hassfest / hassfest id=141235813145 success
kernel-points id=141235916573 skipped
prelude id=141234700871 success
tests id=141235917029 skipped
tests / arch-instrument id=141236356179 queued
tests / briefs id=141235813049 queued
tests / browser id=141236356246 queued
tests / closure-scope id=141235813052 success
tests / closures id=141236356230 queued
tests / coverage id=141236356195 queued
tests / fast (3.14, 1/4) id=141236356224 queued
tests / fast (3.14, 2/4) id=141236356279 queued
tests / fast (3.14, 3/4) id=141236356276 queued
tests / fast (3.14, 4/4) id=141236356229 queued
tests / mutation id=141235813068 queued
tests / nightly-ha id=141236357144 skipped
tests / nightly-status id=141235813134 queued
tests / replay id=141236356243 queued
tests / typing id=141236356239 queued
validate id=141235916632 skipped
validate / validate-hacs id=141235813032 in_progress

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 141235813058: queued has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
none

## carry_audit at the head
NOTE body item 9954cb69: dismissed:a seat-side instrument gap answered here by adding the class to the prelude; one instance, no destination stage reads it
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         bash tools/audit/seat/cloud-setup.sh --kernels python3 dev/audit/harnesses/r11_carry_d0_continuation_sweep.py
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/optimality.py
             `tests/optimality.py` is in the tree at this head
  ok         tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) PYTHONPATH=tests/hastub ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  unverified git diff --stat 83cb59373f -- tests/features.py
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         tests/features.py has 105273 lines, above the 104695
             `tests/features.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head

FIGURES: 10 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_space_only.move_starts.RETURN_DEL.61286074.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_space_only.move_starts.RETURN_DEL.61286074.json
deleted file mode 100644
index c8f689b655..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_space_only.move_starts.RETURN_DEL.61286074.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._optimize_space_only.move_starts RETURN_DEL 61286074",
-  "killed_by": "tests/features.py",
-  "old": "            return cands",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 6ff749d6c1d61a311308c2373fb47ae1d9ff4198: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index f19377797c..a4e6563829 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -5616,23 +5616,23 @@ class HeatPumpOptimizer:
             crosses the floor from the smooth guess can bend away from a
             basin the half price reaches: the backtest's 750 L storage house
             shipped a plan its own objective scores 0.83 worse. So the guess
-            is refined at the half price first; what ships is still decided
-            by the true objective, against every other start. One plain
-            L-BFGS-B run inside the multi-start's own budget: it moves a
-            start, it is not one.
+            is refined at the half price (one L-BFGS-B run in the multi-start's
+            budget) and joins the starts BESIDE the plain guess, never in its
+            place: from a low tank the half-price basin is the worse (#3881),
+            and the minimum that ships keeps the better only if both solve.
             """
             first = len(h.extra_starts or ())
             if not self.model.params.two_zone_enabled:
                 return cands
             self._floor_l1_scale = 0.5
             try:
-                cands[first] = np.asarray(_lbfgsb_run(
+                moved = np.asarray(_lbfgsb_run(
                     descent, descent_batch, cands[first], bounds, (),
                     maxiter,
                 ).x, dtype=float)
             finally:
                 self._floor_l1_scale = 1.0
-            return cands
+            return cands[:first] + [moved] + cands[first:]
 
         if h.extra_starts:
             starts = list(h.extra_starts) + starts
diff --git a/dev/audit/harnesses/r11_carry_d0_continuation_sweep.py b/dev/audit/harnesses/r11_carry_d0_continuation_sweep.py
new file mode 100644
index 0000000000..347bdea4cb
--- /dev/null
+++ b/dev/audit/harnesses/r11_carry_d0_continuation_sweep.py
@@ -0,0 +1,132 @@
+#!/usr/bin/env python3
+"""R11-CARRY-D0-CONTINUATION (#3881): does the two-zone half-price
+continuation ever ship a storage plan worse than the multi-start without it?
+
+tests/features.py's R9-F2.1 P3 check solves one buffer-tank start (55 C) and
+asserts a strict gain there; it says nothing about any other start. This
+harness is that check's storage solve with the tank start as a parameter,
+swept over 35, 38, 40, 42, 45, 50 and 55 C, each solved twice in one run:
+
+  j_on   -- production's `HeatPumpOptimizer.optimize`, continuation live.
+  j_off  -- the same solve with `_multi_start_minimize`'s `move_starts`
+            forced to the parameter's own default identity: the plain
+            multi-start, reached by one parameter, not by a second copy.
+  regression = j_on - j_off. Positive is the defect #3881 names: the
+            continuation's plan scores worse, under the true objective, than
+            the plan the multi-start reaches without it.
+
+Null arm, exact: `move_starts` returns its candidates untouched unless
+`two_zone_enabled`, so the single-zone solve at each start must ship the
+same schedule bit-identically on and off (`single_zone_bit_identical=1`);
+a 0 there means the probe reads noise, not the continuation.
+
+The figures move with the OpenBLAS kernel class; read them under each with
+
+    bash tools/audit/seat/cloud-setup.sh --kernels \\
+        python3 dev/audit/harnesses/r11_carry_d0_continuation_sweep.py
+
+One RESULT line per start and arm, then `worst_regression` (the maximum of
+`regression` over the starts) and thread_factor/load1/swapins per the
+harness contract. No EXPECTED RESULT line: every figure is kernel-dependent.
+"""
+def repo_root(start):
+    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
+    from pathlib import Path
+    here = Path(start).resolve()
+    if here.is_file():
+        here = here.parent
+    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
+    for cand in (here, *here.parents):
+        if (cand / marker).is_file():
+            return cand
+    raise RuntimeError(f"no repository root above {start}")
+
+
+import os  # noqa: E402
+import resource  # noqa: E402
+import subprocess  # noqa: E402
+import sys  # noqa: E402
+import time  # noqa: E402
+from datetime import datetime  # noqa: E402
+from unittest import mock  # noqa: E402
+
+ROOT = str(repo_root(__file__))
+os.chdir(ROOT)
+for _part in ("custom_components", os.path.join("tests", "hastub"), "tests"):
+    sys.path.insert(0, os.path.join(ROOT, _part))
+
+import numpy as np  # noqa: E402
+
+from profiles import house, prices, solve_inputs, weather  # noqa: E402
+from heatpump_optimizer import optimizer as optm  # noqa: E402
+from heatpump_optimizer.optimizer import (  # noqa: E402
+    HeatPumpOptimizer, OptimizationConfig)
+from heatpump_optimizer.thermal_model import (  # noqa: E402
+    ThermalModel, ThermalParameters, ThermalState)
+
+FULL_MS = optm._multi_start_minimize
+STARTS_C = (35.0, 38.0, 40.0, 42.0, 45.0, 50.0, 55.0)
+
+
+def nocont_ms(objective, starts, bounds, *a, **kw):
+    """The production multi-start with the continuation removed."""
+    kw = dict(kw)
+    kw["move_starts"] = lambda cands, maxiter: cands
+    return FULL_MS(objective, starts, bounds, *a, **kw)
+
+
+def storage_solve(two_zone, tank_c, continuation=True):
+    """features.py's _f21_storage_solve, the tank start a parameter."""
+    cfg = house(two_zone=two_zone, dhw=False, buffer_tank_volume=750.0,
+                buffer_max_temperature=70.0, mixing_valve_mode="manual")
+    params = ThermalParameters.from_config(cfg)
+    params.dhw_enabled = False
+    opt = HeatPumpOptimizer(
+        ThermalModel(params),
+        OptimizationConfig(
+            horizon_hours=24, time_step_minutes=15,
+            target_temp=cfg["target_temperature"],
+            min_temp=cfg["min_temperature"], max_temp=cfg["max_temperature"]))
+    t0 = datetime(2026, 1, 15, 0, 0)
+    out, wind, rain, sun = weather("winter_cold", t0)
+    st = ThermalState(
+        room_temperature=20.0, upper_floor_temperature=20.0,
+        lower_floor_temperature=20.0, slab_temperature=21.0,
+        buffer_tank_temperature=tank_c, outdoor_temperature=float(out[0]))
+    inputs = solve_inputs(
+        initial_state=st, prices=prices("winter_typical", t0),
+        outdoor_temps=out, wind_speeds=wind, precipitation=rain,
+        solar_radiation=sun, start_time=t0)
+    if continuation:
+        res = opt.optimize(inputs=inputs)
+    else:
+        with mock.patch.object(optm, "_multi_start_minimize", nocont_ms):
+            res = opt.optimize(inputs=inputs)
+    return np.asarray(res.power_schedule), float(res.objective_value)
+
+
+core = os.environ.get("OPENBLAS_CORETYPE") or "(unset)"
+head = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
+                      capture_output=True, text=True).stdout.strip()
+print(f"environment: OPENBLAS_CORETYPE={core} numpy={np.__version__} "
+      f"python={sys.version.split()[0]} head={head}", flush=True)
+started = time.perf_counter()
+cpu0 = time.process_time()
+worst = -np.inf
+for tank in STARTS_C:
+    tag = f"{int(tank)}c"
+    _, j_on = storage_solve(True, tank)
+    _, j_off = storage_solve(True, tank, continuation=False)
+    worst = max(worst, j_on - j_off)
+    print(f"RESULT two_zone_{tag}_j_on={j_on:.6f}", flush=True)
+    print(f"RESULT two_zone_{tag}_j_off={j_off:.6f}", flush=True)
+    print(f"RESULT two_zone_{tag}_regression={j_on - j_off:+.6f}", flush=True)
+    pw_on, s_on = storage_solve(False, tank)
+    pw_off, s_off = storage_solve(False, tank, continuation=False)
+    same = int(bool(s_on == s_off and np.array_equal(pw_on, pw_off)))
+    print(f"RESULT single_zone_{tag}_bit_identical={same}", flush=True)
+print(f"RESULT worst_regression={worst:+.6f}", flush=True)
+wall = time.perf_counter() - started
+print(f"RESULT thread_factor={(time.process_time() - cpu0) / max(wall, 1e-9):.2f}")
+print(f"RESULT load1={os.getloadavg()[0]:.2f}")
+print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_nswap}")
diff --git a/dev/programme/delivery/3960.md b/dev/programme/delivery/3960.md
new file mode 100644
index 0000000000..6e8833d92d
--- /dev/null
+++ b/dev/programme/delivery/3960.md
@@ -0,0 +1 @@
+- [#3960](https://github.com/tvofi/heatpump_optimizer/pull/3960) — **open**, Two-zone continuation joins the multi-start beside the plain start, so it never ships a worse plan (R11-CARRY-D0-CONTINUATION)
diff --git a/tests/closures.json b/tests/closures.json
index 93d9c42ce6..e2c988c020 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -5062,6 +5062,7 @@
    "dev/audit/harnesses/r10_weekday_range_twins.py",
    "dev/audit/harnesses/r11_advisor_measures.py",
    "dev/audit/harnesses/r11_card_pipe_hit.mjs",
+   "dev/audit/harnesses/r11_carry_d0_continuation_sweep.py",
    "dev/audit/harnesses/r11_comments_production_reconcile.py",
    "dev/audit/harnesses/r11_comments_ratchet_mutants.py",
    "dev/audit/harnesses/r11_comments_ratchet_reconcile.py",
diff --git a/tests/features.py b/tests/features.py
index d87e61200d..0eb9a41bef 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -72377,13 +72377,13 @@ R.check(
     f"after a two-zone solve {_f21_after:.6f}, a fresh optimizer {_f21_fresh:.6f}",
 )
 
-# The continuation moves the plain first start, not a caller's extra start,
-# and under the budget the multi-start hands it: #234's two-zone solve, with
-# both solvers stubbed so only the hand-off is read.
-_f21_budgets, _f21_moved = [], []
+# The continuation refines the plain first start under the multi-start's budget
+# and keeps it beside the refined one (#3881): #234's solve, both solvers stubbed.
+_f21_budgets, _f21_moved, _f21_given = [], [], []
 
 
 def _f21_ms(objective, starts, bounds, *a, move_starts, **kw):
+    _f21_given.extend(np.asarray(s, dtype=float) for s in starts)
     _f21_moved.extend(move_starts([np.asarray(s, dtype=float) for s in starts], 7))
     return _Min234(np.asarray(starts[0], dtype=float))
 
@@ -72409,7 +72409,7 @@ R.check(
     _f21_budgets_two == [7] and len(_f21_moved) >= 4
     and np.allclose(_f21_moved[0], _clipped234)
     and np.allclose(_f21_moved[1], _bang234)
-    and np.all(_f21_moved[2] == -1.0) and not np.all(_f21_moved[3] == -1.0),
+    and np.all(_f21_moved[2] == -1.0) and np.array_equal(_f21_moved[3], _f21_given[2]),
     f"budgets {_f21_budgets_two}; moved "
     f"{[bool(np.all(c == -1.0)) for c in _f21_moved]}",
 )
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_space_only.move_starts.RETURN_DEL.61286074.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_space_only.move_starts.RETURN_DEL.61286074.json
deleted file mode 100644
index c8f689b655..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_space_only.move_starts.RETURN_DEL.61286074.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._optimize_space_only.move_starts RETURN_DEL 61286074",
-  "killed_by": "tests/features.py",
-  "old": "            return cands",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 6ff749d6c1d61a311308c2373fb47ae1d9ff4198: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/optimality.py b/tests/optimality.py
index 3515732249..2ca42875d6 100644
--- a/tests/optimality.py
+++ b/tests/optimality.py
@@ -758,6 +758,16 @@ def _cert_capture(o, pr, ot, wi, ra, so, st):
         cap["args"] = tuple(kw.get("args", a[0] if a else ()))
         cap["maxiter"] = kw.get("maxiter")
         cap["batch_objective"] = kw.get("batch_objective")
+        # The count is of the starts the multi-start SOLVES: a two-zone
+        # continuation adds its refined start beside the plain one (#3881).
+        cap["n_solved"] = len(cap["candidates"])
+        move = kw.get("move_starts")
+        if move is not None:
+            def counted(cands, maxiter):
+                out = move(cands, maxiter)
+                cap["n_solved"] = len(out)
+                return out
+            kw = dict(kw, move_starts=counted)
         return real_ms(objective, candidates, bounds, *a, **kw)
 
     def rec_restart(*a, **kw):
@@ -786,7 +796,7 @@ def _cert_capture(o, pr, ot, wi, ra, so, st):
             solar_radiation=so,
             start_time=_kb_start,
         ))
-    cap["n_cand"] = len(cap["candidates"])
+    cap["n_cand"] = cap["n_solved"]
     cap["n_restart"] = n_restart[0]
     cap["base_energy"] = base.get("energy", 0.0)
     cap["pmax"] = base.get("pmax", 0.0)
@@ -891,4 +901,56 @@ R.check("the warm start adds one candidate and refines it (refined == candidates
         f"warm refine count below the candidate count means the cut dropped a "
         f"candidate")
 
+R.section("the two-zone continuation ships no worse plan than the plain multi-start (#3881)")
+# The half-price continuation of `_optimize_space_only` refines the first
+# plain start. From a low buffer tank the half-price basin is the worse one,
+# and a refined start that replaced the plain one shipped a plan scoring above
+# the multi-start without it. That read 0.043 to 0.057 on the 750 L house from
+# a 35 C tank, on each of four OpenBLAS kernel classes. Kept beside the plain
+# start, the refined start can only add to the candidates, so the bound is 0
+# on every kernel. The sweep over seven tank starts per kernel class is
+# `dev/audit/harnesses/r11_carry_d0_continuation_sweep.py`.
+_cont_real_ms = _kb_mod._multi_start_minimize
+
+
+def _cont_solve(continuation):
+    """tests/features.py's R9-F2.1 storage house, two-zone, tank at 35 C."""
+    cfg = house(two_zone=True, dhw=False, buffer_tank_volume=750.0,
+                buffer_max_temperature=70.0, mixing_valve_mode="manual")
+    p = ThermalParameters.from_config(cfg)
+    p.dhw_enabled = False
+    o = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(
+        horizon_hours=24, time_step_minutes=15,
+        target_temp=cfg["target_temperature"],
+        min_temp=cfg["min_temperature"], max_temp=cfg["max_temperature"]))
+    t0 = datetime(2026, 1, 15)
+    ot, wi, ra, so = weather("winter_cold", t0)
+    st = ThermalState(
+        room_temperature=20.0, upper_floor_temperature=20.0,
+        lower_floor_temperature=20.0, slab_temperature=21.0,
+        buffer_tank_temperature=35.0, outdoor_temperature=float(ot[0]))
+    inputs = solve_inputs(
+        initial_state=st, prices=prices("winter_typical", t0),
+        outdoor_temps=ot, wind_speeds=wi, precipitation=ra,
+        solar_radiation=so, start_time=t0)
+    if continuation:
+        return float(o.optimize(inputs=inputs).objective_value)
+
+    def plain(objective, starts, bounds, *a, **kw):
+        # `move_starts` at its own default identity: the plain multi-start.
+        return _cont_real_ms(objective, starts, bounds, *a,
+                             **dict(kw, move_starts=lambda c, m: c))
+    with _kb_mock.patch.object(_kb_mod, "_multi_start_minimize", plain):
+        return float(o.optimize(inputs=inputs).objective_value)
+
+
+_cont_on, _cont_off = _cont_solve(True), _cont_solve(False)
+print(f"RESULT continuation_low_tank j_on={_cont_on:.6f} j_off={_cont_off:.6f} "
+      f"regression={_cont_on - _cont_off:+.6f}")
+R.check("from a 35 C tank the two-zone continuation ships no plan worse than "
+        "the same solve without it",
+        _cont_on <= _cont_off,
+        f"shipped {_cont_on:.6f} against {_cont_off:.6f} with the continuation "
+        f"removed: the refined start replaced the plain one")
+
 sys.exit(R.close("OPTIMALITY CHECKS"))

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
