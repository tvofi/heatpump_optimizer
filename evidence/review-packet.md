# Review packet #4005
head: 289c00fd6a285543daf82182ec99775b2f8a5036
base: c33242b84f18e070b31d58c3ab186a383c8d1e96

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143247150263 success
arch-score / arch-score id=143247049399 success
arm id=143246633402 skipped
budget-raise-gate / budget-raise-gate id=143247049469 success
cancel-superseded id=143246600201 success
codeql id=143247036585 skipped
codeql / Analyze (actions) id=143247049251 success
codeql / Analyze (javascript-typescript) id=143247049260 success
codeql / Analyze (python) id=143247049325 success
gate id=143247988298 failure
governance id=143247037250 skipped
governance / env-matrix id=143247049386 in_progress
governance / instrument-self-tests id=143247049428 in_progress
governance / policy-docs id=143247049401 in_progress
governance / record id=143247051193 skipped
governance / wave-script id=143247049478 success
hassfest id=143247036793 skipped
hassfest / hassfest id=143247049163 success
kernel-points id=143247050761 skipped
pr-contract id=143247989959 skipped
prelude id=143246599864 success
sweep-self id=143248424089 skipped
tests id=143247037881 skipped
tests / arch-instrument id=143247579537 success
tests / briefs id=143247049477 success
tests / browser id=143247579419 success
tests / closure-scope id=143247049331 success
tests / closures id=143247579402 in_progress
tests / coverage id=143247579384 in_progress
tests / fast (3.14, 1/3) id=143247579474 in_progress
tests / fast (3.14, 2/3) id=143247579478 in_progress
tests / fast (3.14, 3/3) id=143247579465 success
tests / mutation id=143247049375 success
tests / mutation-autofix id=143247543177 skipped
tests / mutation-pins id=143247541899 skipped
tests / nightly-ha id=143247581129 skipped
tests / nightly-status id=143247049583 failure
tests / replay id=143247581289 skipped
tests / typing id=143247579447 success
validate id=143247037544 skipped
validate / validate-hacs id=143247049226 success

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 143247049428: in_progress has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
required-wait: required context `gate` reads concluded failure at 289c00fd6a285543daf82182ec99775b2f8a5036 in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D7/s1/m7_layer_edges.py
             `dev/audit/rounds/round11/D7/s1/m7_layer_edges.py` is in the tree at this head
  unverified python3 -c "import sys; sys.path.insert(0,'tools/audit'); from archscore import vector; from pathlib import Path; print(vector.measure(Path('.'), None)['layer_violations'])"
             python3 runs an inline script rather than a file
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D
             `tests/closure.py` is in the tree at this head
  ok         tests/ci_ratchet.py --self-test
             `tests/ci_ratchet.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head

FIGURES: 4 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4005.md b/dev/programme/delivery/4005.md
new file mode 100644
index 0000000000..9327fa0dfb
--- /dev/null
+++ b/dev/programme/delivery/4005.md
@@ -0,0 +1 @@
+- [#4005](https://github.com/tvofi/heatpump_optimizer/pull/4005) — **open**, R11-SEAM-inputs-freshness part 2: cap layer_violations at the two carriers ADR-002 keeps (R11-SEAM-inputs-freshness)
diff --git a/tests/ci_budgets.json b/tests/ci_budgets.json
index 8425c49254..41719eb6a3 100644
--- a/tests/ci_budgets.json
+++ b/tests/ci_budgets.json
@@ -13,7 +13,7 @@
  "archscore.family_splits": 0,
  "archscore.hub_solve_writes": 16,
  "archscore.import_cycle_modules": 0,
- "archscore.layer_violations": 22,
+ "archscore.layer_violations": 2,
  "archscore.literal_clone_copies": 123,
  "archscore.params_over_10": 12,
  "archscore.private_cross_module": 17,
@@ -25,8 +25,8 @@
  "archscore.untyped_payload_keys": 0,
  "archscore.unused_boundary_imports": 0,
  "critical_path_minutes": 23.574,
- "reason": "script_runs_per_push 58 -> 60 and script_runs_full_case_pr 70 -> 72 (R11-OWNER-FAULT-TEXT, merged over origin/main 46626b09, which recorded 56 -> 58 and 68 -> 70 for tests/features_plan.py): tests/features_surface.py, a seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (36+22 -> 37+23); no other row re-recorded. Previous reason: script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
- "recorded_at": "96d8a05b21594b9df107588a80b46a9d245c0e17",
+ "reason": "archscore.layer_violations 22 -> 2 (R11-SEAM-inputs-freshness p2, issue 3789, D7-s1-06): the value tools/audit/archscore's vector.measure derives at 42d4b33cf3, where ADR-002 part 2 (#3930) left inputs.py with no Home Assistant import and dev/audit/rounds/round11/D7/s1/m7_layer_edges.py prints only the two carriers ADR-002 keeps, setpoint_check and snapshots. At 22 a function-scope homeassistant import planted in inputs.py (6 violations, the pre-#3930 count) graded ok; at 2 it grows. No other row re-recorded. Previous reason: script_runs_per_push 58 -> 60 and script_runs_full_case_pr 70 -> 72 (R11-OWNER-FAULT-TEXT, merged over origin/main 46626b09, which recorded 56 -> 58 and 68 -> 70 for tests/features_plan.py): tests/features_surface.py, a seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (36+22 -> 37+23); no other row re-recorded. Previous reason: script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
+ "recorded_at": "42d4b33cf33334bf79fdf5f6e1486221d948430e",
  "script_runs_full_case_pr": 72,
  "script_runs_per_push": 60
 }
diff --git a/tests/doc_claims.py b/tests/doc_claims.py
index 1a25812ac3..0057893436 100644
--- a/tests/doc_claims.py
+++ b/tests/doc_claims.py
@@ -5401,10 +5401,11 @@ _HA_FREE_SUBJECT = {"config_flow": "device_prefill"}
 #: ADR-002 (round 11, D7-s1-06): a module that imports no Home Assistant
 #: itself imports without it, through its whole closure. Part 3 keeps two that
 #: reach it through glue imported at module level: setpoint_check (issues) and
-#: snapshots (store). Part 2's four ride on inputs.py's function-scope clock
-#: import, which an import does not execute, so they import cleanly here; the
-#: architecture score's layering metric counts them. An entry that imports
-#: cleanly is stale and refused, so the set only shrinks.
+#: snapshots (store). An import executes no function-scope import, so this
+#: check cannot see one; the architecture score's layering metric reads those
+#: too, capped at these two in tests/ci_budgets.json since part 2 left
+#: inputs.py with none. An entry that imports cleanly is stale and refused, so
+#: the set only shrinks.
 _HA_REACHED_THROUGH_GLUE = frozenset({"setpoint_check", "snapshots"})
 #: Null control: a module that imports Home Assistant itself must fail under
 #: the same refusal, or the refusal is not running.

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
