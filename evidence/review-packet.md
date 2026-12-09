# Review packet #4180
head: e24e544f06c938cc146dcb6181ad993133678b47
base: c9ec8f16b572d8ba983ef8753a3cfea38d0cf562

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=147332125616 success
arch-score / arch-score id=147329704278 success
budget-raise-gate / budget-raise-gate id=147329704172 success
cancel-superseded id=147329106139 success
codeql / Analyze (actions) id=147329704308 success
codeql / Analyze (javascript-typescript) id=147329704401 success
codeql / Analyze (python) id=147329704424 success
gate id=147376042846 success
governance / env-matrix id=147329704234 success
governance / instrument-self-tests id=147329704033 success
governance / policy-docs id=147329704134 success
governance / record id=147329706834 skipped
governance / wave-script id=147329704000 success
hassfest / hassfest id=147329704048 success
kernel-points id=147329706473 skipped
pr-contract / pr-contract id=147374859982 success
prelude id=147329106709 success
sweep-self id=147376742742 success
tests / arch-instrument id=147331198240 success
tests / briefs id=147329705010 success
tests / browser id=147331198143 success
tests / ci-ratchet id=147374860770 skipped
tests / claims-autofix id=147365088385 skipped
tests / closure-scope id=147329704219 success
tests / closures id=147331198147 success
tests / closures-autofix id=147374860776 skipped
tests / coverage id=147331198113 success
tests / coverage-ratchet id=147357292856 success
tests / fast (3.14, 1/4) id=147331198213 success
tests / fast (3.14, 2/4) id=147331198248 success
tests / fast (3.14, 3/4) id=147331198218 success
tests / fast (3.14, 4/4) id=147331198288 success
tests / graders-head-copy id=147357292783 success
tests / lane-proofs id=147365086233 success
tests / mutation id=147329704254 success
tests / mutation-autofix id=147359577813 skipped
tests / mutation-pins id=147359578256 skipped
tests / nightly-ha id=147331200419 skipped
tests / nightly-status id=147329704220 failure
tests / replay id=147331198170 failure
tests / typing id=147331198207 success
validate / validate-hacs id=147329704084 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4180's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item 0af54cf3: R11-OUTSIDE-RUNS-RESIDUE: R11-OUTSIDE-RUNS-RESIDUE resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub:custom_components:tests:dev/audit/harnesses python3 dev/audit/harnesses/r11_outside_runs_residue.py matrix
             `dev/audit/harnesses/r11_outside_runs_residue.py` is in the tree at this head
  ok         bash tools/audit/seat/cloud-setup.sh --kernels <the block's checks>
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         python3 tests/closure.py select --diff 578ebe43c3
             `tests/closure.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=578ebe43c3 PYTHONPATH=tests/hastub tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         tests/optimality.py
             `tests/optimality.py` is in the tree at this head
  ok         tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         tests/env_drift.py --all
             `tests/env_drift.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/features_plan.py
             `tests/features_plan.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tools/pr/ci_predict.py --base 578ebe43c3
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 578ebe43c3
             `tools/audit/archscore/score.py` is in the tree at this head
  unverified git diff --quiet 578ebe43c3 HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt && echo IDENTICAL
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals

FIGURES: 15 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.CLAMP_DROP.bef3bfe7.json b/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.CLAMP_DROP.bef3bfe7.json
deleted file mode 100644
index 714224c3d1..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.CLAMP_DROP.bef3bfe7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_best_runs CLAMP_DROP bef3bfe7",
-  "killed_by": "tests/features.py",
-  "old": "    return min((float(scores[order[0]]), *scoped[order[0]]), resolved, key=lambda c: c[0])",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return ((float(scores[order[0]]), *scoped[order[0]]))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.bef3bfe7.json b/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.f2fbea89.json
similarity index 57%
rename from tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.bef3bfe7.json
rename to tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.f2fbea89.json
index 7b6b14d63e..24387559c7 100644
--- a/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.bef3bfe7.json
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.f2fbea89.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_best_runs RETURN_DEL bef3bfe7",
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_best_runs RETURN_DEL f2fbea89",
   "killed_by": "tests/features.py",
-  "old": "    return min((float(scores[order[0]]), *scoped[order[0]]), resolved, key=lambda c: c[0])",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=13."
+  "old": "    return min([(float(scores[order[0]]), *scoped[order[0]]), *([resolved] if resolved else [])], key=lambda c: c[0])",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=20."
 }
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.CMP_BOUND.5e488e2b.json b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.CMP_BOUND.5e488e2b.json
new file mode 100644
index 0000000000..dc0974f0ed
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.CMP_BOUND.5e488e2b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_resolved_runs CMP_BOUND 5e488e2b",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if not any(b[0] < b[1] for b in box):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not any(b[0] <= b[1] for b in box):`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.5e488e2b.json b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.5e488e2b.json
new file mode 100644
index 0000000000..31fa6cce85
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.5e488e2b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_resolved_runs GUARD_OFF 5e488e2b",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if not any(b[0] < b[1] for b in box):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.abdf31c6.json b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.abdf31c6.json
new file mode 100644
index 0000000000..f573f56e99
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.abdf31c6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_resolved_runs GUARD_OFF abdf31c6",
+  "killed_by": "tests/features.py",
+  "old": "    if not found:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index 54ab12eff9..80eec86841 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -651,19 +651,24 @@ def _stage_box(
 def _resolved_runs(
     opt: HeatPumpOptimizer, dhw: np.ndarray | None, maxiter: int,
     scoped: list[tuple[np.ndarray, _Scope]],
-) -> tuple[float, np.ndarray, _Scope]:
+) -> tuple[float, np.ndarray, _Scope] | None:
     """The best of one L-BFGS-B run per plan, each inside its own runs
     (:func:`_run_bounds`) and scope, polished once: its score, the plan and
-    the scope it was scored in."""
+    the scope it was scored in; a run's memo serves its polish. A plan whose
+    runs fix every level is scored already: ``None`` when no plan has another."""
     floor, args = runs.floor_kw(opt.model.params.min_electrical_power), () if dhw is None else (dhw,)
     found = []
     for plan, scope in scoped:
         lo, hi, _, _ = _stage_box(opt, scope[0], dhw)
-        box = _run_bounds(plan, lo, hi, floor)
-        run = _lbfgsb_run(scope[1], scope[2], plan, box, args, maxiter)
-        found.append((float(scope[1](np.asarray(run.x, dtype=float), *args)), run, box, scope))
-    _, run, box, scope = min(found, key=lambda c: c[0])
-    x = np.asarray(_lbfgsb_restart(run, scope[1], box, args, maxiter, scope[2]).x, dtype=float)
+        box, memo = _run_bounds(plan, lo, hi, floor), dict[bytes, Any]()
+        if not any(b[0] < b[1] for b in box):
+            continue
+        run = _lbfgsb_run(scope[1], scope[2], plan, box, args, maxiter, memo)
+        found.append((float(scope[1](np.asarray(run.x, dtype=float), *args)), run, box, scope, memo))
+    if not found:
+        return None
+    _, run, box, scope, memo = min(found, key=lambda c: c[0])
+    x = np.asarray(_lbfgsb_restart(run, scope[1], box, args, maxiter, scope[2], memo).x, dtype=float)
     return float(scope[1](x, *args)), x, scope
 
 
@@ -695,7 +700,7 @@ def _best_runs(
         scores = np.array([float(sc[1](x, *args)) for x, sc in scoped])
     order = np.argsort(scores, kind="stable")
     resolved = _resolved_runs(opt, dhw, maxiter, [scoped[i] for i in order[:_RESOLVED_CANDIDATES]])
-    return min((float(scores[order[0]]), *scoped[order[0]]), resolved, key=lambda c: c[0])
+    return min([(float(scores[order[0]]), *scoped[order[0]]), *([resolved] if resolved else [])], key=lambda c: c[0])
 
 
 def _commit_runs(
@@ -1657,26 +1662,18 @@ def _lbfgsb_run(
     polishes, and the two runs that move a start (the relaxed duty-cycle
     candidate and the two-zone continuation) -- so every one takes its value
     and gradient from the same batch, with the same stop and the same
-    finite-difference step. ``memo`` is a ``_multi_start_minimize`` call's
-    shared evaluation memo (``_memoized_value_and_gradient``); ``None`` for
-    a run that moves a start, whose objective is not the call's.
-
-    The batched jac (#97, widened by D9-01) serves NON-UNIFORM bounds, which
-    is where the cost actually is: DHW is on by default, and any DHW block or
-    per-step power cap pins the space bounds unevenly, so the old
-    uniform-bounds-only gate left 38 of 39 DHW-enabled golden scenarios on
-    the scalar scipy-FD path (winter_two_zone_dhw: 941,472 simulate_step per
-    solve, x40). ``_batch_fd_gradient`` replicates scipy's own 2-point
-    ``approx_derivative`` (abs_step=eps, the exact settings L-BFGS-B passes)
-    PER VARIABLE, including the one-sided bounds rule and the zero-step
-    fallback, so where it serves a solve the iterate path does not move:
-    asserted per-variable by tests/features.py::_grad_parity (uniform, capped
-    and DHW-pinned-headroom bounds) and raced end-to-end by
-    tests/optimality.py on DHW-enabled solves. A FIXED variable (lb == ub)
-    is served too, since D9-01: it gets an exact 0.0 rather than scipy's 0/0
-    NaN, which is the only entry that ever differs and the only one whose
-    value the bounds already decide. The CI drift gate on Linux is the final
-    arbiter.
+    finite-difference step. ``memo`` (``_memoized_value_and_gradient``) is one
+    ``_multi_start_minimize`` call's, or one re-solve's shared with its polish;
+    ``None`` for a run that moves a start, whose objective is not the call's.
+
+    The batched jac (#97, widened by D9-01) serves non-uniform bounds
+    (``_bounds_supported_by_batch``): ``_batch_fd_gradient`` replicates
+    scipy's own 2-point ``approx_derivative`` (abs_step=eps, the settings
+    L-BFGS-B passes) per variable, the one-sided bounds rule and the
+    zero-step fallback included, so the iterate path does not move (pinned
+    per variable by tests/features.py::_grad_parity). A fixed variable
+    (lb == ub) gets an exact 0.0 rather than scipy's 0/0 NaN, the only entry
+    that ever differs and one whose value the bounds already decide.
 
     scipy calls the gradient at every trial point, so a supplied jac removes
     96/97 of ALL evaluations, not just of the gradient's own, and the value
@@ -1717,8 +1714,9 @@ def _memoized_value_and_gradient(
 ) -> Callable[..., Any]:
     """The fused L-BFGS-B ``fun``, its answers remembered in ``memo`` if given.
 
-    Serves one ``_multi_start_minimize`` call, where the batched objective,
-    the bounds and ``fd_eps`` are fixed and the objective is pure in ``x``:
+    Serves one ``_multi_start_minimize`` call or ``_resolved_runs`` re-solve
+    and its polish, where the batched objective, the bounds and ``fd_eps``
+    are fixed and the objective is pure in ``x``:
     candidates that share a basin walk L-BFGS-B to points an earlier
     start or polish already evaluated bit-for-bit -- measured on the #1935
     replay's solver, ~4 % of a solve's fused evaluations are exact repeats
diff --git a/dev/audit/harnesses/r11_outside_runs_residue.py b/dev/audit/harnesses/r11_outside_runs_residue.py
new file mode 100644
index 0000000000..61cf0f7940
--- /dev/null
+++ b/dev/audit/harnesses/r11_outside_runs_residue.py
@@ -0,0 +1,215 @@
+"""R11-OUTSIDE-RUNS-RESIDUE: the commit stage's re-solves, and the off-time headroom cut.
+
+    OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub:custom_components:tests:dev/audit/harnesses \\
+        python3 dev/audit/harnesses/r11_outside_runs_residue.py matrix|parts|headroom
+
+Synthetic throughout; no private data. The houses are
+``r11_honest_starts_runs.py``'s (``_switch_solve`` with hot water,
+``_grid_solve`` without), so the cells are the ones that harness's ``stage``
+mode already reads.
+
+``matrix``: the D12 combination matrix the commit stage reaches, one solve
+per cell. Axes: the compressor (duty-cycle unclamped at a 1.5 kW floor,
+modulating clamped at 1.5 kW, fixed-speed clamped at 5.5 kW), hot water
+(on with the contributor's duty-switch pair, a certain stop from hot water to
+heating with 501 s off; on with no pair; off, buffered space only), the start
+price (0.3, and 0: the null, where the duty-cycle install never enters the
+stage), two price phases. Per cell: the sha1 of the shipped space and
+hot-water arrays and the objective's repr, the process CPU of
+``optimizer._resolved_runs``, the L-BFGS-B runs it starts, and the batch
+evaluations it makes at a point the same box already valued. Runs on any tree
+with ``_resolved_runs``; read the sha1 column against the merge base's.
+Exits 1 when an unpriced duty-cycle cell enters the stage.
+
+``parts``: inside ``_resolved_runs`` on the ``matrix`` cells, every
+candidate re-solved and the winner polished with no memo (the merge base's
+form, 578ebe43c3), step by step beside the tree's own call: CPU of the first
+and second candidate's runs and of the polish, which candidate wins and by
+how much, and how often the polish gains. What each cut that changes the
+shipped plan (one candidate, no polish) would save and lose.
+
+``headroom``: the ``median_off_s`` headroom cut after a duty change, end to
+end from the learner. A ``DutySwitchLearner`` whose hot-water-to-heating
+direction is latched with off times 480, 501 and 520 s publishes its pairs
+into ``OptimizationConfig``; ``optimizer._stop_availability`` and
+``duty_legs.space_headroom`` then bound a duty-cycle install's heating in the
+step after a hot-water block. Null control: the same learner with no off time
+recorded charges nothing (``None``), and the bound is ``p_max - dhw``. Exits 1
+when the charged step's bound is not ``avail * p_max - dhw`` or the null cuts.
+"""
+from __future__ import annotations
+
+import hashlib
+import sys
+import time
+
+import numpy as np
+
+import heatpump_optimizer.optimizer as om
+from heatpump_optimizer import duty_legs, duty_switch, runs
+from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
+
+import r11_honest_starts_runs as H
+
+COMPRESSORS = (("duty-cycle", False, 1.5), ("modulating clamped", True, 1.5), ("fixed-speed", True, 5.5))
+HOT_WATER = ("pair", "no pair", "off")
+PRICES = (0.3, 0.0)
+PHASES = (30, 60)
+
+
+def _cells():
+    for name, clamp, p_min in COMPRESSORS:
+        for water in HOT_WATER:
+            for price in PRICES:
+                for phase in PHASES:
+                    if water == "off":
+                        solve = (lambda c=clamp, p=p_min, pr=price:
+                                 H._grid_solve(pr, c, p, 1.0, 2.0))
+                    else:
+                        pair = H.PAIR if water == "pair" else (0.0, 0.0)
+                        solve = (lambda c=clamp, p=p_min, pr=price, ph=phase, pp=pair:
+                                 H._switch_solve(c, p, pp, "both", ph, 2.0, cost=pr))
+                    yield f"{name:18s} water {water:7s} price {price} phase {phase}", solve
+                    if water == "off":
+                        break
+
+
+def _shipped(result) -> str:
+    if isinstance(result, tuple):
+        space, dhw, value = result[3], result[4], result[0]
+    else:
+        space, dhw, value = result.power_schedule, result.dhw_power_schedule, result.objective_value
+    digest = hashlib.sha1()
+    for arr in (space, dhw):
+        digest.update(np.asarray(arr if arr is not None else [], dtype=float).tobytes())
+    digest.update(repr(float(value)).encode())
+    return digest.hexdigest()[:12]
+
+
+def matrix() -> int:
+    kept_rr, kept_run = om._resolved_runs, om._lbfgsb_run
+    acc = {"s": 0.0, "runs": 0, "calls": 0, "repeats": 0}
+    inside = [False]
+
+    def run(objective, batch, x0, bounds, args, maxiter, memo=None):
+        if not inside[0] or batch is None:
+            return kept_run(objective, batch, x0, bounds, args, maxiter, memo)
+        acc["runs"] += 1
+        key = tuple(bounds)
+        seen = acc.setdefault(key, set())
+
+        def counted(rows, *a):
+            point = np.asarray(rows, dtype=float)[0].tobytes()
+            acc["repeats"] += point in seen
+            seen.add(point)
+            return batch(rows, *a)
+
+        return kept_run(objective, counted, x0, bounds, args, maxiter, memo)
+
+    def rr(*args):
+        inside[0] = True
+        t = time.process_time()
+        try:
+            return kept_rr(*args)
+        finally:
+            acc["s"] += time.process_time() - t
+            acc["calls"] += 1
+            inside[0] = False
+
+    om._resolved_runs, om._lbfgsb_run = rr, run
+    bad, total = 0, 0.0
+    try:
+        for label, solve in _cells():
+            acc.clear()
+            acc.update({"s": 0.0, "runs": 0, "calls": 0, "repeats": 0})
+            t = time.process_time()
+            result = solve()
+            seconds = time.process_time() - t
+            total += acc["s"]
+            print(f"{label}: shipped {_shipped(result)} stage_calls {acc['calls']} runs {acc['runs']}"
+                  f" repeated_points {acc['repeats']} resolved_s {acc['s']:.2f} solve_s {seconds:.2f}")
+            bad += "duty-cycle" in label and "price 0.0" in label and acc["calls"] > 0
+    finally:
+        om._resolved_runs, om._lbfgsb_run = kept_rr, kept_run
+    print(f"resolved_s total {total:.2f}; unpriced duty-cycle cells that entered the stage {bad}")
+    return 1 if bad else 0
+
+
+def parts() -> int:
+    kept_rr = om._resolved_runs
+    st = {"cand_s": [0.0, 0.0], "pol_s": 0.0, "win": [0, 0], "gains": [], "pol": []}
+
+    def rr(opt, dhw, maxiter, scoped):
+        floor, args = runs.floor_kw(opt.model.params.min_electrical_power), () if dhw is None else (dhw,)
+        found = []
+        for i, (plan, scope) in enumerate(scoped):
+            lo, hi, _, _ = om._stage_box(opt, scope[0], dhw)
+            box = om._run_bounds(plan, lo, hi, floor)
+            t = time.process_time()
+            run = om._lbfgsb_run(scope[1], scope[2], plan, box, args, maxiter)
+            st["cand_s"][i] += time.process_time() - t
+            found.append((float(scope[1](np.asarray(run.x, dtype=float), *args)), run, box, scope))
+        if len(found) == 2:
+            st["win"][int(found[1][0] < found[0][0])] += 1
+            if found[1][0] < found[0][0]:
+                st["gains"].append(found[0][0] - found[1][0])
+        s0, run, box, scope = min(found, key=lambda c: c[0])
+        t = time.process_time()
+        x = np.asarray(om._lbfgsb_restart(run, scope[1], box, args, maxiter, scope[2]).x, dtype=float)
+        st["pol_s"] += time.process_time() - t
+        st["pol"].append(s0 - float(scope[1](x, *args)))
+        return kept_rr(opt, dhw, maxiter, scoped)
+
+    om._resolved_runs = rr
+    try:
+        for _, solve in _cells():
+            solve()
+    finally:
+        om._resolved_runs = kept_rr
+    pol = np.array(st["pol"])
+    print(f"first candidate run_s {st['cand_s'][0]:.2f}, second {st['cand_s'][1]:.2f}, polish_s {st['pol_s']:.2f}")
+    print(f"second candidate wins {st['win'][1]} of {sum(st['win'])} two-candidate calls,"
+          f" by {sorted(round(g, 4) for g in st['gains'])}")
+    print(f"polish gains in {(pol > 0).sum()} of {pol.size} calls, max {pol.max() if pol.size else 0:.4g}")
+    return 0
+
+
+def _learner(off_s: list[float]) -> duty_switch.DutySwitchLearner:
+    learner = duty_switch.DutySwitchLearner()
+    d = learner.directions[duty_switch.DIRECTIONS[0]]
+    d.k, d.kept_w, d.usable, d.off_s = 6.0, 0.0, True, list(off_s)
+    return learner
+
+
+def headroom() -> int:
+    params = ThermalParameters()
+    params.min_electrical_power, params.max_electrical_power, params.dhw_enabled = 1.5, 5.5, True
+    space = np.array([2.0, 2.0, 0.0, 3.0, 3.0, 3.0, 2.0, 2.0])
+    dhw = np.array([0.0, 0.0, 0.0, 4.0, 0.0, 0.0, 0.0, 0.0])
+    bad = 0
+    for label, offs in (("off times 480/501/520 s", [480.0, 501.0, 520.0]), ("null: no off time", [])):
+        learner = _learner(offs)
+        cfg = om.OptimizationConfig(clamp_planned_levels=False, cycling_cost=0.3)
+        for key, value in learner.config_fields().items():
+            setattr(cfg, key, value)
+        opt = om.HeatPumpOptimizer(ThermalModel(params), cfg)
+        avail = om._stop_availability(opt, space, dhw, 5.5)
+        bound = duty_legs.space_headroom(5.5, dhw, avail, None)
+        pairs = learner.planner_pairs()
+        print(f"{label}: planner pairs {pairs}, availability"
+              f" {None if avail is None else np.round(avail, 4).tolist()}, bound {np.round(bound, 4).tolist()}")
+        if offs:
+            lost = duty_legs.lost_share(pairs[0], pairs[1])
+            charged = avail is not None and np.flatnonzero(avail < 1.0).tolist() == [4]
+            bad += not (charged and np.isclose(bound[4], (1.0 - lost) * 5.5 - dhw[4]))
+            print(f"  lost share p x median off / 900 s = {lost:.4f}; charged steps"
+                  f" {[] if avail is None else np.flatnonzero(avail < 1.0).tolist()}")
+        else:
+            bad += not (avail is None and np.array_equal(bound, np.maximum(0.0, 5.5 - dhw)))
+    print(f"cells off their rule {bad}")
+    return 1 if bad else 0
+
+
+if __name__ == "__main__":
+    mode = sys.argv[1] if len(sys.argv) > 1 else ""
+    sys.exit({"matrix": matrix, "parts": parts, "headroom": headroom}.get(mode, lambda: print(__doc__) or 2)())
diff --git a/dev/programme/delivery/4180.md b/dev/programme/delivery/4180.md
new file mode 100644
index 0000000000..f562e6965e
--- /dev/null
+++ b/dev/programme/delivery/4180.md
@@ -0,0 +1 @@
+- [#4180](https://github.com/tvofi/heatpump_optimizer/pull/4180) — **open**, R11-OUTSIDE-RUNS-RESIDUE: a cheaper runs commit stage, and the carries it leaves (R11-OUTSIDE-RUNS-RESIDUE)
diff --git a/tests/closures.json b/tests/closures.json
index e6229989f1..c29cb598b5 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -6218,6 +6218,7 @@
    "dev/audit/harnesses/r11_money_currency_precedence.py",
    "dev/audit/harnesses/r11_outside_3849_unlatched_price.py",
    "dev/audit/harnesses/r11_outside_hybrid_source.py",
+   "dev/audit/harnesses/r11_outside_runs_residue.py",
    "dev/audit/harnesses/r11_owner_cooling_autoreturn_mutants.py",
    "dev/audit/harnesses/r11_owner_criteria.py",
    "dev/audit/harnesses/r11_owner_fault_hold_mutants.py",
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 4f6d0b89b5..bf8d5d1738 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -3904,4 +3904,112 @@ R.check(
     f"{_mb_ceil}",
 )
 
+
+R.section("R11-OUTSIDE-RUNS-RESIDUE: the commit stage re-solves only what can move, and revalues nothing")
+# ``_resolved_runs`` driven directly on a three-step box with a quadratic
+# objective, the batch twin counting the points it values (row 0 of each
+# batch is the point itself, ``_fd_rows``). A candidate whose runs box fixes
+# every level (a fixed-speed install: floor and ceiling one level) has nothing
+# to re-solve; the winner's polish starts where its run stopped, a point that
+# run already valued.
+_orr_target = np.array([2.5, 0.0, 4.0])
+
+
+def _orr_scope(valued):
+    def objective(x, *_a):
+        return float(np.sum((np.asarray(x, float) - _orr_target) ** 2))
+
+    def batch(rows, *_a):
+        rows = np.asarray(rows, float)
+        valued.append(rows[0].tobytes())
+        return np.sum((rows - _orr_target) ** 2, axis=1)
+
+    return [(0.0, 5.0)] * 3, objective, batch, None
+
+
+def _orr_resolve(p_min, p_max, plans):
+    params = _dsp_om.ThermalParameters()
+    params.min_electrical_power, params.max_electrical_power = p_min, p_max
+    opt = _DspOpt(_dsp_om.ThermalModel(params), _DspCfg(clamp_planned_levels=True, cycling_cost=0.3))
+    valued, runs_on = [], []
+    real_run = _dsp_om._lbfgsb_run
+
+    def run(*args, **kwargs):
+        runs_on.append([tuple(b) for b in args[3]])
+        return real_run(*args, **kwargs)
+
+    _dsp_om._lbfgsb_run = run
+    try:
+        out = _dsp_om._resolved_runs(opt, None, 300, [(np.array(x, float), _orr_scope(valued)) for x in plans])
+    finally:
+        _dsp_om._lbfgsb_run = real_run
+    return out, valued, runs_on
+
+
+_orr_fixed, _orr_fixed_valued, _orr_fixed_runs = _orr_resolve(5.0, 5.0, [[5.0, 0.0, 5.0], [0.0, 0.0, 5.0]])
+R.check(
+    "a candidate whose runs box fixes every level is not re-solved: on a fixed-speed "
+    "install's two candidates no L-BFGS-B run starts and the stage has nothing to add (None)",
+    _orr_fixed is None and not _orr_fixed_runs and not _orr_fixed_valued,
+    f"result {_orr_fixed}, runs {_orr_fixed_runs}, points valued {len(_orr_fixed_valued)}",
+)
+_orr_mixed, _orr_mixed_valued, _orr_mixed_runs = _orr_resolve(1.0, 5.0, [[2.0, 0.0, 3.0], [1.0, 0.0, 0.0]])
+_orr_repeats = len(_orr_mixed_valued) - len(set(_orr_mixed_valued))
+R.check(
+    "a modulating install's candidates are each re-solved once, inside their own runs box, "
+    "and the winner's polish values no point its run already valued",
+    len(_orr_mixed_runs) == 3 and _orr_mixed_runs[0] == _orr_mixed_runs[2] and _orr_repeats == 0
+    and _orr_mixed is not None and np.allclose(_orr_mixed[1], [2.5, 0.0, 4.0], atol=1e-4),
+    f"runs {len(_orr_mixed_runs)} boxes {_orr_mixed_runs}, repeated points {_orr_repeats}, "
+    f"result {None if _orr_mixed is None else _orr_mixed[1].round(6).tolist()}",
+)
+
+# The stage that reads it: an engaged fixed-speed solve, 5.5 kW floor and
+# ceiling, start price 0.3, no hot water. Each relaxed plan is committed
+# through ``_best_runs``. It ships its lowest-scoring candidate when the
+# re-solve has nothing to add, and never falls back to the projection on that None.
+_orr_real_best, _orr_real_rr = _dsp_om._best_runs, _dsp_om._resolved_runs
+_orr_best_calls, _orr_rr_none = [], []
+
+
+def _orr_best(*args):
+    try:
+        out = _orr_real_best(*args)
+    except Exception as err:  # noqa: BLE001 - recorded: the check reads it
+        _orr_best_calls.append(repr(err))
+        raise
+    _orr_best_calls.append("ok")
+    return out
+
+
+def _orr_rr(*args):
+    out = _orr_real_rr(*args)
+    _orr_rr_none.append(out is None)
+    return out
+
+
+_orr_params = _dsp_om.ThermalParameters()
+_orr_params.min_electrical_power = _orr_params.max_electrical_power = 5.5
+_orr_params.dhw_enabled, _orr_params.buffer_tank_volume, _orr_params.mixing_valve_mode = False, 750.0, "none"
+_orr_steps = np.arange(96)
+_orr_out = 2.0 + 3.0 * np.sin(2 * np.pi * (_orr_steps - 50) / 96.0)
+_dsp_om._best_runs, _dsp_om._resolved_runs = _orr_best, _orr_rr
+try:
+    _DspOpt(_dsp_om.ThermalModel(_orr_params), _DspCfg(clamp_planned_levels=True, cycling_cost=0.3)).optimize(inputs=solve_inputs(
+        initial_state=_dsp_om.ThermalState(
+            room_temperature=20.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5,
+            slab_temperature=21.0, outdoor_temperature=float(_orr_out[0]), buffer_tank_temperature=30.0,
+            dhw_temperature=50.0),
+        prices=1.3 + 0.9 * np.sin(2 * np.pi * (_orr_steps - 30) / 96.0), outdoor_temps=_orr_out,
+        start_time=datetime(2026, 1, 10, tzinfo=UTC)))
+finally:
+    _dsp_om._best_runs, _dsp_om._resolved_runs = _orr_real_best, _orr_real_rr
+R.check(
+    "an engaged fixed-speed solve commits through the stage with nothing to re-solve: every "
+    "_best_runs call returns, and on each the re-solve had no level to move (None)",
+    bool(_orr_best_calls) and set(_orr_best_calls) == {"ok"}
+    and all(_orr_rr_none) and len(_orr_rr_none) == len(_orr_best_calls),
+    f"_best_runs {_orr_best_calls}, re-solve None {_orr_rr_none}",
+)
+
 sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.CLAMP_DROP.bef3bfe7.json b/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.CLAMP_DROP.bef3bfe7.json
deleted file mode 100644
index 714224c3d1..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.CLAMP_DROP.bef3bfe7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_best_runs CLAMP_DROP bef3bfe7",
-  "killed_by": "tests/features.py",
-  "old": "    return min((float(scores[order[0]]), *scoped[order[0]]), resolved, key=lambda c: c[0])",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return ((float(scores[order[0]]), *scoped[order[0]]))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.bef3bfe7.json b/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.f2fbea89.json
similarity index 57%
rename from tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.bef3bfe7.json
rename to tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.f2fbea89.json
index 7b6b14d63e..24387559c7 100644
--- a/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.bef3bfe7.json
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.f2fbea89.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_best_runs RETURN_DEL bef3bfe7",
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_best_runs RETURN_DEL f2fbea89",
   "killed_by": "tests/features.py",
-  "old": "    return min((float(scores[order[0]]), *scoped[order[0]]), resolved, key=lambda c: c[0])",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=13."
+  "old": "    return min([(float(scores[order[0]]), *scoped[order[0]]), *([resolved] if resolved else [])], key=lambda c: c[0])",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=20."
 }
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.CMP_BOUND.5e488e2b.json b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.CMP_BOUND.5e488e2b.json
new file mode 100644
index 0000000000..dc0974f0ed
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.CMP_BOUND.5e488e2b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_resolved_runs CMP_BOUND 5e488e2b",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if not any(b[0] < b[1] for b in box):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not any(b[0] <= b[1] for b in box):`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.5e488e2b.json b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.5e488e2b.json
new file mode 100644
index 0000000000..31fa6cce85
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.5e488e2b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_resolved_runs GUARD_OFF 5e488e2b",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if not any(b[0] < b[1] for b in box):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.abdf31c6.json b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.abdf31c6.json
new file mode 100644
index 0000000000..f573f56e99
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.abdf31c6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_resolved_runs GUARD_OFF abdf31c6",
+  "killed_by": "tests/features.py",
+  "old": "    if not found:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index ed0b1295cf..4f2be6c280 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -16,9 +16,9 @@
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21483,
+ "module_excess_loc": 21481,
  "name_kept_members": 38,
- "recorded_at": "0dca3ae40a2b4215429fef610fdf3c5f73770c04",
+ "recorded_at": "578ebe43c3ae3fdf1151e2404b1c6bec9457598f",
  "seam_cut_total": 414,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
