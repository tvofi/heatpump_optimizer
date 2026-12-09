# Review packet #4174
head: 2e485eb0beb53e5c41194a1a00322229271b94c4
base: c9ec8f16b572d8ba983ef8753a3cfea38d0cf562

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=148010759677 success
arch-score / arch-score id=148086567464 success
budget-raise-gate / budget-raise-gate id=148086567534 success
cancel-superseded id=148086566686 success
codeql id=148086616752 skipped
codeql / Analyze (actions) id=148006186234 success
codeql / Analyze (javascript-typescript) id=148006186198 success
codeql / Analyze (python) id=148006186191 success
gate id=148086566600 success
governance id=148086567378 skipped
governance / env-matrix id=148006186273 success
governance / instrument-self-tests id=148006186229 success
governance / policy-docs id=148006186328 success
governance / record id=148006188930 skipped
governance / wave-script id=148006186252 success
hassfest id=148086567157 skipped
hassfest / hassfest id=148006186032 success
kernel-points id=148086619040 skipped
pr-contract id=148086567143 skipped
pr-contract / pr-contract id=148072074715 success
prelude id=148086614870 success
sweep-self id=148087697041 skipped
tests id=148086567552 skipped
tests / arch-instrument id=148020020152 success
tests / briefs id=148006186223 success
tests / browser id=148020020091 success
tests / ci-ratchet id=148070365264 skipped
tests / claims-autofix id=148052192280 skipped
tests / closure-scope id=148006186277 success
tests / closures id=148020020218 success
tests / closures-autofix id=148070365556 skipped
tests / coverage id=148020020153 success
tests / coverage-ratchet id=148065191428 success
tests / fast (3.14, 1/4) id=148020020109 success
tests / fast (3.14, 2/4) id=148020020267 success
tests / fast (3.14, 3/4) id=148020020222 success
tests / fast (3.14, 4/4) id=148020020191 success
tests / graders-head-copy id=148065191457 success
tests / lane-proofs id=148065191335 success
tests / mutation id=148006186241 success
tests / mutation-autofix id=148015180695 skipped
tests / mutation-pins id=148015179896 skipped
tests / nightly-ha id=148020022438 skipped
tests / nightly-status id=148006186208 failure
tests / replay id=148020022703 skipped
tests / typing id=148020020102 success
validate id=148086566788 skipped
validate / validate-hacs id=148006186131 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4174's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item 3f1c87a8: R11-D0-SOLVER-BASINS: R11-D0-SOLVER-BASINS resolved on origin/handoff/audit-r11-roster
NOTE body item 4692015b: R11-D0-SOLVER-BASINS: R11-D0-SOLVER-BASINS resolved on origin/handoff/audit-r11-roster
NOTE body item 476fc3b1: R11-D0-SOLVER-BASINS: R11-D0-SOLVER-BASINS resolved on origin/handoff/audit-r11-roster
NOTE body item 0865a7ec: dismissed:the reading is confirmed by the orchestrator's decision of 2026-12-09T00:40Z under mandate 6893738184 (five starts is main's set, not variant m)
CARRY-AUDIT: 4 finding item(s): 4 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tools/audit/seat/features_block.py --prelude 'from golden import make as _mk_golden, START as _G_START' "# --- #1 null control and directional shift at the solver"
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         python3 tests/closure.py select --diff c9ec8f16b572d8ba983ef8753a3cfea38d0cf562
             `tests/closure.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head

FIGURES: 6 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/harnesses/r11_dhw_seeds_sweep.py b/dev/audit/harnesses/r11_dhw_seeds_sweep.py
new file mode 100644
index 0000000000..64d192820d
--- /dev/null
+++ b/dev/audit/harnesses/r11_dhw_seeds_sweep.py
@@ -0,0 +1,143 @@
+#!/usr/bin/env python3
+"""R11-REINTAKE-dhw-seeds (D0-s1-01): the DHW path's space seed set, swept over every DHW cell of round 11's D0-s1.
+
+WHY IT EXISTS. ``HeatPumpOptimizer._solve_space`` anchors the DHW path's
+first space multi-start on the smooth price guess, where the space-only path
+anchors on the reference thermostat's demand. Every candidate seed set of
+PR #4174 (variants B, A, C, D, m-q) was measured with this sweep and none
+both closed the finder's cells and stayed inside main's five-start work, so
+main's set stands. A later change to that seed set runs it at its checkout
+and at its merge base and diffs the two.
+
+  cells    every cell of dev/audit/rounds/round11/D0/s1/cells.py whose arm
+           solves with hot water (dhw-6h, dhw-24h, dhw-48h, twozone-dhw-24h,
+           pinned-dhw-24h, wood-coil, coord_dhw, coord_all_features: 64 cells).
+           Per cell, one ROW line: ncand0, the candidates of the first
+           ``optimizer:_multi_start_minimize`` call; f0, that call's objective
+           at the x it returns; gap0, f0 less race.py's recorded best feasible
+           challenger for that call (out/<cell>.json, baseline 92d38ecb, equal
+           at main 0718b3c629 to every printed digit for the finder's cells);
+           obj, the shipped OptimizationResult.objective_value; cpu, the
+           process seconds of the cell's solve (provisional: shared box).
+  fixtures the golden fixtures env_drift.py names as moved, each solved by
+           tests/golden.py's capture: one OBJ line, the objective_value of
+           every optimize() call the capture makes.
+
+Count key: the shipped objective_value and the first call's objective at the
+x production returns, never an input attribute. Compare two runs with
+``cmp`` (prints per-cell deltas and the up/down/same counts; a delta under
+1e-6 counts as same).
+
+Run:   PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py cells [substring] > head.txt
+       PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py fixtures away_setback,horizon_48h
+       python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py cmp base.txt head.txt
+Null control: the same command at the merge base (git worktree), whose rows
+the head's are diffed against; a DHW-off cell is not in the sweep because
+the DHW-off path's starts are byte-identical (env_drift.py --all).
+Writes nothing.
+"""
+import os
+
+for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
+    os.environ.setdefault(_v, "1")
+
+import json
+import sys
+import time
+from pathlib import Path
+
+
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
+ROOT = repo_root(__file__)
+D0S1 = ROOT / "dev/audit/rounds/round11/D0/s1"
+DHW_ARMS = ("dhw-6h", "dhw-24h", "dhw-48h", "twozone-dhw-24h", "pinned-dhw-24h", "wood-coil",
+            "coord_dhw", "coord_all_features")
+
+
+def cells(flt: str) -> None:
+    sys.path[:0] = [str(D0S1)]
+    import cells as cellmod
+    import race
+
+    for cell in cellmod.cells():
+        if cell.split("/")[2] not in DHW_ARMS or flt not in cell:
+            continue
+        rec = json.loads((D0S1 / "out" / (cell.replace("/", "__") + ".json")).read_text())["calls"][0]
+        t = time.process_time()
+        cap, _, res = race.capture_cell(cell)
+        cpu = time.process_time() - t
+        call = cap.calls[0]
+        f0 = race.fval(call, call["x"])
+        gap = f0 - rec["f_best"] if "f_best" in rec else float("nan")
+        print(f"ROW {cell} ncand0={len(call['candidates'])} f0={f0:.6f} gap0={gap:.6f} "
+              f"obj={res.objective_value:.6f} cpu={cpu:.1f}", flush=True)
+
+
+def fixtures(names: str) -> None:
+    sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "custom_components")]
+    import golden
+    from heatpump_optimizer import optimizer as om
+
+    seen = []
+    orig = om.HeatPumpOptimizer.optimize
+
+    def rec(self, *a, **k):
+        r = orig(self, *a, **k)
+        seen.append(r)
+        return r
+
+    om.HeatPumpOptimizer.optimize = rec
+    for name in names.split(","):
+        seen.clear()
+        golden.capture(name, golden.SCENARIOS[name])
+        print(f"OBJ {name} " + " ".join(f"{r.objective_value:.6f}" for r in seen), flush=True)
+
+
+def load(path: str) -> dict[str, dict[str, str]]:
+    out = {}
+    for line in Path(path).read_text().splitlines():
+        if line.startswith("ROW "):
+            parts = line.split()
+            out[parts[1]] = dict(x.split("=", 1) for x in parts[2:])
+    return out
+
+
+def cmp(base: str, head: str) -> None:
+    a, b = load(base), load(head)
+    rows = [(k, float(a[k]["obj"]), float(b[k]["obj"]), float(a[k]["cpu"]), float(b[k]["cpu"]))
+            for k in a if k in b]
+    for k, o0, o1, _, _ in rows:
+        print(f"{k:55s} n {a[k]['ncand0']}->{b[k]['ncand0']} gap0 {float(a[k]['gap0']):+.4f}->"
+              f"{float(b[k]['gap0']):+.4f} obj {o0:.4f}->{o1:.4f} d={o1 - o0:+.4f}")
+    d = [o1 - o0 for _, o0, o1, _, _ in rows]
+    print(f"RESULT cells={len(d)} count")
+    print(f"RESULT obj_down={sum(x < -1e-6 for x in d)} count")
+    print(f"RESULT obj_up={sum(x > 1e-6 for x in d)} count")
+    print(f"RESULT obj_same={sum(abs(x) <= 1e-6 for x in d)} count")
+    print(f"RESULT sum_dobj={sum(d):+.4f} objective")
+    print(f"RESULT cpu_base={sum(r[3] for r in rows):.1f} s provisional")
+    print(f"RESULT cpu_head={sum(r[4] for r in rows):.1f} s provisional")
+
+
+if __name__ == "__main__":
+    mode = sys.argv[1] if len(sys.argv) > 1 else "cells"
+    if mode == "cells":
+        cells(sys.argv[2] if len(sys.argv) > 2 else "")
+    elif mode == "fixtures":
+        fixtures(sys.argv[2])
+    elif mode == "cmp":
+        cmp(sys.argv[2], sys.argv[3])
+    else:
+        sys.exit(f"unknown mode {mode}")
diff --git a/dev/programme/delivery/4174.md b/dev/programme/delivery/4174.md
new file mode 100644
index 0000000000..e7ce49a451
--- /dev/null
+++ b/dev/programme/delivery/4174.md
@@ -0,0 +1 @@
+- [#4174](https://github.com/tvofi/heatpump_optimizer/pull/4174) — **open**, Anchor DHW-path space solve seeds on thermostat demand (R11-REINTAKE-dhw-seeds)
diff --git a/tests/closures.json b/tests/closures.json
index e6229989f1..89277d1d05 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -6199,6 +6199,7 @@
    "dev/audit/harnesses/r11_cycle_p2_mutants.py",
    "dev/audit/harnesses/r11_dead_state_mutants.sh",
    "dev/audit/harnesses/r11_denominator_planted.py",
+   "dev/audit/harnesses/r11_dhw_seeds_sweep.py",
    "dev/audit/harnesses/r11_fabric_alpha_tie.py",
    "dev/audit/harnesses/r11_fast_shards_balance.py",
    "dev/audit/harnesses/r11_fast_shards_mutants.py",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
