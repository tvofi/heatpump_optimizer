# Review packet #4163
head: 4e1f2701e2e08a03a692852f897fa9741501007c
base: c9ec8f16b572d8ba983ef8753a3cfea38d0cf562

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=147401134444 success
arch-score id=147516487026 skipped
arch-score / arch-score id=147519055275 success
budget-raise-gate / budget-raise-gate id=147519055827 failure
cancel-superseded id=147519052592 success
codeql id=147516486690 skipped
codeql / Analyze (actions) id=147519054567 success
codeql / Analyze (javascript-typescript) id=147519055333 success
codeql / Analyze (python) id=147519054913 success
gate id=147519065413 success
governance id=147516485779 skipped
governance / env-matrix id=147519055753 success
governance / instrument-self-tests id=147519055651 success
governance / policy-docs id=147519056029 success
governance / record id=147519054954 skipped
governance / wave-script id=147519054402 success
hassfest id=147516487392 skipped
hassfest / hassfest id=147519054640 success
kernel-points id=147519054885 skipped
pr-contract id=147517940285 skipped
pr-contract / pr-contract id=147519066940 success
prelude id=147519118706 success
sweep-self id=147520084992 success
tests id=147516486396 skipped
tests / arch-instrument id=147519058713 success
tests / briefs id=147519054908 success
tests / browser id=147519058489 success
tests / ci-ratchet id=147519065244 skipped
tests / claims-autofix id=147519065141 skipped
tests / closure-scope id=147519054644 success
tests / closures id=147519059013 success
tests / closures-autofix id=147519064267 skipped
tests / coverage id=147519058704 success
tests / coverage-ratchet id=147519063491 success
tests / fast (3.14, 1/4) id=147519057443 success
tests / fast (3.14, 2/4) id=147519058539 success
tests / fast (3.14, 3/4) id=147519059277 success
tests / fast (3.14, 4/4) id=147519058949 success
tests / graders-head-copy id=147519061868 success
tests / lane-proofs id=147519064471 success
tests / mutation id=147519054302 success
tests / mutation-autofix id=147519061772 skipped
tests / mutation-pins id=147519058994 skipped
tests / nightly-ha (floor) id=147519057989 success
tests / nightly-ha (stable) id=147519059398 success
tests / nightly-status id=147519055400 failure
tests / replay id=147519059993 success
tests / typing id=147519058980 success
validate id=147516486343 skipped
validate / validate-hacs id=147519055399 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4163's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item 0c58d8f5: R11-REINTAKE-test-barriers: R11-REINTAKE-test-barriers resolved on origin/handoff/audit-r11-roster
NOTE body item 336b99bb: R11-REINTAKE-test-barriers: R11-REINTAKE-test-barriers resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         dev/audit/rounds/round11/D1/s1/m1_lifecycle.py
             `dev/audit/rounds/round11/D1/s1/m1_lifecycle.py` is in the tree at this head
  unverified PYTHONPATH=tests/hastub python3 $M --unload harness
             the path `$M` is a template or an expansion, not a literal
  ok         PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D1/s1/m1_notready.py --setup harness
             `dev/audit/rounds/round11/D1/s1/m1_notready.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D14/s3/p10_routes.py --arm owner-1h
             `dev/audit/rounds/round11/D14/s3/p10_routes.py` is in the tree at this head
  ok         python3 tests/replay.py --kernel-checks base fallback sysid away learner whatif
             `tests/replay.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_cycle.py
             `tests/features_cycle.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/harness.py
             `tests/harness.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/closure.py select
             `tests/closure.py` is in the tree at this head
  ok         tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/case_select.py
             `tests/case_select.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 78efa66b59 HEAD
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         tests/features_surface.py
             `tests/features_surface.py` is in the tree at this head
  ok         tests/config_flow_steps.py
             `tests/config_flow_steps.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 78efa66b59
             `tools/audit/archscore/score.py` is in the tree at this head

FIGURES: 19 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4163.md b/dev/programme/delivery/4163.md
new file mode 100644
index 0000000000..6d45c88cb3
--- /dev/null
+++ b/dev/programme/delivery/4163.md
@@ -0,0 +1 @@
+- [#4163](https://github.com/tvofi/heatpump_optimizer/pull/4163) — **open**, R11-REINTAKE-test-barriers: the test-barriers reintake (R11-REINTAKE-test-barriers)
diff --git a/tests/case_select.py b/tests/case_select.py
index cb4f4a6027..c7a01118e1 100644
--- a/tests/case_select.py
+++ b/tests/case_select.py
@@ -66,7 +66,7 @@ VERSION = 1
 SCRIPTS = ("tests/features.py", "tests/entities.py", "tests/features_plan.py",
            "tests/features_surface.py", "tests/features_inputs.py",
            "tests/features_model.py",
-           "tests/features_actuation.py")
+           "tests/features_actuation.py", "tests/features_cycle.py")
 _TOOL_ID = 4  # a sys.monitoring tool slot no debugger, profiler or coverage tool claims
 
 # In-place methods that change their receiver (design 25fa1f76, section 3).
diff --git a/tests/ci_budgets.json b/tests/ci_budgets.json
index 5bc868b91c..0302de0bc0 100644
--- a/tests/ci_budgets.json
+++ b/tests/ci_budgets.json
@@ -25,8 +25,8 @@
  "archscore.untyped_payload_keys": 0,
  "archscore.unused_boundary_imports": 0,
  "critical_path_minutes": 23.574,
- "reason": "script_runs_per_push 66 -> 68 and script_runs_full_case_pr 78 -> 80 (R11-SEAM-combi-split, merge of origin/main 37086c73d8 under the owner's scope-all mandate 6893738184): main recorded 64 -> 66 and 76 -> 78 for tests/features_model.py (R11-OUTSIDE-COP-SOURCE); the branch recorded the same +2 for tests/features_inputs.py, the inputs seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives, and once more each on a full-case pull-request run; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 64 -> 66 and script_runs_full_case_pr 76 -> 78 (R11-OUTSIDE-COP-SOURCE, #4002 by Markus8510, merge of origin/main 7c9ffb609d after R11-OWNER-COOLING-AUTORETURN): main recorded 62 -> 64 and 74 -> 76 for tests/features_actuation.py; the branch adds tests/features_model.py, the model seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 62 -> 64 and script_runs_full_case_pr 74 -> 76 (R11-OWNER-COOLING-AUTORETURN, merged over origin/main 6aee1e5b92, which recorded 60 -> 62 and 72 -> 74 for tests/boost_duration.py): tests/features_actuation.py, the actuation seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names actuation for the cooling-return span, which the freeze refuses in features.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: script_runs_per_push 60 -> 62 and script_runs_full_case_pr 72 -> 74 (R11-OWNER-BOOST-DURATION, under the owner's scope-all mandate 6893738184): tests/boost_duration.py, the script the approved design note names beside tests/block_duty.py, is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: archscore.layer_violations 22 -> 2 (R11-SEAM-inputs-freshness p2, issue 3789, D7-s1-06): the value tools/audit/archscore's vector.measure derives at 42d4b33cf3, where ADR-002 part 2 (#3930) left inputs.py with no Home Assistant import and dev/audit/rounds/round11/D7/s1/m7_layer_edges.py prints only the two carriers ADR-002 keeps, setpoint_check and snapshots. At 22 a function-scope homeassistant import planted in inputs.py (6 violations, the pre-#3930 count) graded ok; at 2 it grows. No other row re-recorded. Previous reason: script_runs_per_push 58 -> 60 and script_runs_full_case_pr 70 -> 72 (R11-OWNER-FAULT-TEXT, merged over origin/main 46626b09, which recorded 56 -> 58 and 68 -> 70 for tests/features_plan.py): tests/features_surface.py, a seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (36+22 -> 37+23); no other row re-recorded. Previous reason: script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
+ "reason": "script_runs_per_push 68 -> 70 and script_runs_full_case_pr 80 -> 82 (R11-REINTAKE-test-barriers, D1-s1-02, under the owner's scope-all mandate 6893738184): tests/features_cycle.py, the cycle seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names cycle for the harness on_unload-order span, which the freeze refuses in features.py by its line cap), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives, and once more each on a full-case pull-request run; no other row re-recorded. Previous reason: script_runs_per_push 66 -> 68 and script_runs_full_case_pr 78 -> 80 (R11-SEAM-combi-split, merge of origin/main 37086c73d8 under the owner's scope-all mandate 6893738184): main recorded 64 -> 66 and 76 -> 78 for tests/features_model.py (R11-OUTSIDE-COP-SOURCE); the branch recorded the same +2 for tests/features_inputs.py, the inputs seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives, and once more each on a full-case pull-request run; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 64 -> 66 and script_runs_full_case_pr 76 -> 78 (R11-OUTSIDE-COP-SOURCE, #4002 by Markus8510, merge of origin/main 7c9ffb609d after R11-OWNER-COOLING-AUTORETURN): main recorded 62 -> 64 and 74 -> 76 for tests/features_actuation.py; the branch adds tests/features_model.py, the model seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 62 -> 64 and script_runs_full_case_pr 74 -> 76 (R11-OWNER-COOLING-AUTORETURN, merged over origin/main 6aee1e5b92, which recorded 60 -> 62 and 72 -> 74 for tests/boost_duration.py): tests/features_actuation.py, the actuation seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names actuation for the cooling-return span, which the freeze refuses in features.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: script_runs_per_push 60 -> 62 and script_runs_full_case_pr 72 -> 74 (R11-OWNER-BOOST-DURATION, under the owner's scope-all mandate 6893738184): tests/boost_duration.py, the script the approved design note names beside tests/block_duty.py, is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: archscore.layer_violations 22 -> 2 (R11-SEAM-inputs-freshness p2, issue 3789, D7-s1-06): the value tools/audit/archscore's vector.measure derives at 42d4b33cf3, where ADR-002 part 2 (#3930) left inputs.py with no Home Assistant import and dev/audit/rounds/round11/D7/s1/m7_layer_edges.py prints only the two carriers ADR-002 keeps, setpoint_check and snapshots. At 22 a function-scope homeassistant import planted in inputs.py (6 violations, the pre-#3930 count) graded ok; at 2 it grows. No other row re-recorded. Previous reason: script_runs_per_push 58 -> 60 and script_runs_full_case_pr 70 -> 72 (R11-OWNER-FAULT-TEXT, merged over origin/main 46626b09, which recorded 56 -> 58 and 68 -> 70 for tests/features_plan.py): tests/features_surface.py, a seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (36+22 -> 37+23); no other row re-recorded. Previous reason: script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
  "recorded_at": "42d4b33cf33334bf79fdf5f6e1486221d948430e",
- "script_runs_full_case_pr": 80,
- "script_runs_per_push": 68
+ "script_runs_full_case_pr": 82,
+ "script_runs_per_push": 70
 }
diff --git a/tests/closures.json b/tests/closures.json
index e6229989f1..cafb2cacbc 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -7,6 +7,7 @@
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/config_entries.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/seam_map.json",
    "tests/structure.py",
@@ -308,6 +309,7 @@
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/config_entries.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/structure.py",
    "tools/audit/archscore/__init__.py",
@@ -373,6 +375,7 @@
    "tests/hastub/homeassistant/config_entries.py",
    "tests/hastub/homeassistant/const.py",
    "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/hastub/homeassistant/helpers/config_validation.py",
    "tests/hastub/homeassistant/helpers/entity_registry.py",
@@ -1882,6 +1885,7 @@
    "tests/env_drift.py",
    "tests/features.py",
    "tests/features_actuation.py",
+   "tests/features_cycle.py",
    "tests/features_inputs.py",
    "tests/features_model.py",
    "tests/features_plan.py",
@@ -2339,6 +2343,7 @@
    "tests/env_drift.py",
    "tests/features.py",
    "tests/features_actuation.py",
+   "tests/features_cycle.py",
    "tests/features_frozen_budgets.json",
    "tests/features_inputs.py",
    "tests/features_model.py",
@@ -3237,6 +3242,129 @@
    "tests/plants.py",
    "tests/profiles.py"
   ],
+  "tests/features_cycle.py": [
+   "custom_components/heatpump_optimizer/__init__.py",
+   "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
+   "custom_components/heatpump_optimizer/away.py",
+   "custom_components/heatpump_optimizer/batchmath.py",
+   "custom_components/heatpump_optimizer/battery.py",
+   "custom_components/heatpump_optimizer/boost.py",
+   "custom_components/heatpump_optimizer/circulation.py",
+   "custom_components/heatpump_optimizer/comfort_band.py",
+   "custom_components/heatpump_optimizer/comfort_floor.py",
+   "custom_components/heatpump_optimizer/comfort_learning.py",
+   "custom_components/heatpump_optimizer/const.py",
+   "custom_components/heatpump_optimizer/coordinator.py",
+   "custom_components/heatpump_optimizer/cop_law.py",
+   "custom_components/heatpump_optimizer/currency.py",
+   "custom_components/heatpump_optimizer/curve_learning.py",
+   "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_charges.py",
+   "custom_components/heatpump_optimizer/dhw_draws.py",
+   "custom_components/heatpump_optimizer/dhw_learning.py",
+   "custom_components/heatpump_optimizer/dhw_planner.py",
+   "custom_components/heatpump_optimizer/dhw_schedule.py",
+   "custom_components/heatpump_optimizer/dhw_start.py",
+   "custom_components/heatpump_optimizer/diagnosis.py",
+   "custom_components/heatpump_optimizer/disinfection.py",
+   "custom_components/heatpump_optimizer/draw_range.py",
+   "custom_components/heatpump_optimizer/drift.py",
+   "custom_components/heatpump_optimizer/driving_grade.py",
+   "custom_components/heatpump_optimizer/duty_ledger.py",
+   "custom_components/heatpump_optimizer/duty_legs.py",
+   "custom_components/heatpump_optimizer/duty_switch.py",
+   "custom_components/heatpump_optimizer/early_cutoff.py",
+   "custom_components/heatpump_optimizer/entity.py",
+   "custom_components/heatpump_optimizer/entry_config.py",
+   "custom_components/heatpump_optimizer/external_heat.py",
+   "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
+   "custom_components/heatpump_optimizer/flow_anchor.py",
+   "custom_components/heatpump_optimizer/flow_lift.py",
+   "custom_components/heatpump_optimizer/flow_limit.py",
+   "custom_components/heatpump_optimizer/flow_meter.py",
+   "custom_components/heatpump_optimizer/freq_control.py",
+   "custom_components/heatpump_optimizer/frost_hold.py",
+   "custom_components/heatpump_optimizer/grid_fee.py",
+   "custom_components/heatpump_optimizer/heat_curve.py",
+   "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/inputs.py",
+   "custom_components/heatpump_optimizer/issues.py",
+   "custom_components/heatpump_optimizer/learner_progress.py",
+   "custom_components/heatpump_optimizer/learning_freeze.py",
+   "custom_components/heatpump_optimizer/ledger.py",
+   "custom_components/heatpump_optimizer/legionella.py",
+   "custom_components/heatpump_optimizer/log_latch.py",
+   "custom_components/heatpump_optimizer/manual_plan.py",
+   "custom_components/heatpump_optimizer/mixing_valve.py",
+   "custom_components/heatpump_optimizer/modbus_prefill.py",
+   "custom_components/heatpump_optimizer/narrative.py",
+   "custom_components/heatpump_optimizer/number_restore.py",
+   "custom_components/heatpump_optimizer/off_restore.py",
+   "custom_components/heatpump_optimizer/open_meteo.py",
+   "custom_components/heatpump_optimizer/optimizer.py",
+   "custom_components/heatpump_optimizer/payload.py",
+   "custom_components/heatpump_optimizer/plan_slots.py",
+   "custom_components/heatpump_optimizer/plan_step.py",
+   "custom_components/heatpump_optimizer/power_guard.py",
+   "custom_components/heatpump_optimizer/presets.py",
+   "custom_components/heatpump_optimizer/price_model.py",
+   "custom_components/heatpump_optimizer/price_tiles.py",
+   "custom_components/heatpump_optimizer/pump_arbiter.py",
+   "custom_components/heatpump_optimizer/pump_mode.py",
+   "custom_components/heatpump_optimizer/pump_schedule.py",
+   "custom_components/heatpump_optimizer/pump_signals.py",
+   "custom_components/heatpump_optimizer/pv.py",
+   "custom_components/heatpump_optimizer/quiet_windows.py",
+   "custom_components/heatpump_optimizer/room_history.py",
+   "custom_components/heatpump_optimizer/room_record.py",
+   "custom_components/heatpump_optimizer/rooms.py",
+   "custom_components/heatpump_optimizer/running_signal.py",
+   "custom_components/heatpump_optimizer/runs.py",
+   "custom_components/heatpump_optimizer/setpoint_check.py",
+   "custom_components/heatpump_optimizer/slab_seed.py",
+   "custom_components/heatpump_optimizer/slot_drivers.py",
+   "custom_components/heatpump_optimizer/snapshots.py",
+   "custom_components/heatpump_optimizer/solve_gate.py",
+   "custom_components/heatpump_optimizer/store.py",
+   "custom_components/heatpump_optimizer/supply_hold.py",
+   "custom_components/heatpump_optimizer/sysid.py",
+   "custom_components/heatpump_optimizer/tariff.py",
+   "custom_components/heatpump_optimizer/thermal_model.py",
+   "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/valve_store.py",
+   "custom_components/heatpump_optimizer/wear.py",
+   "custom_components/heatpump_optimizer/whatif.py",
+   "custom_components/heatpump_optimizer/wood_fuel.py",
+   "tests/features_cycle.py",
+   "tests/golden.py",
+   "tests/harness.py",
+   "tests/hastub/homeassistant/__init__.py",
+   "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/mqtt.py",
+   "tests/hastub/homeassistant/config_entries.py",
+   "tests/hastub/homeassistant/const.py",
+   "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/exceptions.py",
+   "tests/hastub/homeassistant/helpers/__init__.py",
+   "tests/hastub/homeassistant/helpers/aiohttp_client.py",
+   "tests/hastub/homeassistant/helpers/config_validation.py",
+   "tests/hastub/homeassistant/helpers/device_registry.py",
+   "tests/hastub/homeassistant/helpers/dispatcher.py",
+   "tests/hastub/homeassistant/helpers/entity.py",
+   "tests/hastub/homeassistant/helpers/entity_registry.py",
+   "tests/hastub/homeassistant/helpers/event.py",
+   "tests/hastub/homeassistant/helpers/issue_registry.py",
+   "tests/hastub/homeassistant/helpers/storage.py",
+   "tests/hastub/homeassistant/helpers/update_coordinator.py",
+   "tests/hastub/homeassistant/loader.py",
+   "tests/hastub/homeassistant/util/__init__.py",
+   "tests/hastub/homeassistant/util/dt.py",
+   "tests/plants.py",
+   "tests/profiles.py"
+  ],
   "tests/features_inputs.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
@@ -5020,6 +5148,7 @@
    "tests/hastub/homeassistant/config_entries.py",
    "tests/hastub/homeassistant/const.py",
    "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/hastub/homeassistant/helpers/config_validation.py",
    "tests/hastub/homeassistant/helpers/entity_registry.py",
@@ -5329,6 +5458,7 @@
    "tests/hastub/homeassistant/config_entries.py",
    "tests/hastub/homeassistant/const.py",
    "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/exceptions.py",
    "tests/hastub/homeassistant/helpers/__init__.py",
    "tests/hastub/homeassistant/helpers/config_validation.py",
    "tests/hastub/homeassistant/helpers/entity_registry.py",
@@ -7571,7 +7701,7 @@
   },
   "tests/backtest.py": {
    "rc": 0,
-   "seconds": 88.5
+   "seconds": 201.1
   },
   "tests/block_duty.py": {
    "rc": 0,
@@ -7583,7 +7713,7 @@
   },
   "tests/boost_duration.py": {
    "rc": 0,
-   "seconds": 7.1
+   "seconds": 2.0
   },
   "tests/card.mjs": {
    "rc": 0,
@@ -7603,7 +7733,7 @@
   },
   "tests/debug_collect.py": {
    "rc": 0,
-   "seconds": 1.5
+   "seconds": 3.2
   },
   "tests/deployment_shape.py": {
    "rc": 0,
@@ -7611,7 +7741,7 @@
   },
   "tests/doc_claims.py": {
    "rc": 0,
-   "seconds": 26.0
+   "seconds": 228.1
   },
   "tests/dst_checks.py": {
    "rc": 0,
@@ -7635,7 +7765,11 @@
   },
   "tests/features_actuation.py": {
    "rc": 0,
-   "seconds": 2.3
+   "seconds": 6.4
+  },
+  "tests/features_cycle.py": {
+   "rc": 0,
+   "seconds": 1.5
   },
   "tests/features_inputs.py": {
    "rc": 0,
@@ -7667,7 +7801,7 @@
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 10.1
+   "seconds": 29.9
   },
   "tests/ha_contract.py": {
    "rc": 0,
@@ -7675,11 +7809,11 @@
   },
   "tests/harness_headers.py": {
    "rc": 0,
-   "seconds": 221.2
+   "seconds": 444.8
   },
   "tests/layout.py": {
    "rc": 0,
-   "seconds": 8.9
+   "seconds": 22.7
   },
   "tests/manual_plan.py": {
    "rc": 0,
@@ -7695,11 +7829,11 @@
   },
   "tests/optimality.py": {
    "rc": 0,
-   "seconds": 387.4
+   "seconds": 615.4
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 0.8
+   "seconds": 2.3
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -7707,7 +7841,7 @@
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 765.3
+   "seconds": 1843.7
   },
   "tests/structure.py": {
    "rc": 0,
@@ -7715,7 +7849,7 @@
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 0.3
+   "seconds": 0.8
   },
   "tests/validate.py": {
    "rc": 0,
diff --git a/tests/entities.py b/tests/entities.py
index b4aa16d6d3..af1923e292 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -43943,9 +43943,9 @@ R.check(
 )
 
 # P10 (#1658): the replayed day's model kernels, counted by the route they ran
-# on, in three arms (the tree, the process route made unusable, a sysid night
-# armed through its fit). Red at 3dfebc16: the sensor-advisor re-simulated on
-# the loop in every arm and the fit ran there in the third.
+# on, in each arm ``tests/replay.py``'s ``KERNEL_ARMS`` names. Red at 3dfebc16:
+# the sensor-advisor re-simulated on the loop in every arm and the fit ran
+# there in the sysid one.
 for _rp_name, _rp_ok, _rp_detail in _replay.kernel_checks():
     R.check(_rp_name, _rp_ok, _rp_detail)
 
diff --git a/tests/features_cycle.py b/tests/features_cycle.py
new file mode 100644
index 0000000000..36495bd11d
--- /dev/null
+++ b/tests/features_cycle.py
@@ -0,0 +1,104 @@
+"""Feature checks of the cycle seam (tests/features_<seam>.py, R11-OWNER-FEATURES-SPLIT).
+
+    PYTHONPATH=tests/hastub python tests/features_cycle.py
+
+The frozen feature script takes no new span and no new line
+(dev/audit/harnesses/features_freeze.py). A span naming no production module
+outside ``const``, ``coordinator`` and the package ``__init__`` has the cycle
+seam as its home, and runs here, in its own process.
+
+The first span is D1-s1-02 (R11-REINTAKE-test-barriers): the harness's entry
+lifecycle (``harness.ha_setup_entry``, ``harness.ha_unload_entry``) runs the
+``async_on_unload`` callbacks in Home Assistant's order.
+"""
+from __future__ import annotations
+
+import asyncio as _asyncio
+import sys
+from types import SimpleNamespace
+
+from homeassistant.config_entries import ConfigEntryState as _OU_State
+from homeassistant.exceptions import (
+    ConfigEntryAuthFailed as _OU_AuthFailed,
+    ConfigEntryNotReady as _OU_NotReady,
+)
+
+from harness import FakeEntry, FakeHass, Results
+from harness import ha_setup_entry as _ha_setup_entry, ha_unload_entry as _ha_unload_entry
+from plants import _LC_DATA
+
+from heatpump_optimizer.const import DOMAIN as _DOMAIN
+
+R = Results("Feature modules: the cycle seam")
+
+R.section("D1-s1-02: the harness runs on_unload callbacks in Home Assistant's order")
+
+# Home Assistant's order (``ConfigEntry._async_process_on_unload``): last
+# registered first, a returned coroutine awaited -- the coordinator's own
+# shutdown is one such coroutine -- and after a ConfigEntryNotReady or
+# ConfigEntryAuthFailed setup as well as after an unload. A FIFO,
+# fire-and-forget harness ran the shutdown once where Home Assistant runs it
+# twice, and leaked a failed attempt's registrations into the next one.
+
+
+def _ou_integration(order, fail=None):
+    async def _awaited(tag):
+        # Eagerly started: runs to its first suspension before the next
+        # callback is popped, and the unload waits for its end. A timer, not
+        # ``sleep(0)``: a step already queued would still run before
+        # ``asyncio.run`` stops, so an unload that did not wait would pass.
+        order.append(f"{tag} started")
+        await _asyncio.sleep(0.01)
+        order.append(f"{tag} done")
+
+    async def setup_entry(hass, entry):
+        for tag in ("first", "second", "third"):
+            entry.async_on_unload(lambda tag=tag: order.append(tag))
+        entry.async_on_unload(lambda: _awaited("coroutine"))
+        if fail is not None:
+            raise fail
+        return True
+
+    async def unload_entry(hass, entry):
+        return True
+
+    return SimpleNamespace(DOMAIN=_DOMAIN, async_setup_entry=setup_entry,
+                           async_unload_entry=unload_entry)
+
+
+#: upstream's order over the four registrations above
+_OU_HA_ORDER = ["coroutine started", "third", "second", "first", "coroutine done"]
+_ou_order: list = []
+_ou_entry = FakeEntry(data=_LC_DATA)
+_ou_hass = FakeHass()
+_ou_integ = _ou_integration(_ou_order)
+_asyncio.run(_ha_setup_entry(_ou_integ, _ou_hass, _ou_entry))
+_asyncio.run(_ha_unload_entry(_ou_integ, _ou_hass, _ou_entry))
+R.check(
+    "the harness's unload runs on_unload callbacks last-registered first and "
+    "awaits a returned coroutine, as Home Assistant does (D1-s1-02)",
+    _ou_order == _OU_HA_ORDER
+    and _ou_entry._on_unload == [],
+    f"ran {_ou_order}, left {len(_ou_entry._on_unload)}",
+)
+for _ou_err, _ou_state in ((_OU_NotReady("not yet"), _OU_State.SETUP_RETRY),
+                           (_OU_AuthFailed("token"), _OU_State.SETUP_ERROR)):
+    _ou_order = []
+    _ou_entry = FakeEntry(data=_LC_DATA)
+    _ou_raised = None
+    try:
+        _asyncio.run(_ha_setup_entry(_ou_integration(_ou_order, _ou_err), FakeHass(), _ou_entry))
+    except type(_ou_err) as _err:
+        _ou_raised = _err
+    R.check(
+        f"a setup raising {type(_ou_err).__name__} through the harness runs the "
+        "attempt's on_unload callbacks, re-raises and leaves the entry "
+        f"{_ou_state.name}, as Home Assistant does (D1-s1-02)",
+        _ou_raised is _ou_err
+        and _ou_order == _OU_HA_ORDER
+        and _ou_entry._on_unload == [] and _ou_entry.state == _ou_state,
+        f"raised {_ou_raised!r}, ran {_ou_order}, left {len(_ou_entry._on_unload)}, "
+        f"state {_ou_entry.state}",
+    )
+
+sys.exit(R.close("FEATURE CHECKS (CYCLE SEAM)"))
diff --git a/tests/harness.py b/tests/harness.py
index 396b822a86..52a39f0266 100644
--- a/tests/harness.py
+++ b/tests/harness.py
@@ -12,6 +12,8 @@ runners in one directory would be worse than a small amount of duplication.
 """
 from __future__ import annotations
 
+import asyncio
+import inspect
 import os
 import sys
 from datetime import datetime, timedelta, timezone
@@ -27,6 +29,7 @@ sys.path.insert(0, os.path.join(_ROOT, "tests"))
 sys.path.insert(0, os.path.join(_ROOT, "custom_components"))
 
 from homeassistant.config_entries import ConfigEntryState
+from homeassistant.exceptions import ConfigEntryAuthFailed, ConfigEntryNotReady
 
 UTC = timezone.utc
 
@@ -630,25 +633,56 @@ async def ha_setup_entry(integration, hass, entry) -> bool:
     if entry not in hass.config_entries.entries:
         hass.config_entries.entries.append(entry)
     entry.state = ConfigEntryState.SETUP_IN_PROGRESS
-    ok = await integration.async_setup_entry(hass, entry)
+    try:
+        ok = await integration.async_setup_entry(hass, entry)
+    except (ConfigEntryNotReady, ConfigEntryAuthFailed) as err:
+        # ``ConfigEntry.async_setup`` catches both, sets the state and runs
+        # ``_async_process_on_unload`` before the retry or the reauth flow, so
+        # a failed attempt's registrations never reach the next one (D1-s1-02).
+        # Re-raised: the manager's retry is not modelled, and a test asserts
+        # on the exception.
+        entry.state = (ConfigEntryState.SETUP_RETRY
+                       if isinstance(err, ConfigEntryNotReady)
+                       else ConfigEntryState.SETUP_ERROR)
+        await _process_on_unload(entry)
+        raise
     entry.state = ConfigEntryState.LOADED if ok else ConfigEntryState.SETUP_ERROR
     return ok
 
 
+async def _process_on_unload(entry) -> None:
+    """``ConfigEntry._async_process_on_unload``: pop each ``async_on_unload``
+    callback LIFO, schedule an awaitable it returns as an eager task, and await
+    those tasks before returning. Upstream bounds the wait at 10 s and logs a
+    failure; this raises it, which no passing upstream unload can trip."""
+    on_unload = getattr(entry, "_on_unload", None)
+    loop = asyncio.get_running_loop()
+    tasks = []
+    while on_unload:
+        job = on_unload.pop()()
+        if job is not None and inspect.isawaitable(job):
+            # ``loop=`` as ``homeassistant.util.async_.create_eager_task``
+            # passes it: on 3.13 an eager ``Task`` built without one reads
+            # ``None.is_running()`` and raises (the coverage lane's floor).
+            tasks.append(asyncio.Task(job, loop=loop, eager_start=True)
+                         if inspect.iscoroutine(job) else asyncio.ensure_future(job))
+    if tasks:
+        await asyncio.gather(*tasks)
+
+
 async def ha_unload_entry(integration, hass, entry) -> bool:
     """Unload an entry the way ``ConfigEntry.async_unload`` does (2024.6+).
 
-    On success the manager runs the ``async_on_unload`` callbacks, deletes
-    ``runtime_data`` and sets the state back to NOT_LOADED -- so a test that
-    reads ``entry.runtime_data`` after an unload gets the AttributeError a
-    stale reader would get in Home Assistant, not yesterday's coordinator.
+    On success the manager runs the ``async_on_unload`` callbacks in its order
+    (``_process_on_unload``: last registered first, a returned coroutine
+    awaited). It then deletes ``runtime_data`` and sets the state back to
+    NOT_LOADED. A test that reads ``entry.runtime_data`` after an unload so gets
+    the AttributeError a stale reader would get in Home Assistant, not
+    yesterday's coordinator.
     """
     ok = await integration.async_unload_entry(hass, entry)
     if ok:
-        for callback in list(getattr(entry, "_on_unload", ())):
-            callback()
-        if hasattr(entry, "_on_unload"):
-            entry._on_unload.clear()
+        await _process_on_unload(entry)
         if hasattr(entry, "runtime_data"):
             delattr(entry, "runtime_data")
         entry.state = ConfigEntryState.NOT_LOADED
diff --git a/tests/replay.py b/tests/replay.py
index 9d6e773384..fa2ad64b04 100644
--- a/tests/replay.py
+++ b/tests/replay.py
@@ -2973,12 +2973,20 @@ SYSID_KERNELS = ("identify", "identify_slab", "_size_step_power", "_unadoptable"
 #: ``away`` holds the set_away override with a return ahead and the house
 #: below its recovery target (D14-s1-01: the recovery estimate); ``learner``
 #: opens the space-heating learners' gates, which the DHW-only fixture keeps
-#: shut, so the interval replay runs.
-KERNEL_ARMS = {"base": 3.0, "fallback": 3.0, "sysid": 6.0, "away": 3.0, "learner": 3.0}
-
-
-def kernel_routes(arm: str, hours: float) -> dict:
-    """Kernel calls per route over ``hours`` of the synthetic day, in this process."""
+#: shut, so the interval replay runs; ``whatif`` replays the owner's day,
+#: whose steady plan prices the fuse advisor's what-if reference days
+#: (``whatif.reference_days``), a seam the DHW-only day never reaches
+#: (D14-s3-03); its first cycle prices them, so half an hour (one cycle at the
+#: 30-minute step) reaches the seam. Each arm: (fixture, hours replayed).
+_SYNTHETIC = "synthetic-dhw-only.json"
+KERNEL_ARMS = {"base": (_SYNTHETIC, 3.0), "fallback": (_SYNTHETIC, 3.0),
+               "sysid": (_SYNTHETIC, 6.0), "away": (_SYNTHETIC, 3.0),
+               "learner": (_SYNTHETIC, 3.0),
+               "whatif": ("owner-2026-10-30-away.json", 0.5)}
+
+
+def kernel_routes(arm: str, fixture: str, hours: float) -> dict:
+    """Kernel calls per route over ``hours`` of ``fixture``'s day, in this process."""
     import threading
     from collections import Counter
 
@@ -3126,7 +3134,7 @@ def kernel_routes(arm: str, hours: float) -> dict:
         # power on a DHW-only day) are their business, not this arm's.
         cm.HeatPumpOptimizerCoordinator._learning_frozen = lambda self, *a, **k: None
         cm.HeatPumpOptimizerCoordinator._interval_space_power = lambda self: 3.0
-    src = json.loads((FIXTURES / "synthetic-dhw-only.json").read_text())
+    src = json.loads((FIXTURES / fixture).read_text())
     start = datetime.fromisoformat(src["window"]["start"])
     src["window"]["end"] = (start + timedelta(hours=hours)).isoformat()
     with tempfile.TemporaryDirectory() as tmp:
@@ -3138,13 +3146,16 @@ def kernel_routes(arm: str, hours: float) -> dict:
             "sites": dict(sites.most_common(8)), "worker_sites": dict(worker_sites)}
 
 
-def kernel_checks() -> list[tuple[str, bool, str]]:
-    """Each arm in its own interpreter (patches never leak), run side by side."""
-    tz = json.loads((FIXTURES / "synthetic-dhw-only.json").read_text()).get("time_zone") or "UTC"
+def kernel_checks(arms: tuple[str, ...] = tuple(KERNEL_ARMS)) -> list[tuple[str, bool, str]]:
+    """Each arm in its own interpreter (patches never leak), run side by side;
+    ``arms`` narrows the run to those arms' checks (``--kernel-checks``)."""
+    def tz(fixture):
+        return json.loads((FIXTURES / fixture).read_text()).get("time_zone") or "UTC"
+
     procs = {arm: subprocess.Popen(
         [sys.executable, str(Path(__file__).resolve()), "--kernels", arm],
         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
-        env=child_env(tz), cwd=ROOT) for arm in KERNEL_ARMS}
+        env=child_env(tz(KERNEL_ARMS[arm][0])), cwd=ROOT) for arm in arms}
     runs: dict[str, dict | None] = {}
     for arm, proc in procs.items():
         out, err = proc.communicate()
@@ -3152,11 +3163,12 @@ def kernel_checks() -> list[tuple[str, bool, str]]:
         runs[arm] = None if line is None else json.loads(line[len(MARK):])
         if line is None:
             print(f"  P10 arm {arm}: rc={proc.returncode}: {err.strip()[-600:]}")
-    return kernel_verdicts(runs)
+    verdicts = kernel_verdicts(runs)
+    return [verdicts[arm] for arm in arms]
 
 
-def kernel_verdicts(runs: dict[str, dict | None]) -> list[tuple[str, bool, str]]:
-    """The P10 barrier over the arms' counts (``None``: the arm did not run)."""
+def kernel_verdicts(runs: dict[str, dict | None]) -> dict[str, tuple[str, bool, str]]:
+    """The P10 barrier over the arms' counts (``None``: the arm did not run), by arm."""
     def got(arm, key):
         return ((runs.get(arm) or {}).get("counts") or {}).get(key, 0)
 
@@ -3171,34 +3183,45 @@ def kernel_verdicts(runs: dict[str, dict | None]) -> list[tuple[str, bool, str]]
         return seam in (run.get("worker_sites") or {}) or any(
             k.split(" ")[1] == seam for k in run.get("sites") or {})
 
-    return [
-        ("P10: on a replayed day no model kernel runs on the event loop or an "
-         "executor thread; every one runs in the process worker",
-         runs.get("base") is not None and got("base", "worker") > 0
-         and got("base", "loop") == 0 and got("base", "executor") == 0,
-         detail("base")),
-        ("P10: with the process route unusable the kernels land on the executor "
-         "(the #511 trade, counted), never on the loop",
-         runs.get("fallback") is not None and got("fallback", "executor") > 0
-         and got("fallback", "loop") == 0,
-         detail("fallback")),
-        ("P10: an armed system identification sizes, gates and fits its night "
-         "in the process worker, never on the loop",
-         runs.get("sysid") is not None and got("sysid", "phase:done") == 1
-         and got("sysid", "loop") == 0 and got("sysid", "executor") == 0
-         and got("sysid", "worker:identify") + got("sysid", "worker:identify_slab") > 0,
-         detail("sysid")),
-        ("P10: an away override's recovery estimate simulates the ramp in the "
-         "process worker, never on the loop (D14-s1-01)",
-         reached("away", "away.py:estimate_recovery_hours")
-         and got("away", "loop") == 0 and got("away", "executor") == 0,
-         detail("away")),
-        ("P10: the space-heating learners replay the elapsed interval in the "
-         "process worker, never on the loop",
-         reached("learner", "coordinator.py:_replay_interval")
-         and got("learner", "loop") == 0 and got("learner", "executor") == 0,
-         detail("learner")),
-    ]
+    return {
+        "base": (
+            "P10: on a replayed day no model kernel runs on the event loop or an "
+            "executor thread; every one runs in the process worker",
+            runs.get("base") is not None and got("base", "worker") > 0
+            and got("base", "loop") == 0 and got("base", "executor") == 0,
+            detail("base")),
+        "fallback": (
+            "P10: with the process route unusable the kernels land on the executor "
+            "(the #511 trade, counted), never on the loop",
+            runs.get("fallback") is not None and got("fallback", "executor") > 0
+            and got("fallback", "loop") == 0,
+            detail("fallback")),
+        "sysid": (
+            "P10: an armed system identification sizes, gates and fits its night "
+            "in the process worker, never on the loop",
+            runs.get("sysid") is not None and got("sysid", "phase:done") == 1
+            and got("sysid", "loop") == 0 and got("sysid", "executor") == 0
+            and got("sysid", "worker:identify") + got("sysid", "worker:identify_slab") > 0,
+            detail("sysid")),
+        "away": (
+            "P10: an away override's recovery estimate simulates the ramp in the "
+            "process worker, never on the loop (D14-s1-01)",
+            reached("away", "away.py:estimate_recovery_hours")
+            and got("away", "loop") == 0 and got("away", "executor") == 0,
+            detail("away")),
+        "learner": (
+            "P10: the space-heating learners replay the elapsed interval in the "
+            "process worker, never on the loop",
+            reached("learner", "coordinator.py:_replay_interval")
+            and got("learner", "loop") == 0 and got("learner", "executor") == 0,
+            detail("learner")),
+        "whatif": (
+            "P10: the fuse advisor's what-if prices its reference days in the "
+            "process worker, never on the loop (D14-s3-03)",
+            reached("whatif", "whatif.py:reference_days")
+            and got("whatif", "loop") == 0 and got("whatif", "executor") == 0,
+            detail("whatif")),
+    }
 
 
 def grade_ran(R, ran: list[tuple[Path, dict, dict[str, dict]]]) -> None:
@@ -3243,10 +3266,18 @@ def main(argv: list[str] | None = None) -> int:
     ap.add_argument("--one", type=Path, help=argparse.SUPPRESS)
     ap.add_argument("--inject-cost", choices=("cpu", "memory", "loop"), help=argparse.SUPPRESS)
     ap.add_argument("--kernels", choices=tuple(KERNEL_ARMS), help=argparse.SUPPRESS)
+    ap.add_argument("--kernel-checks", nargs="+", choices=tuple(KERNEL_ARMS), metavar="ARM",
+                    help="run only these P10 arms' checks; rc 1 when one fails")
     args = ap.parse_args(argv)
 
+    if args.kernel_checks:
+        verdicts = kernel_checks(tuple(args.kernel_checks))
+        for name, ok, detail in verdicts:
+            print(f"{'ok  ' if ok else 'FAIL'} {name}  [{detail}]")
+        return 0 if all(ok for _, ok, _ in verdicts) else 1
+
     if args.kernels:
-        print(MARK + json.dumps(kernel_routes(args.kernels, KERNEL_ARMS[args.kernels])))
+        print(MARK + json.dumps(kernel_routes(args.kernels, *KERNEL_ARMS[args.kernels])))
         return 0
 
     if args.one:
diff --git a/tests/run.sh b/tests/run.sh
index de1c5ba94b..ef78187067 100755
--- a/tests/run.sh
+++ b/tests/run.sh
@@ -614,6 +614,10 @@ lane_units() {
   # dev/audit/harnesses/features_freeze.py names for a span over the arbiter
   # and the supply gate.
   run "$PYTHON" tests/features_actuation.py
+  # The cycle seam script (R11-OWNER-FEATURES-SPLIT), the seam
+  # dev/audit/harnesses/features_freeze.py names for a span naming no
+  # production module but const, coordinator and the package.
+  run "$PYTHON" tests/features_cycle.py
   run "$PYTHON" tests/entities.py
   # The block-switch mutants, without features.py's solves (R9-SW-5). A
   # selectable script left out of every lane fails the gate twice: unwired

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
