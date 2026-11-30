# Review packet #3933
head: 745b7770215d1149989cb8339257373d27c5d81e
base: 4ef8f59891e589b6e741e78f7e23ea721de3b4e1

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=141895267858 success
arch-score / arch-score id=141894304301 success
arm id=141892980534 skipped
budget-raise-gate / budget-raise-gate id=141894304289 failure
cancel-superseded id=141893172529 success
codeql id=141893767800 skipped
codeql / Analyze (actions) id=141894304031 success
codeql / Analyze (javascript-typescript) id=141894303973 success
codeql / Analyze (python) id=141894303951 success
gate id=141894779354 failure
governance id=141893767747 skipped
governance / env-matrix id=141894303998 in_progress
governance / instrument-self-tests id=141894304333 in_progress
governance / policy-docs id=141894303941 in_progress
governance / record id=141894306924 skipped
governance / wave-script id=141894303913 success
hassfest id=141893768217 skipped
hassfest / hassfest id=141894304064 success
kernel-points id=141894306803 skipped
pr-contract id=141894782303 skipped
prelude id=141893173118 success
sweep-self id=141895499447 skipped
tests id=141893767859 skipped
tests / arch-instrument id=141895815344 queued
tests / briefs id=141894304253 success
tests / browser id=141895815025 in_progress
tests / closure-scope id=141894304162 success
tests / closures id=141895815272 in_progress
tests / coverage id=141895815216 queued
tests / fast (3.14, 1/4) id=141895815394 queued
tests / fast (3.14, 2/4) id=141895815319 queued
tests / fast (3.14, 3/4) id=141895815252 queued
tests / fast (3.14, 4/4) id=141895815261 queued
tests / mutation id=141894304243 failure
tests / mutation-pins (1) id=141894938607 in_progress
tests / mutation-pins (10) id=141894939027 queued
tests / mutation-pins (11) id=141894938646 queued
tests / mutation-pins (12) id=141894938602 queued
tests / mutation-pins (2) id=141894938739 in_progress
tests / mutation-pins (3) id=141894938784 in_progress
tests / mutation-pins (4) id=141894938542 in_progress
tests / mutation-pins (5) id=141894939192 queued
tests / mutation-pins (6) id=141894938693 queued
tests / mutation-pins (7) id=141894938740 queued
tests / mutation-pins (8) id=141894938782 queued
tests / mutation-pins (9) id=141894938775 queued
tests / nightly-ha id=141895817962 skipped
tests / nightly-status id=141894304132 failure
tests / replay id=141895814973 in_progress
tests / typing id=141895815121 in_progress
validate id=141893767616 skipped
validate / validate-hacs id=141894304213 success

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 141894304333: in_progress has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
required-wait: required context `gate` reads concluded failure at 745b7770215d1149989cb8339257373d27c5d81e in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
NOTE body item 76e9daca: R11-ARBITER-PLANT
NOTE body item 19430434: R11-OUTSIDE-HONEST-DHW-RUNS
NOTE body item bb67cafe: dismissed:needs the owner's bundle, which no seat holds; the mechanism's checks are in the part B block
CARRY-AUDIT: 3 finding item(s): 3 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round11/D2/s3/m5_tankfall.py
             `dev/audit/rounds/round11/D2/s3/m5_tankfall.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/draw_map_sweep.py
             `dev/audit/harnesses/draw_map_sweep.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features.py
             `tests/features.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 9e745e558d
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 7a9d34db47 HEAD
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_surface.py
             `tests/features_surface.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D
             `tests/closure.py` is in the tree at this head
  unverified node
             node with no script argument
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff origin/main
             `tools/audit/archscore/score.py` is in the tree at this head

FIGURES: 11 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.probe_since.RETURN_DEL.0536eb1f.json b/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.probe_since.RETURN_DEL.0536eb1f.json
new file mode 100644
index 0000000000..8b50379dd8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.probe_since.RETURN_DEL.0536eb1f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:DrawRange.probe_since RETURN_DEL 0536eb1f",
+  "killed_by": "tests/features.py",
+  "old": "        return max((t for _, t, source in self.ceiling if source == SOURCE_PROBE), default=None)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/MapRows.commit_runs.RETURN_DEL.dbcc2d3d.json b/tests/mutation_ledger/killed_by/draw_range.py/MapRows.commit_runs.RETURN_DEL.dbcc2d3d.json
new file mode 100644
index 0000000000..4aba940051
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/MapRows.commit_runs.RETURN_DEL.dbcc2d3d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:MapRows.commit_runs RETURN_DEL dbcc2d3d",
+  "killed_by": "tests/features.py",
+  "old": "        return sweep",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.BOOLOP.b9f8383e.json b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.BOOLOP.b9f8383e.json
new file mode 100644
index 0000000000..2df500cfa3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.BOOLOP.b9f8383e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:SweepRun.take_pass BOOLOP b9f8383e",
+  "killed_by": "tests/features.py",
+  "old": "        if level is not None and all(seen[0] != level[0] for seen in self.levels):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if level is not None or all(seen[0] != level[0] for seen in self.levels):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CLAMP_DROP.25695ab8.json b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CLAMP_DROP.25695ab8.json
new file mode 100644
index 0000000000..4eb52daf4c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CLAMP_DROP.25695ab8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:SweepRun.take_pass CLAMP_DROP 25695ab8",
+  "killed_by": "tests/features.py",
+  "old": "        self.last_s, self.open_kw = max(at, self.last_s), rec.drawn_kw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`self.last_s, self.open_kw = (at), rec.drawn_kw`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CLAMP_DROP.49b5feba.json b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CLAMP_DROP.49b5feba.json
new file mode 100644
index 0000000000..a78dd2603f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CLAMP_DROP.49b5feba.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:SweepRun.take_pass CLAMP_DROP 49b5feba",
+  "killed_by": "tests/features.py",
+  "old": "            self.kwh += self.open_kw * max(at - self.last_s, 0.0) / 3600.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`self.kwh += self.open_kw * (at - self.last_s) / 3600.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CMP_BOUND.ba93ae18.json b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CMP_BOUND.ba93ae18.json
new file mode 100644
index 0000000000..3332bd0c8d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CMP_BOUND.ba93ae18.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:SweepRun.take_pass CMP_BOUND ba93ae18",
+  "killed_by": "tests/features.py",
+  "old": "        if self.open_kw is not None and at - self.last_s <= SWEEP_GAP_MIN * 60.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if self.open_kw is not None and at - self.last_s < SWEEP_GAP_MIN * 60.0:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.GUARD_OFF.74462097.json b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.GUARD_OFF.300e442b.json
similarity index 52%
rename from tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.GUARD_OFF.74462097.json
rename to tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.GUARD_OFF.300e442b.json
index 85d5388239..19353f082a 100644
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.GUARD_OFF.74462097.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.GUARD_OFF.300e442b.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._begin_step_phase GUARD_OFF 74462097",
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:SweepRun.take_pass GUARD_OFF 300e442b",
   "killed_by": "tests/features.py",
-  "old": "        if self.kind == KIND_PROBE:",
+  "old": "        if rec.origin != ORIGIN_SWEEP:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
 }
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.GUARD_OFF.ba93ae18.json b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.GUARD_OFF.ba93ae18.json
new file mode 100644
index 0000000000..ac7a0af275
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.GUARD_OFF.ba93ae18.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:SweepRun.take_pass GUARD_OFF ba93ae18",
+  "killed_by": "tests/features.py",
+  "old": "        if self.open_kw is not None and at - self.last_s <= SWEEP_GAP_MIN * 60.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_level_of.GUARD_OFF.1681b415.json b/tests/mutation_ledger/killed_by/draw_range.py/_level_of.GUARD_OFF.1681b415.json
new file mode 100644
index 0000000000..59016e09b1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_level_of.GUARD_OFF.1681b415.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_level_of GUARD_OFF 1681b415",
+  "killed_by": "tests/features.py",
+  "old": "    if rec.duty != \"space\" or rec.level_kw is None or rec.band_low_kw is None or rec.band_high_kw is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_level_of.RETURN_DEL.80cf4894.json b/tests/mutation_ledger/killed_by/draw_range.py/_level_of.RETURN_DEL.80cf4894.json
new file mode 100644
index 0000000000..7a02b8abde
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_level_of.RETURN_DEL.80cf4894.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_level_of RETURN_DEL 80cf4894",
+  "killed_by": "tests/features.py",
+  "old": "    return rec.level_kw, rec.band_low_kw, rec.band_high_kw, rec.written_c",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.a3fe33ab.json b/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.a3fe33ab.json
new file mode 100644
index 0000000000..741faba440
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.a3fe33ab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_stored_ceiling CMP_BOUND a3fe33ab",
+  "killed_by": "tests/features.py",
+  "old": "        source = entry[2] if len(entry) > 2 else SOURCE_PROBE",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`source = entry[2] if len(entry) >= 2 else SOURCE_PROBE`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.ef224f84.json b/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.e1f70d4f.json
similarity index 55%
rename from tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.ef224f84.json
rename to tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.e1f70d4f.json
index 106bdfb833..9a72b3c72a 100644
--- a/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.ef224f84.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.e1f70d4f.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_stored_ceiling CMP_BOUND ef224f84",
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_stored_ceiling CMP_BOUND e1f70d4f",
   "killed_by": "tests/features.py",
-  "old": "        if np.isfinite(drawn) and np.isfinite(when) and drawn > RUNNING_FLOOR_KW:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if np.isfinite(drawn) and np.isfinite(when) and drawn >= RUNNING_FLOOR_KW:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "        if np.isfinite(drawn) and np.isfinite(when) and drawn > RUNNING_FLOOR_KW and source in (SOURCE_PROBE, SOURCE_SWEEP):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if np.isfinite(drawn) and np.isfinite(when) and drawn >= RUNNING_FLOOR_KW and source in (SOURCE_PROBE, SOURCE_SWEEP):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.GUARD_OFF.ef224f84.json b/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.GUARD_OFF.e1f70d4f.json
similarity index 70%
rename from tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.GUARD_OFF.ef224f84.json
rename to tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.GUARD_OFF.e1f70d4f.json
index b0843d4d29..0577f2bc38 100644
--- a/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.GUARD_OFF.ef224f84.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.GUARD_OFF.e1f70d4f.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_stored_ceiling GUARD_OFF ef224f84",
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_stored_ceiling GUARD_OFF e1f70d4f",
   "killed_by": "tests/features.py",
-  "old": "        if np.isfinite(drawn) and np.isfinite(when) and drawn > RUNNING_FLOOR_KW:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "old": "        if np.isfinite(drawn) and np.isfinite(when) and drawn > RUNNING_FLOOR_KW and source in (SOURCE_PROBE, SOURCE_SWEEP):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
 }
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.BOOLOP.3f1b525a.json b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.BOOLOP.3f1b525a.json
new file mode 100644
index 0000000000..f3a6595d41
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.BOOLOP.3f1b525a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_sweep_pass BOOLOP 3f1b525a",
+  "killed_by": "tests/features.py",
+  "old": "    if rec.origin == ORIGIN_SWEEP and (run is None or rec.at.timestamp() - run.last_s > SWEEP_GAP_MIN * 60.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if rec.origin == ORIGIN_SWEEP or (run is None or rec.at.timestamp() - run.last_s > SWEEP_GAP_MIN * 60.0):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.CMP_BOUND.3f1b525a.json b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.CMP_BOUND.3f1b525a.json
new file mode 100644
index 0000000000..3ccff10d2e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.CMP_BOUND.3f1b525a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_sweep_pass CMP_BOUND 3f1b525a",
+  "killed_by": "tests/features.py",
+  "old": "    if rec.origin == ORIGIN_SWEEP and (run is None or rec.at.timestamp() - run.last_s > SWEEP_GAP_MIN * 60.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if rec.origin == ORIGIN_SWEEP and (run is None or rec.at.timestamp() - run.last_s >= SWEEP_GAP_MIN * 60.0):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.GUARD_OFF.3f1b525a.json b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.GUARD_OFF.3f1b525a.json
new file mode 100644
index 0000000000..422174a00a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.GUARD_OFF.3f1b525a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_sweep_pass GUARD_OFF 3f1b525a",
+  "killed_by": "tests/features.py",
+  "old": "    if rec.origin == ORIGIN_SWEEP and (run is None or rec.at.timestamp() - run.last_s > SWEEP_GAP_MIN * 60.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.9fa5c399.json b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.GUARD_OFF.c38e848f.json
similarity index 50%
rename from tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.9fa5c399.json
rename to tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.GUARD_OFF.c38e848f.json
index dceebea0fe..d6ce2bf159 100644
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.9fa5c399.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.GUARD_OFF.c38e848f.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable GUARD_OFF 9fa5c399",
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_sweep_pass GUARD_OFF c38e848f",
   "killed_by": "tests/features.py",
-  "old": "    if learner_samples < cfg.converged_samples:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "    if run is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=10."
 }
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_sweep_row_at.RETURN_DEL.a5a658fa.json b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_row_at.RETURN_DEL.a5a658fa.json
new file mode 100644
index 0000000000..2295949406
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_row_at.RETURN_DEL.a5a658fa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_sweep_row_at RETURN_DEL a5a658fa",
+  "killed_by": "tests/features.py",
+  "old": "    return row[15] == ORIGIN_SWEEP and row[6] is not None and round(row[6], 3) == round(level_kw, 3)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.GUARD_OFF.d23aa688.json b/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.0a81fe2a.json
similarity index 53%
rename from tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.GUARD_OFF.d23aa688.json
rename to tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.0a81fe2a.json
index f0eb5ba381..7ae9595e05 100644
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.GUARD_OFF.d23aa688.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.0a81fe2a.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._begin_step_phase GUARD_OFF d23aa688",
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold GUARD_OFF 0a81fe2a",
   "killed_by": "tests/features.py",
-  "old": "            if hours is None:",
+  "old": "    if drawn_kw is None:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.8c264f30.json b/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.8c264f30.json
deleted file mode 100644
index d58eecf874..0000000000
--- a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.8c264f30.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold GUARD_OFF 8c264f30",
-  "killed_by": "tests/structure.py",
-  "old": "    if drawn_kw is not None and not (frozen or distorted or defrost) and command is not None and command.written_c <= command.gate_c + GATE_TOLERANCE_K and not planned_draw_runs(dhw, modulation_floor=0.0):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against d5cd003111277faa3f2abd7fbe6c9157d2e48ed7: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/sweep_yield.mean.RETURN_DEL.a475efbe.json b/tests/mutation_ledger/killed_by/draw_range.py/sweep_yield.mean.RETURN_DEL.a475efbe.json
new file mode 100644
index 0000000000..e9a729cbff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/sweep_yield.mean.RETURN_DEL.a475efbe.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:sweep_yield.mean RETURN_DEL a475efbe",
+  "killed_by": "tests/features.py",
+  "old": "            return round(sum(v * n for v, n in cells) / sum(n for _, n in cells), 3) if cells else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_served.RETURN_DEL.416d90ef.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_served.RETURN_DEL.416d90ef.json
deleted file mode 100644
index 199d2a6694..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_served.RETURN_DEL.416d90ef.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_served RETURN_DEL 416d90ef",
-  "killed_by": "tests/structure.py",
-  "old": "    return \"space\" if state_for(coord).frost_holding else _without_block(coord, _share(coord, inp, duty, now), now)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1. Re-keyed by R11-OWNER-FROST-HOLD: `_served` now serves a frost hold as space itself, so its return gained the `\"space\" if state_for(coord).frost_holding else` arm; the same RETURN_DEL re-run on the merged tree took tests/structure.py from rc=0 failed=0 to rc=1 failed=1 (dead_top_level_symbols)."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.4dd771a4.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.4dd771a4.json
deleted file mode 100644
index e46da62d08..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.4dd771a4.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_space_target RETURN_DEL 4dd771a4",
-  "killed_by": "tests/structure.py",
-  "old": "        return _flow_target(inp, duty, now, boosted=boosted, settle=settle)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/pass_origin.GUARD_OFF.60aea822.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/pass_origin.GUARD_OFF.60aea822.json
deleted file mode 100644
index c7783c9bc3..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/pass_origin.GUARD_OFF.60aea822.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:pass_origin GUARD_OFF 60aea822",
-  "killed_by": "tests/features.py",
-  "old": "    if action.get(\"mode\") == \"system_identification\":",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.CLAMP_DROP.b1d752e0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.CLAMP_DROP.b1d752e0.json
deleted file mode 100644
index b326656505..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.CLAMP_DROP.b1d752e0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._begin_step_phase CLAMP_DROP b1d752e0",
-  "killed_by": "tests/features.py",
-  "old": "                max_power_kw * max(cop, 0.1), self.config,",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`max_power_kw * (cop), self.config,`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._end_step.GUARD_OFF.74462097.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._end_step.GUARD_OFF.74462097.json
deleted file mode 100644
index 447f4322b1..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._end_step.GUARD_OFF.74462097.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._end_step GUARD_OFF 74462097",
-  "killed_by": "tests/features.py",
-  "old": "        if self.kind == KIND_PROBE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._finish.GUARD_OFF.74462097.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._finish.GUARD_OFF.74462097.json
deleted file mode 100644
index 16d1e683f1..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._finish.GUARD_OFF.74462097.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._finish GUARD_OFF 74462097",
-  "killed_by": "tests/features.py",
-  "old": "        if self.kind == KIND_PROBE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.BOOLOP.0fa7d482.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.BOOLOP.0fa7d482.json
new file mode 100644
index 0000000000..02fefc3c9d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.BOOLOP.0fa7d482.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.arm BOOLOP 0fa7d482",
+  "killed_by": "tests/harness_headers.py",
+  "old": "        if plant is not None and kind != KIND_FIT:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if plant is not None or kind != KIND_FIT:`) took tests/harness_headers.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.BOOLOP.7aaadeee.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.BOOLOP.7aaadeee.json
deleted file mode 100644
index f78ad480a2..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.BOOLOP.7aaadeee.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.arm BOOLOP 7aaadeee",
-  "killed_by": "tests/features.py",
-  "old": "        if plant is not None and kind == KIND_PROBE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if plant is not None or kind == KIND_PROBE:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=36."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.GUARD_OFF.7aaadeee.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.GUARD_OFF.7aaadeee.json
deleted file mode 100644
index a3e9694763..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.GUARD_OFF.7aaadeee.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.arm GUARD_OFF 7aaadeee",
-  "killed_by": "tests/features.py",
-  "old": "        if plant is not None and kind == KIND_PROBE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.CMP_BOUND.e36b992b.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.CMP_BOUND.e36b992b.json
deleted file mode 100644
index 86e50ff5fc..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.CMP_BOUND.e36b992b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.conditions_met CMP_BOUND e36b992b",
-  "killed_by": "tests/features.py",
-  "old": "            price_horizon is None or not len(price_horizon) or np.ptp(price_horizon) <= 0.0",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`price_horizon is None or not len(price_horizon) or np.ptp(price_horizon) < 0.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.CMP_BOUND.fa6ac820.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.CMP_BOUND.fa6ac820.json
deleted file mode 100644
index a2e011e24c..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.CMP_BOUND.fa6ac820.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.conditions_met CMP_BOUND fa6ac820",
-  "killed_by": "tests/features.py",
-  "old": "            if price > cutoff:",
-  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if price >= cutoff:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.3e47f3cc.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.3e47f3cc.json
deleted file mode 100644
index 0284421222..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.3e47f3cc.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.conditions_met GUARD_OFF 3e47f3cc",
-  "killed_by": "tests/features.py",
-  "old": "        if price_horizon is not None and len(price_horizon):",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.c355b22d.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.c355b22d.json
deleted file mode 100644
index 93bea9d4db..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.c355b22d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.conditions_met GUARD_OFF c355b22d",
-  "killed_by": "tests/features.py",
-  "old": "        if not in_window:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.fa6ac820.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.fa6ac820.json
deleted file mode 100644
index 7057537f4a..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.fa6ac820.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.conditions_met GUARD_OFF fa6ac820",
-  "killed_by": "tests/features.py",
-  "old": "            if price > cutoff:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.RETURN_DEL.f2ae865e.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.RETURN_DEL.f2ae865e.json
deleted file mode 100644
index 192ab4c172..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.RETURN_DEL.f2ae865e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.conditions_met RETURN_DEL f2ae865e",
-  "killed_by": "tests/typing_ruler.py",
-  "old": "        return True, \"ready\"",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_hour_price_refusal.BOOLOP.df0f5456.json b/tests/mutation_ledger/killed_by/sysid.py/_hour_price_refusal.BOOLOP.df0f5456.json
new file mode 100644
index 0000000000..a3a7543dbc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_hour_price_refusal.BOOLOP.df0f5456.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_hour_price_refusal BOOLOP df0f5456",
+  "killed_by": "tests/harness_headers.py",
+  "old": "    return \"electricity is not cheap enough\" if cutoff is not None and price > cutoff else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return \"electricity is not cheap enough\" if cutoff is not None or price > cutoff else None`) took tests/harness_headers.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_hour_price_refusal.BOOLOP.edc942b1.json b/tests/mutation_ledger/killed_by/sysid.py/_hour_price_refusal.BOOLOP.edc942b1.json
new file mode 100644
index 0000000000..0f2f7c6577
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_hour_price_refusal.BOOLOP.edc942b1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_hour_price_refusal BOOLOP edc942b1",
+  "killed_by": "tests/harness_headers.py",
+  "old": "    if needs_spread and (cutoff is None or np.ptp(price_horizon) <= 0.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if needs_spread or (cutoff is None or np.ptp(price_horizon) <= 0.0):`) took tests/harness_headers.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_in_night.RETURN_DEL.7570054a.json b/tests/mutation_ledger/killed_by/sysid.py/_in_night.RETURN_DEL.7570054a.json
new file mode 100644
index 0000000000..dcec0efd44
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_in_night.RETURN_DEL.7570054a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_in_night RETURN_DEL 7570054a",
+  "killed_by": "tests/harness_headers.py",
+  "old": "    return hour >= cfg.start_hour or hour < cfg.end_hour",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/harness_headers.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_sweep_level.GUARD_OFF.32f9d0d0.json b/tests/mutation_ledger/killed_by/sysid.py/_sweep_level.GUARD_OFF.32f9d0d0.json
new file mode 100644
index 0000000000..042b70012b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_sweep_level.GUARD_OFF.32f9d0d0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_sweep_level GUARD_OFF 32f9d0d0",
+  "killed_by": "tests/harness_headers.py",
+  "old": "    if experiment.kind != KIND_SWEEP:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/harness_headers.py from rc=0 failed=0 to rc=1 failed=12."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.GUARD_OFF.b78ae1ee.json b/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.GUARD_OFF.b78ae1ee.json
deleted file mode 100644
index 951117deed..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.GUARD_OFF.b78ae1ee.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:arm_refusal GUARD_OFF b78ae1ee",
-  "killed_by": "tests/features.py",
-  "old": "    if arm_from_config(ident, now, config, plant, learner_samples, draw):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.BOOLOP.160147fc.json b/tests/mutation_ledger/killed_by/sysid.py/armable.BOOLOP.160147fc.json
deleted file mode 100644
index c78d487e27..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.BOOLOP.160147fc.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable BOOLOP 160147fc",
-  "killed_by": "tests/features.py",
-  "old": "        (t for t in (probe.ceiling_since(), probe_run and probe_run.timestamp()) if t),",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`(t for t in (probe.ceiling_since(), probe_run or probe_run.timestamp()) if t),`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.BOOLOP.55d7d1a6.json b/tests/mutation_ledger/killed_by/sysid.py/armable.BOOLOP.55d7d1a6.json
deleted file mode 100644
index 8f3cbee382..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.BOOLOP.55d7d1a6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable BOOLOP 55d7d1a6",
-  "killed_by": "tests/features.py",
-  "old": "    if since is not None and (now.timestamp() - since) / 86400.0 < wait:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if since is not None or (now.timestamp() - since) / 86400.0 < wait:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.14a0382a.json b/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.14a0382a.json
deleted file mode 100644
index ed08781022..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.14a0382a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable CMP_BOUND 14a0382a",
-  "killed_by": "tests/features.py",
-  "old": "        if days is None or days >= cfg.min_days_between_runs:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if days is None or days > cfg.min_days_between_runs:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.55d7d1a6.json b/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.55d7d1a6.json
deleted file mode 100644
index d2f2a5dfc6..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.55d7d1a6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable CMP_BOUND 55d7d1a6",
-  "killed_by": "tests/features.py",
-  "old": "    if since is not None and (now.timestamp() - since) / 86400.0 < wait:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if since is not None and (now.timestamp() - since) / 86400.0 <= wait:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.9fa5c399.json b/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.9fa5c399.json
deleted file mode 100644
index 1503571f5a..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.9fa5c399.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable CMP_BOUND 9fa5c399",
-  "killed_by": "tests/features.py",
-  "old": "    if learner_samples < cfg.converged_samples:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if learner_samples <= cfg.converged_samples:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.14a0382a.json b/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.14a0382a.json
deleted file mode 100644
index 7ea77255a5..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.14a0382a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable GUARD_OFF 14a0382a",
-  "killed_by": "tests/features.py",
-  "old": "        if days is None or days >= cfg.min_days_between_runs:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.55d7d1a6.json b/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.55d7d1a6.json
deleted file mode 100644
index 8cf4f87e54..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.55d7d1a6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable GUARD_OFF 55d7d1a6",
-  "killed_by": "tests/features.py",
-  "old": "    if since is not None and (now.timestamp() - since) / 86400.0 < wait:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.RETURN_DEL.af591f59.json b/tests/mutation_ledger/killed_by/sysid.py/armable.RETURN_DEL.af591f59.json
deleted file mode 100644
index 3a03a5c3b0..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.RETURN_DEL.af591f59.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable RETURN_DEL af591f59",
-  "killed_by": "tests/features.py",
-  "old": "        return None, f\"{why}; the ceiling probe ran {days:.1f} days ago, waiting for the {wait:.0f} day minimum\"",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/survivor_triage/draw_range.py/fold.CMP_BOUND.8c264f30.json b/tests/mutation_ledger/survivor_triage/draw_range.py/fold.CMP_BOUND.8c264f30.json
deleted file mode 100644
index 9ef48a1684..0000000000
--- a/tests/mutation_ledger/survivor_triage/draw_range.py/fold.CMP_BOUND.8c264f30.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold CMP_BOUND 8c264f30",
-  "old": "    if drawn_kw is not None and not (frozen or distorted or defrost) and command is not None and command.written_c <= command.gate_c + GATE_TOLERANCE_K and not planned_draw_runs(dhw, modulation_floor=0.0):",
-  "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 52011c69ae04f8a725c82040669b7c158290f834: CMP_BOUND (`if drawn_kw is not None and not (frozen or distorted or defrost) and command is not None and command.written_c < command.gate_c + GATE_TOLERANCE_K and not planned_draw_runs(dhw, modulation_floor=0.0):`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
-  "verdict": "gap"
-}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/README.md b/README.md
index fe6d779d46..c835c8b16a 100644
--- a/README.md
+++ b/README.md
@@ -522,7 +522,7 @@ Every field and its range is documented in
 
 ### Your first week
 
-- **Immediately.** All 83 entities appear and the first plan is solved within one
+- **Immediately.** All 84 entities appear and the first plan is solved within one
   optimization interval (30 minutes by default). Add the dashboard card and you
   can see what it intends to do.
 - **Day one.** If you want the commissioning step test, first switch on *Allow a
@@ -697,12 +697,13 @@ Heating Schedule, DHW Setpoint Advisor and Plan DHW Heating (next 24 h).
 | Mold Floor Breach | The measured room sits below the mold-safe floor the plan promises | Diagnostic; on when the measured room is below the mold floor by the configured margin (default 0.5 °C), typically because space heating is blocked. `floor_c`, `shortfall_c` and `space_blocked` in attributes |
 | Wood Cheaper Than Heat Pump | Burning wood costs less per kWh than running the heat pump | Disabled by default. Unavailable until the furnace is on, a wood-tank probe is set, external-heat detection or the DHW wood coil is on, type and packing are set, the billed price per m³ is greater than 0 (no silent default), and furnace efficiency is 10–95 %. A usable wood tank alone is not enough. Attributes: `sek_per_kwh` (wood's price per kWh), `cheaper_hour_count`, `cheaper_windows` (today's runs of planned heat-pump steps whose heat costs more than wood's, each a `start` and `end` in local time) and `lighting_start` / `lighting_end` (when to light the furnace: from the wood page's lead time before the first window, never before the plan's current step, to that window's start). On a day with no cheaper window, `cheaper_windows` is empty and both lighting times are empty |
 
-### Buttons (6 total)
+### Buttons (7 total)
 
 | Button | What it does |
 |---|---|
 | Optimize Now | Force an optimization run. Unavailable while one is in flight |
 | Learning Run System Identification | Arm the commissioning step test for the next mild, cheap night. Inert until *Allow a one-off measurement experiment* is enabled on Advanced settings → Self-learning and diagnostics, which is off by default |
+| Learning Measure Power Response | Arm the power-response sweep for the next mild, cheap night: after an hour's settle the heat pump is held at up to five levels across its power range, half an hour each, and the metered draw at each held set-point is recorded. Hot water pauses meanwhile unless the tank falls below the pump's own start temperature. Needs Pump duty control set to Control, a flow or return set-point and a power meter, and the same option as the step test. It changes no setting; the result is in Download diagnostics |
 | Learning Reset Comfort Weight | Undo the revealed-preference tuning |
 | Learning Reset Heat Loss | Return the learned house heat loss scale and lower floor loss ratio to 1.0, so the plan uses the heat loss values in the settings; learning starts again from there. The other learners are left alone |
 | Learning Finalize Debug Collection | End the week of debug data now, so Download diagnostics carries it final. Unavailable unless *Collect a week of debug data* is on and the collection has not already stopped |
diff --git a/custom_components/heatpump_optimizer/button.py b/custom_components/heatpump_optimizer/button.py
index 3e89993361..0c957c6d2c 100644
--- a/custom_components/heatpump_optimizer/button.py
+++ b/custom_components/heatpump_optimizer/button.py
@@ -1,11 +1,12 @@
 """Button entities for Heat Pump Cost Optimizer.
 
-Six momentary actions with no lasting state, which is exactly what a
+Seven momentary actions with no lasting state, which is exactly what a
 ``ButtonEntity`` is for. A switch would have to bounce itself back off, and
 until it did, the UI would imply a state that does not exist:
 
 * "Optimize Now" — run an optimization without waiting for the next interval,
 * "Learning Run System Identification" — arm the commissioning step test,
+* "Learning Measure Power Response" — arm the power-response sweep,
 * "Learning Reset Comfort Weight" — undo the revealed-preference comfort
   tuning,
 * "Learning Reset Heat Loss" — return the learned heat-loss scale and
@@ -13,7 +14,7 @@ until it did, the UI would imply a state that does not exist:
 * "Prediction Accuracy Diagnose Last Interval" — attribute the last
   interval's temperature residual,
 
-and a sixth, "Finalize Debug Collection", which ends the week's collection
+and a seventh, "Finalize Debug Collection", which ends the week's collection
 now and is unavailable unless that option is on.
 
 The runs take real time — an optimization fetches prices and weather and then
@@ -61,6 +62,7 @@ async def async_setup_entry(
     buttons: list[_OptimizerButtonBase] = [
         ForceOptimizationButton(coordinator, entry),
         SystemIdentificationButton(coordinator, entry),
+        PowerResponseSweepButton(coordinator, entry),
         ResetComfortWeightButton(coordinator, entry),
         ResetHeatLossButton(coordinator, entry),
         DiagnoseIntervalButton(coordinator, entry),
@@ -142,6 +144,7 @@ class SystemIdentificationButton(_OptimizerButtonBase):
     """
 
     _attr_entity_category = None
+    _sweep = False
 
     def __init__(
         self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry
@@ -163,7 +166,7 @@ class SystemIdentificationButton(_OptimizerButtonBase):
         the refresh that publishes the armed phase runs off the action, as
         the optimize-now press's does.
         """
-        refused = self.coordinator.arm_system_identification()
+        refused = self.coordinator.arm_system_identification(sweep=self._sweep)
         off_the_action(self, self.coordinator.async_request_refresh())
         if refused == sysid.ARM_REFUSED_DISABLED:
             raise ServiceValidationError(
@@ -181,6 +184,25 @@ class SystemIdentificationButton(_OptimizerButtonBase):
             )
 
 
+class PowerResponseSweepButton(SystemIdentificationButton):
+    """Arm the power-response sweep (R10-DRAW-MAP-EVIDENCE part B).
+
+    The one press that arms a sweep: the system-identification button never
+    picks it. It shares that button's gate and busy state, since one
+    experiment runs at a time, runs on the same kind of night, and refuses
+    a press the same way.
+    """
+
+    _sweep = True
+
+    def __init__(
+        self, coordinator: HeatPumpOptimizerCoordinator, entry: HeatPumpOptimizerConfigEntry
+    ) -> None:
+        _OptimizerButtonBase.__init__(
+            self, coordinator, entry, "power_response_sweep", "learning_measure_power_response"
+        )
+
+
 class ResetComfortWeightButton(_OptimizerButtonBase):
     """Undo the revealed-preference comfort tuning (item 19).
 
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 5eef556e0d..3f4fe58766 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -82,7 +82,6 @@ from .payload import (
     Pv,
     REASON_BOOST,
     REASON_COMFORT_MODE,
-    REASON_SYSTEM_IDENTIFICATION,
     REASON_UNTAGGED,
     Scores,
     SolarForecastStep,
@@ -10782,12 +10781,12 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
     def system_identification_active(self) -> bool:
         return self._sysid.active
 
-    def arm_system_identification(self) -> str | None:
-        """Arm a step-response experiment for the next suitable moment; why not, else ``None``."""
+    def arm_system_identification(self, sweep: bool = False) -> str | None:
+        """Arm an experiment for the next suitable moment (``sweep``: the sweep button's); why not, else ``None``."""
         ctx = getattr(self, "_ctx", self)
         return sysid.arm_refusal(
             self._sysid, dt_util.now(), ctx._config, ctx._thermal_params,
-            self._house_heat_loss_samples, self._accuracy.draw,
+            self._house_heat_loss_samples, self._accuracy.draw, sweep,
         )
 
     async def _run_system_identification(self, prices: np.ndarray) -> None:
@@ -10807,7 +10806,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
                                   evidence=_space_evidence(self, self._commanded_split())),
             getattr(ctx, "_config", None),
             dt_util.now(),
-        )
+        ) or sysid.sweep_hold_reason(self._sysid, lambda: pump_arbiter.sweep_band_k(self.arbiter_inputs()))
         if why is not None:
             self._sysid.stand_down(why)
             return
@@ -10830,22 +10829,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             return
         # The override rides the plan base (#1752), so a later cycle that
         # keeps the plan still actuates the experiment's own command.
-        boost.adopt_plan(self, {
-            **self._current_action,
-            "power": float(override),
-            "power_normalized": float(
-                override / max(ctx._thermal_params.max_electrical_power, 0.1)
-            ),
-            "heat_pump_on": planned_draw_runs(float(override)),
-            "mode": "system_identification",
-            "kind": self._sysid.kind,
-            # T6: the experiment's draw is not the plan's -- booking it under
-            # the overridden plan's reason would say "cheapest hours" or
-            # whatever the plan claimed for this step; the experiment is the
-            # cause and names itself (#2256).
-            "space_reason": REASON_SYSTEM_IDENTIFICATION,
-            "dhw_reason": REASON_SYSTEM_IDENTIFICATION,
-        })
+        boost.adopt_plan(self, sysid.override_action(
+            self._current_action, override, self._sysid.kind, ctx._thermal_params.max_electrical_power))
     def _adopt_system_identification(self) -> None:
         """Seed the passive learners from a completed experiment.
 
diff --git a/custom_components/heatpump_optimizer/draw_range.py b/custom_components/heatpump_optimizer/draw_range.py
index e18f0a5099..1d89bc2490 100644
--- a/custom_components/heatpump_optimizer/draw_range.py
+++ b/custom_components/heatpump_optimizer/draw_range.py
@@ -132,6 +132,16 @@ MAP_COLUMNS = (
 )
 #: The two text columns; every other cell is a number or empty (unread).
 _MAP_TEXT = ("origin", "duty")
+#: The origin of a pass the power-response sweep commanded
+#: (``pump_arbiter.pass_origin`` decides it; ``fold`` routes on it), and the
+#: two sources of a ceiling-store sample: the ceiling probe, or a sweep's
+#: band-top level.
+ORIGIN_SWEEP = "sweep"
+SOURCE_PROBE = "probe"
+SOURCE_SWEEP = ORIGIN_SWEEP
+#: Sweep passes further apart than this are two sweeps, minutes: a sweep's
+#: passes are a minute apart, and its hot-water stand-down keeps the origin.
+SWEEP_GAP_MIN = SEGMENT_MAX_MIN
 
 
 @dataclass(frozen=True)
@@ -216,6 +226,10 @@ class MapRows:
     rows: Deque[tuple[Any, ...]] = field(default_factory=lambda: deque(maxlen=MAP_ROWS))
     open: list[PassRecord] = field(default_factory=list)
     closed: Deque[tuple[Any, ...]] = field(default_factory=lambda: deque(maxlen=MAP_ROWS))
+    #: A sweep pass arrived since the last commit (``commit_runs`` reads and clears it).
+    sweep_seen: bool = False
+    #: The last sweep's record (``SweepRun``); persisted beside the rows.
+    sweep: "SweepRun | None" = None
 
     def _close(self) -> None:
         row = _segment_row(self.open) if self.open else None
@@ -228,6 +242,8 @@ class MapRows:
         if rec is None:
             self._close()
             return
+        self.sweep = _sweep_pass(self.sweep, rec)
+        self.sweep_seen = self.sweep_seen or rec.origin == ORIGIN_SWEEP
         stopped = rec.defrost or rec.drawn_kw is None or rec.drawn_kw <= RUNNING_FLOOR_KW
         first = self.open[0] if self.open else None
         if stopped or first is None or first.run_key() != rec.run_key() or (
@@ -239,17 +255,133 @@ class MapRows:
             return  # one pass a minute: a listener's extra pass weighs nothing
         self.open.append(rec)
 
-    def commit_runs(self, keep: bool) -> None:
+    def commit_runs(self, keep: bool) -> bool:
         """The next fold's commit: the closed space-only runs become rows,
-        unless ``keep`` is False (the interval was frozen or distorted)."""
+        unless ``keep`` is False (the interval was frozen or distorted).
+        Returns whether a sweep pass arrived since the last commit: the
+        interval now folding is then a sweep's."""
         if keep:
             self.rows.extend(r for r in self.closed if r[-1] == "space")
         self.closed.clear()
+        sweep, self.sweep_seen = self.sweep_seen, False
+        return sweep
 
     def as_columns(self) -> dict[str, str]:
         return {name: ",".join(_cell(r[i]) for r in self.rows) for i, name in enumerate(MAP_COLUMNS)}
 
 
+@dataclass
+class SweepRun:
+    """One power-response sweep as its passes showed it: when it started,
+    the last pass, the energy metered between its passes, and each level it
+    commanded as ``(level_kw, band_low_kw, band_high_kw, written_c)``.
+
+    The levels are kept apart from the rows because a level whose compressor
+    never ran steadily leaves no row, and the yield must show it as a level
+    with no steady minutes (``sweep_yield``).
+    """
+
+    start_s: float
+    last_s: float
+    kwh: float = 0.0
+    levels: list[tuple[float, float, float, float]] = field(default_factory=list)
+    #: The last sweep pass's meter reading while the sweep is still running
+    #: (the next pass closes its minute); never persisted.
+    open_kw: float | None = None
+
+    def take_pass(self, rec: PassRecord) -> None:
+        """Fold one pass, the sweep's or the one that ends it.
+
+        The energy is each sweep pass's meter reading held until the next
+        pass, whatever the duty, so a hot-water stand-down's draw is in it:
+        it is what the sweep cost, not what its levels drew.
+        """
+        at = rec.at.timestamp()
+        if self.open_kw is not None and at - self.last_s <= SWEEP_GAP_MIN * 60.0:
+            # A pass stamped behind the last one held its reading for no time.
+            self.kwh += self.open_kw * max(at - self.last_s, 0.0) / 3600.0
+        if rec.origin != ORIGIN_SWEEP:
+            self.open_kw = None
+            return
+        self.last_s, self.open_kw = max(at, self.last_s), rec.drawn_kw
+        level = _level_of(rec)
+        if level is not None and all(seen[0] != level[0] for seen in self.levels):
+            self.levels.append(level)
+
+    def as_dict(self) -> dict[str, Any]:
+        return {"start_s": self.start_s, "last_s": self.last_s, "kwh": round(self.kwh, 4),
+                "levels": [list(level) for level in self.levels]}
+
+
+def _level_of(rec: PassRecord) -> tuple[float, float, float, float] | None:
+    """A sweep pass's ``(level_kw, band_low_kw, band_high_kw, written_c)``,
+    or ``None`` where it held no level: another duty, or the map unread."""
+    if rec.duty != "space" or rec.level_kw is None or rec.band_low_kw is None or rec.band_high_kw is None:
+        return None
+    return rec.level_kw, rec.band_low_kw, rec.band_high_kw, rec.written_c
+
+
+def _sweep_pass(run: SweepRun | None, rec: PassRecord) -> SweepRun | None:
+    """The sweep on record after one pass: a sweep pass joins ``run``, or
+    opens a new one after ``SWEEP_GAP_MIN``; any other pass ends the running one."""
+    if rec.origin == ORIGIN_SWEEP and (run is None or rec.at.timestamp() - run.last_s > SWEEP_GAP_MIN * 60.0):
+        run = SweepRun(rec.at.timestamp(), rec.at.timestamp())
+    if run is not None:
+        run.take_pass(rec)
+    return run
+
+
+def _stored_sweep(raw: Any) -> SweepRun | None:
+    """A stored record's last sweep, or ``None`` where it does not read whole."""
+    try:
+        levels = [(float(kw), float(low), float(high), float(c)) for kw, low, high, c in raw["levels"]]
+        run = SweepRun(float(raw["start_s"]), float(raw["last_s"]), float(raw["kwh"]), levels)
+    except (TypeError, ValueError, OverflowError, KeyError):
+        return None  # a level of any other length does not unpack
+    numbers = [run.start_s, run.last_s, run.kwh, *(v for level in levels for v in level)]
+    return run if bool(np.isfinite(numbers).all()) else None
+
+
+def _sweep_row_at(row: tuple[Any, ...], level_kw: float) -> bool:
+    """A sweep's row at one level, kW, to a stored cell's three decimals."""
+    return row[15] == ORIGIN_SWEEP and row[6] is not None and round(row[6], 3) == round(level_kw, 3)
+
+
+def sweep_rows_at(draw: "DrawRange | None", level_kw: float) -> int:
+    """How many sweep rows ``draw`` holds for one level, kW."""
+    return sum(1 for r in (() if draw is None else draw.map.rows) if _sweep_row_at(r, level_kw))
+
+
+def sweep_yield(draw: "DrawRange") -> dict[str, Any] | None:
+    """The last sweep's yield, or ``None`` with none on record.
+
+    Per commanded level, in run order: its fraction of the band, the
+    set-point held for it, and over its rows since the sweep started the
+    steady minutes with their drawn and inlet means (minute-weighted). A
+    level that kept no steady run reads zero minutes and no means: a
+    collapsed sweep shows as such levels, never as points. ``metered_kwh``
+    is the meter over the whole sweep (``_sweep_pass``).
+    """
+    run = draw.map.sweep
+    if run is None:
+        return None
+    levels = []
+    for level_kw, low_kw, high_kw, written_c in run.levels:
+        rows = [r for r in draw.map.rows if _sweep_row_at(r, level_kw) and r[0] >= run.start_s // 60]
+        minutes = sum(r[1] for r in rows)
+
+        def mean(col: int) -> float | None:
+            cells = [(r[col], r[1]) for r in rows if r[col] is not None]
+            return round(sum(v * n for v, n in cells) / sum(n for _, n in cells), 3) if cells else None
+
+        levels.append({
+            "fraction": round((level_kw - low_kw) / (high_kw - low_kw), 3) if high_kw > low_kw else None,
+            "level_kw": round(level_kw, 3), "held_c": written_c, "steady_minutes": minutes,
+            "drawn_mean_kw": mean(13), "inlet_mean_c": mean(10),
+        })
+    return {"started_s": run.start_s, "metered_kwh": round(run.kwh, 3), "levels": levels}
+
+
 def _stored_map(data: Any) -> MapRows:
     """A stored record's map rows; a record without them reads empty.
 
@@ -258,6 +390,7 @@ def _stored_map(data: Any) -> MapRows:
     and are all dropped; a row with an unreadable number is dropped alone.
     """
     out = MapRows()
+    out.sweep = _stored_sweep(data.get("sweep")) if isinstance(data, dict) else None
     raw = data.get("map_rows") if isinstance(data, dict) else None
     cols = [raw.get(name) if isinstance(raw, dict) else None for name in MAP_COLUMNS]
     split = [c.split(",") for c in cols if isinstance(c, str)]
@@ -323,12 +456,13 @@ class DrawRange:
     commands_known: bool = True
     #: Metered draw while the held set-point was the gate, oldest first.
     idle: Deque[float] = field(default_factory=lambda: deque(maxlen=IDLE_WINDOW))
-    #: ``(drawn_kw, epoch_s)`` per ceiling-store sample, oldest first: one
-    #: interval the experiment commanded at the ceiling. The timestamps are
-    #: the run delimiter and the probe's persisted clock. Not keyed to
+    #: ``(drawn_kw, epoch_s, source)`` per ceiling-store sample, oldest first:
+    #: one interval an experiment commanded at the ceiling, by the ceiling
+    #: probe or a sweep's band-top level (``SOURCE_*``). The timestamps are
+    #: the run delimiter and, the probe's alone, its persisted clock. Not keyed to
     #: ``config``: the store meters the pump at the ceiling set-point, which
     #: the configured power range does not set, so a reconfiguration keeps it.
-    ceiling: Deque[tuple[float, float]] = field(
+    ceiling: Deque[tuple[float, float, str]] = field(
         default_factory=lambda: deque(maxlen=CEILING_WINDOW)
     )
     #: Overdraws of the learned top since the store's newest sample.
@@ -354,6 +488,12 @@ class DrawRange:
         """The newest ceiling-store sample's epoch seconds, or ``None``."""
         return self.ceiling[-1][1] if self.ceiling else None
 
+    def probe_since(self) -> float | None:
+        """The newest PROBE sample's epoch seconds, or ``None``: the ceiling
+        probe's clock (``sysid.armable``), which a sweep's sample never moves.
+        The learned top's lapse and the solve band read ``ceiling_since``."""
+        return max((t for _, t, source in self.ceiling if source == SOURCE_PROBE), default=None)
+
     def learned_max_kw(self, now_s: float) -> float | None:
         """The ceiling store's median draw, kW: the learned top, raw.
 
@@ -372,7 +512,7 @@ class DrawRange:
         return self._ceiling_median()
 
     def _ceiling_median(self) -> float:
-        return float(np.median([d for d, _ in self.ceiling]))
+        return float(np.median([d for d, *_ in self.ceiling]))
 
     def takes_ceiling(self, drawn_kw: float, command: Any) -> bool:
         """An experiment's interval is store evidence: the ceiling written
@@ -384,9 +524,9 @@ class DrawRange:
             and drawn_kw > self.above_idle_kw()
         )
 
-    def observe_ceiling(self, drawn_kw: float, when_s: float) -> None:
+    def observe_ceiling(self, drawn_kw: float, when_s: float, source: str = SOURCE_PROBE) -> None:
         """Fold one ceiling-commanded experiment interval into the store."""
-        self.ceiling.append((float(drawn_kw), float(when_s)))
+        self.ceiling.append((float(drawn_kw), float(when_s), source))
         self.overdraws = 0
 
     def _overdrawn(self, drawn_kw: float, command: tuple[float, float] | None) -> None:
@@ -547,12 +687,14 @@ class DrawRange:
             # Absent, not null, on a store-only record: nothing keyed it yet.
             **({} if self.config is None else {"config": list(self.config)}),
             "idle": [round(v, 3) for v in self.idle],
-            "ceiling": [[round(d, 3), t] for d, t in self.ceiling],
+            # A probe's row keeps its two cells: a store with no sweep is unchanged.
+            "ceiling": [[round(d, 3), t] + ([] if source == SOURCE_PROBE else [source]) for d, t, source in self.ceiling],
             "overdraws": self.overdraws,
             "floor_since": self.floor_since,
             **({} if self.floor_kw is None else {"floor_kw": self.floor_kw}),
             # Absent with no rows: a store that never kept one is unchanged.
             **({"map_rows": self.map.as_columns()} if self.map.rows else {}),
+            **({} if self.map.sweep is None else {"sweep": self.map.sweep.as_dict()}),
         }
 
     @classmethod
@@ -648,8 +790,9 @@ def _stored_idle(raw: Any) -> list[float]:
     ]
 
 
-def _stored_ceiling(data: Any) -> list[tuple[float, float]]:
-    """The readable ceiling-store rows of a stored record; a bad one is dropped."""
+def _stored_ceiling(data: Any) -> list[tuple[float, float, str]]:
+    """The readable ceiling-store rows of a stored record; a bad one is dropped.
+    A row of two cells, as stored before the source was, is the probe's."""
     raw = data.get("ceiling") if isinstance(data, dict) else None
     rows = []
     for entry in raw if isinstance(raw, list) else ():
@@ -657,8 +800,9 @@ def _stored_ceiling(data: Any) -> list[tuple[float, float]]:
             drawn, when = float(entry[0]), float(entry[1])
         except (TypeError, ValueError, OverflowError, IndexError, KeyError):
             continue
-        if np.isfinite(drawn) and np.isfinite(when) and drawn > RUNNING_FLOOR_KW:
-            rows.append((drawn, when))
+        source = entry[2] if len(entry) > 2 else SOURCE_PROBE
+        if np.isfinite(drawn) and np.isfinite(when) and drawn > RUNNING_FLOOR_KW and source in (SOURCE_PROBE, SOURCE_SWEEP):
+            rows.append((drawn, when, source))
     return rows
 
 
@@ -858,6 +1002,17 @@ def is_running_space(
     )
 
 
+def is_idle_reading(dhw_kw: float, command: Any, *, blocked: bool) -> bool:
+    """One interval's meter reading is an idle reading: the held set-point
+    was the gate and no hot water was asked, with nothing ``blocked`` on the
+    meter (a freeze, a distortion or a defrost)."""
+    return (
+        not blocked and command is not None
+        and command.written_c <= command.gate_c + GATE_TOLERANCE_K
+        and not planned_draw_runs(dhw_kw, modulation_floor=0.0)
+    )
+
+
 def fold(
     draw: DrawRange,
     drawn_kw: float | None,
@@ -893,19 +1048,26 @@ def fold(
     First, whatever this interval: the map runs closed since the last fold
     become rows (``MapRows.commit_runs``) unless ``frozen`` or ``distorted``;
     they never reach the window.
+
+    A sweep's interval is one any of whose passes the sweep commanded
+    (``MapRows.commit_runs`` says so). It is the one place decided here to
+    feed the map rows. It also feeds the ceiling store where it ``takes_ceiling``
+    (its band-top level, the probe's command exactly). It feeds nothing else: never the window,
+    whose latch and draw-floor judgement read the plan's asks, and never an
+    idle reading.
     """
     space, dhw = split
-    draw.map.commit_runs(keep=not (frozen or distorted))
-    if drawn_kw is not None and not (frozen or distorted or defrost) and command is not None and command.written_c <= command.gate_c + GATE_TOLERANCE_K and not planned_draw_runs(dhw, modulation_floor=0.0):
+    sweep = draw.map.commit_runs(keep=not (frozen or distorted))
+    if drawn_kw is None:
+        return
+    if not sweep and is_idle_reading(dhw, command, blocked=frozen or distorted or defrost):
         draw.observe_idle(drawn_kw)
-    if drawn_kw is None or not is_running_space(
-        drawn_kw, space, dhw, frozen=frozen, distorted=distorted, defrost=defrost
-    ):
+    if not is_running_space(drawn_kw, space, dhw, frozen=frozen, distorted=distorted, defrost=defrost):
         return
     if experiment_s is not None and draw.takes_ceiling(drawn_kw, command):
         if not ceiling_frozen:
-            draw.observe_ceiling(drawn_kw, experiment_s)
-    else:
+            draw.observe_ceiling(drawn_kw, experiment_s, SOURCE_SWEEP if sweep else SOURCE_PROBE)
+    elif not sweep:
         draw.observe(
             drawn_kw, space, params.min_electrical_power, params.max_electrical_power,
             None if command is None else (command.written_c, command.ceiling_c),
@@ -951,6 +1113,7 @@ def diagnostics_view(
     view["effective_min_kw"] = None if effective is None else round(effective[0], 3)
     view["effective_max_kw"] = None if effective is None else round(effective[1], 3)
     view["learned_max_kw"] = None if learned is None else round(learned, 3)
+    view["last_sweep"] = sweep_yield(draw)
     return view
 
 
diff --git a/custom_components/heatpump_optimizer/icons.json b/custom_components/heatpump_optimizer/icons.json
index 7966686ffa..64c821923e 100644
--- a/custom_components/heatpump_optimizer/icons.json
+++ b/custom_components/heatpump_optimizer/icons.json
@@ -40,6 +40,9 @@
       "learning_finalize_debug": {
         "default": "mdi:bug-check"
       },
+      "learning_measure_power_response": {
+        "default": "mdi:stairs"
+      },
       "learning_reset_comfort_weight": {
         "default": "mdi:restore"
       },
diff --git a/custom_components/heatpump_optimizer/pump_arbiter.py b/custom_components/heatpump_optimizer/pump_arbiter.py
index 2bcde8119e..898d7ee2be 100644
--- a/custom_components/heatpump_optimizer/pump_arbiter.py
+++ b/custom_components/heatpump_optimizer/pump_arbiter.py
@@ -195,7 +195,7 @@ from .plan_step import PLAN_STEP_MINUTES, plan_step_index, plan_step_start
 from .drift import utc_elapsed_seconds, utc_shift
 from .drift import stored_instant
 from .store import QuarantiningStore, load_mapping
-from .sysid import KIND_PROBE
+from .sysid import KIND_PROBE, KIND_SWEEP
 from .thermal_model import (
     configured_flow_heat_c,
     dhw_start_below_c,
@@ -299,11 +299,11 @@ FEEDBACK_STOP_MARGIN_K = 0.2
 #: so the loop's lowest write is the gate plus one entity step (I2).
 FEEDBACK_GATE_CLEAR_K = 0.01
 #: Where a pass's space write came from (:func:`pass_origin`, the one place
-#: it is decided), the origin column of ``draw_range``'s map rows. The values
-#: are the plan's level mapped open-loop; the feedback loop's start-hold
-#: (today's target) and its moved target; a boost's ceiling; the gate of a
-#: step that does not heat; the baseline's hold; the experiment's fit or
-#: ceiling probe.
+#: it is decided). This is the origin column of ``draw_range``'s map rows.
+#: The values are: the plan's level mapped open-loop; the feedback loop's start-hold (today's target)
+#: and its moved target; a boost's ceiling. Then the gate of a step that does
+#: not heat, and the baseline's hold. Last the experiment's fit, ceiling
+#: probe or power-response sweep.
 ORIGIN_PLAN = "plan"
 ORIGIN_FEEDBACK_START = "feedback_start"
 ORIGIN_FEEDBACK = "feedback"
@@ -312,6 +312,8 @@ ORIGIN_GATE = "gate"
 ORIGIN_HOLD = "hold"
 ORIGIN_FIT = "fit"
 ORIGIN_PROBE = "probe"
+ORIGIN_SWEEP = draw_range.ORIGIN_SWEEP
+_EXPERIMENT_ORIGINS = {KIND_PROBE: ORIGIN_PROBE, KIND_SWEEP: ORIGIN_SWEEP}
 
 
 @dataclass(frozen=True)
@@ -393,6 +395,9 @@ class ArbiterState:
     cooling_asked: bool = False
     #: The last Control pass on a flow set-point (:func:`_pass_record`); never persisted.
     last_pass: draw_range.PassRecord | None = None
+    #: The floor set-point a sweep's levels are mapped on, read at its first
+    #: pass (:func:`_hold_sweep`); ``None`` outside a sweep. Never persisted.
+    sweep_floor_c: float | None = None
     #: ``frost_hold``'s, never persisted: whether an OFF is held (read here), and its own record (``frost_hold.FrostRecord``).
     frost_holding: bool = False
     frost: Any = None
@@ -635,7 +640,7 @@ def _planned_room(
 
 def _space_target(
     inp: ArbiterInputs, result: Any, now: datetime, duty: str | None, *, boosted: bool,
-    settle: flow_anchor.Served | None = None,
+    sweep_floor_c: float | None = None, settle: flow_anchor.Served | None = None,
 ) -> float | None:
     """The plan's own space set-point for ``duty``; see :func:`_flow_target`.
 
@@ -644,7 +649,7 @@ def _space_target(
     entity = _entities(inp.config)["space_setpoint"]
     if _flow_unit(inp.config):
         log_held(inp.hass, f"space_target_flow_declared:{entity}", False)
-        return _flow_target(inp, duty, now, boosted=boosted, settle=settle)
+        return _flow_target(inp, duty, now, boosted=boosted, sweep_floor_c=sweep_floor_c, settle=settle)
     room = _planned_room(result, now)
     low = setpoint_range_c(inp.hass, entity)[0]
     # An "indoor" entity that cannot hold the room target is a flow
@@ -901,7 +906,7 @@ def _boost_ceiling_c(inp: ArbiterInputs) -> float | None:
 
 def _flow_target(
     inp: ArbiterInputs, duty: str | None, now: datetime, *, boosted: bool = False,
-    settle: flow_anchor.Served | None = None,
+    sweep_floor_c: float | None = None, settle: flow_anchor.Served | None = None,
 ) -> float | None:
     """A flow set-point per duty: heat, gate, or the fallback's hold.
 
@@ -917,7 +922,9 @@ def _flow_target(
     lower level. Under a boost (``boosted``) with a ceiling to write
     (:func:`_boost_ceiling_c`), the level is the band top and the ceiling
     that one, so a boost writes it on every step: at the band top the level
-    formula gives the ceiling exactly.
+    formula gives the ceiling exactly. Through a power-response sweep the
+    floor is the one its first pass read (``sweep_floor_c``,
+    :func:`_hold_sweep`), not the inlet's now.
     With no inlet reading the floor is the rated :data:`FLOW_HOLD_C`, in
     return terms on a return target (:func:`_as_target`), as is the
     fallback's hold below. A fixed ceiling never cycles, and a sub-minimum
@@ -926,7 +933,7 @@ def _flow_target(
     the rated :data:`FLOW_HOLD_C`, or the curve where that is higher.
     """
     if duty in ("space", "both"):
-        m = _map_inputs(inp, now, boosted, settle)
+        m = _map_inputs(inp, now, boosted, sweep_floor_c, settle)
         return _bounded(
             inp,
             "space_setpoint",
@@ -963,10 +970,12 @@ class MapInputs(NamedTuple):
 
 
 def _map_inputs(
-    inp: ArbiterInputs, now: datetime, boosted: bool, settle: flow_anchor.Served | None = None,
+    inp: ArbiterInputs, now: datetime, boosted: bool, sweep_floor_c: float | None = None,
+    settle: flow_anchor.Served | None = None,
 ) -> MapInputs:
     """The level, band, heat ceiling and floor a heating step maps, read once
     for the write (:func:`_flow_target`) and the pass record (:func:`_pass_record`).
+    ``sweep_floor_c``: the floor a sweep holds, in place of the inlet's now.
 
     ``settle``: the served record (:func:`_settle`), whose swap anchors the floor (:mod:`.flow_anchor`)."""
     p_min, p_max = _band_kw(inp)
@@ -976,12 +985,18 @@ def _map_inputs(
     live = _flow_inlet_c(inp)
     anchor = live if settle is None else settle.anchor_c(
         live, _flow_inlet_c(inp, flow_anchor.SPACE_SIDE_KEYS), now, FEEDBACK_START_HOLD, timedelta(minutes=LEASE_MINUTES))
-    floor_c = min(_or_hold(modulation_floor_flow_c(
-        c, _gate_c(inp), start_flow_min_lift_k(inp.config, getattr(inp.state, "space_start_hysteresis_k", None)),
-    ), inp.config) for c in (live, anchor))
+    floor_c = min(_floor_on_c(inp, c) for c in (live, anchor)) if sweep_floor_c is None else sweep_floor_c
     return MapInputs(_level_kw(inp, now, boost_c is not None), p_min, p_max, heat_c, floor_c, boost_c is not None)
 
 
+def _floor_on_c(inp: ArbiterInputs, inlet_c: float | None) -> float:
+    """The modulation floor's set-point on ``inlet_c``, °C: it (or the gate) plus the minimum lift; no read, the hold."""
+    return _or_hold(modulation_floor_flow_c(
+        inlet_c, _gate_c(inp),
+        start_flow_min_lift_k(inp.config, getattr(inp.state, "space_start_hysteresis_k", None)),
+    ), inp.config)
+
+
 def _feedback_on(inp: ArbiterInputs, duty: str | None, now: datetime, boosts: Any) -> bool:
     """Whether this pass's water target (the caller's water unit) is the loop's.
 
@@ -1274,8 +1289,12 @@ def desired(coord: Any, inp: ArbiterInputs, duty: str | None, now: datetime, *,
     silent = _silent_target(coord, inp, now)
     duty = _disinfecting(inp, duty)
     mode = _mode_for(inp, duty)
-    space = _hold_floor_c(inp) if frost else _space_target(inp, result, now, duty, boosted=_boosted(coord, inp, now),  # indoor: maybe no coordinator
-                                                         settle=_settle(state_for(coord) if _flow_unit(inp.config) else None, inp))
+    # A water set-point's state only: an indoor one maps no level, and a
+    # caller may hand no coordinator for it.
+    space = _hold_floor_c(inp) if frost else _space_target(
+        inp, result, now, duty, boosted=_boosted(coord, inp, now),
+        sweep_floor_c=state_for(coord).sweep_floor_c if _flow_unit(inp.config) else None,
+        settle=_settle(state_for(coord) if _flow_unit(inp.config) else None, inp))
     if _flow_unit(inp.config) and not frost:
         space = _feedback(state_for(coord), inp, now, space, _feedback_on(inp, duty, now, boost.held_for(coord)))
     if duty == "space" and mode != pump_mode.MODE_HEAT:
@@ -1309,11 +1328,11 @@ def pass_origin(inp: ArbiterInputs, duty: str | None, boost_on: bool, run: Feedb
 
     ``duty`` is the duty served, ``boost_on`` whether a boost's ceiling was
     mapped (:attr:`MapInputs.boost`), ``run`` the feedback loop's run after
-    this pass's :func:`_feedback`. The experiment's action names its kind.
+    this pass's :func:`_feedback`. The experiment's action names its kind
+    (:func:`_experiment_kind`), whatever duty the pass served.
     """
-    action = inp.action or {}
-    if action.get("mode") == "system_identification":
-        return ORIGIN_PROBE if action.get("kind") == KIND_PROBE else ORIGIN_FIT
+    if (kind := _experiment_kind(inp)) is not None:
+        return _EXPERIMENT_ORIGINS.get(kind, ORIGIN_FIT)
     if duty not in ("space", "both"):
         return ORIGIN_HOLD if duty is None else ORIGIN_GATE
     if boost_on:
@@ -1324,6 +1343,39 @@ def pass_origin(inp: ArbiterInputs, duty: str | None, boost_on: bool, run: Feedb
     return ORIGIN_FEEDBACK_START if held_start else ORIGIN_FEEDBACK
 
 
+def _experiment_kind(inp: ArbiterInputs) -> str | None:
+    """The kind the experiment's action names (``sysid.KIND_*``; an action
+    naming none is the fit's), or ``None`` when the action is not the experiment's."""
+    action = inp.action or {}
+    if action.get("mode") != "system_identification":
+        return None
+    return str(action.get("kind") or "")
+
+
+def _hold_sweep(held: ArbiterState, inp: ArbiterInputs) -> None:
+    """Through a power-response sweep, hold the floor its levels map on.
+
+    Read once, at the sweep's first pass, so every level maps to one
+    set-point however the water warms under it. Mapped on the inlet of each
+    pass, a level wrote a set-point a minute, and later levels collapsed onto
+    the ceiling (``dev/audit/harnesses/draw_map_sweep.py``, ``yield``). Any
+    pass whose action is not a sweep's forgets it, so a finished, aborted or
+    stood-down sweep leaves no set-point in force.
+    """
+    if _experiment_kind(inp) != KIND_SWEEP:
+        held.sweep_floor_c = None
+    elif held.sweep_floor_c is None:
+        held.sweep_floor_c = _floor_on_c(inp, _flow_inlet_c(inp))
+
+
+def sweep_band_k(inp: ArbiterInputs) -> float | None:
+    """The heating ceiling less the floor set-point a level maps on now, K;
+    ``None`` where no flow set-point is driven. What ``sysid`` gates a sweep on."""
+    if not flow_setpoint_driven(inp.config):
+        return None
+    return _heat_ceiling_c(inp.config) - _floor_on_c(inp, _flow_inlet_c(inp))
+
+
 def _note_served(held: ArbiterState, inp: ArbiterInputs, served: str | None, now: datetime) -> None:
     """Hand :func:`flow_anchor.note` this commanding pass: its duty, its inlet and its metered power."""
     held.served = flow_anchor.note(
@@ -1349,7 +1401,7 @@ def _pass_record(held: ArbiterState, inp: ArbiterInputs, duty: str | None, boost
     command = _flow_command(inp, held)
     if command is None:
         return None
-    m = _map_inputs(inp, now, boosted, _settle(held, inp))
+    m = _map_inputs(inp, now, boosted, held.sweep_floor_c, _settle(held, inp))
     return draw_range.PassRecord(
         now, command.written_c, command.gate_c, command.ceiling_c, m.floor_c,
         m.level_kw, finite_float(m.low_kw), finite_float(m.high_kw), m.heat_c,
@@ -1413,10 +1465,7 @@ def _planned_duty(coord: Any, inp: ArbiterInputs, now: datetime) -> str | None:
         return None
     experiment = _experiment_kw(inp)
     if experiment is not None:
-        # The experiment's own step, by the rule that books its
-        # ``heat_pump_on``: heating while it injects, the gate while it does
-        # not. Space only -- a hot-water charge would share the meter.
-        return "space" if planned_draw_runs(experiment) else "idle"
+        return _experiment_duty(inp, experiment)
     held = boost.held_for(coord)
     result = None if inp.plan_stale else inp.plan
     duty = None if result is None else step_duty(result, now)
@@ -1429,6 +1478,25 @@ def _planned_duty(coord: Any, inp: ArbiterInputs, now: datetime) -> str | None:
     return "both" if space and dhw else "space" if space else "dhw"
 
 
+def _experiment_duty(inp: ArbiterInputs, experiment_kw: float) -> str:
+    """The duty an experiment's pass serves.
+
+    Its own step, by the rule that books its ``heat_pump_on``: heating while
+    it injects, the gate while it does not. Space only -- a hot-water charge
+    would share the meter. A sweep runs for hours, so it alone stands down
+    for a pass on which the pump's own tank thermostat would start a charge
+    (:func:`_sweep_tank_cold`).
+    """
+    return "dhw" if _sweep_tank_cold(inp) else ("space" if planned_draw_runs(experiment_kw) else "idle")
+
+
+def _sweep_tank_cold(inp: ArbiterInputs) -> bool:
+    """A sweep's pass with the tank below the pump's hot-water start
+    temperature (:func:`_dhw_start_below_c`; never with none read)."""
+    tank, below = finite_float(getattr(inp.state, "dhw_temperature", None)), _dhw_start_below_c(inp)
+    return _experiment_kind(inp) == KIND_SWEEP and tank is not None and below is not None and tank < below
+
+
 def _without_block(coord: Any, duty: str | None, now: datetime) -> str | None:
     """Drop a blocked duty. No block leaves ``duty`` unchanged, including None."""
     held = boost.held_for(coord)
@@ -1911,6 +1979,7 @@ async def _arbitrate(coord: Any, held: ArbiterState, inp: ArbiterInputs, mode: s
     await _adopt(inp, coord.entry, held, now)
     hold(coord, now)
     served = _served(coord, inp, duty, now)
+    _hold_sweep(held, inp)
     _note_served(held, inp, served, now)
     await _command(coord, inp, desired(coord, inp, served, now, frost=held.frost_holding), now)
     boosted = _boosted(coord, inp, now)
@@ -1925,8 +1994,9 @@ def _step_duty(coord: Any, held: ArbiterState, inp: ArbiterInputs, now: datetime
 
 def _served(coord: Any, inp: ArbiterInputs, duty: str | None, now: datetime) -> str | None:
     """The duty this pass serves: a both step's share, its block dropped again; a frost
-    hold is space past any block (it protects the unit)."""
-    return "space" if state_for(coord).frost_holding else _without_block(coord, _share(coord, inp, duty, now), now)
+    hold is space past any block (it protects the unit); a sweep's hot-water stand-down keeps ``duty`` (#3859)."""
+    return "space" if state_for(coord).frost_holding else _without_block(
+        coord, duty if _sweep_tank_cold(inp) else _share(coord, inp, duty, now), now)
 
 
 async def _lead_mode(coord: Any, on: bool) -> None:
@@ -1959,7 +2029,7 @@ def _share(coord: Any, inp: ArbiterInputs, duty: str | None, now: datetime) -> s
 
     Heating + DHW leaves the split to the pump's own two thermostats (tvofi,
     2026-09-27). The share is the step's hot-water power over its total.
-    A boost, a block, a disinfection hold or a non-plan mode keeps ``duty``.
+    A boost, block, disinfection hold or non-plan mode keeps ``duty`` (a sweep's stand-down: :func:`_served`).
     """
     held = boost.held_for(coord)
     i = plan_step_index(inp.plan, now)
diff --git a/custom_components/heatpump_optimizer/store.py b/custom_components/heatpump_optimizer/store.py
index 9d43b668a4..51f1df91d1 100644
--- a/custom_components/heatpump_optimizer/store.py
+++ b/custom_components/heatpump_optimizer/store.py
@@ -337,6 +337,11 @@ _ACCURACY: dict[str, Domain | str] = {
     # its interval's start in epoch seconds, and the overdraws since.
     "draw/ceiling/#/0": _RUNNING_KW._replace(whole=_DRAW_ROW),
     "draw/ceiling/#/1": _R._replace(whole=_DRAW_ROW),
+    # R10-DRAW-MAP-EVIDENCE part B: a sweep's band-top sample names itself in
+    # a third cell (a probe's row keeps two), and the last sweep's record.
+    "draw/ceiling/#/2": _TEXT._replace(whole=_DRAW_ROW),
+    "draw/sweep/start_s": _R, "draw/sweep/last_s": _R, "draw/sweep/kwh": _Z,
+    "draw/sweep/levels/#/#": _R,
     "draw/overdraws": _COUNT,
     # An unreadable latch reads disengaged (``from_dict``: ``is True``) and
     # costs only itself; the samples stay.
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index 60f28bf10f..a2f03d2a10 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -1204,7 +1204,7 @@
           "staleness_watchdog_enabled": "A dead battery leaves a perfectly normal-looking value in place forever. Left alone, the model learns from that flatline and the damage survives a restart. With this on, an old value is treated as missing and learning pauses instead.",
           "staleness_max_age_scale": "Raise this if you have sensors that deliberately report rarely and are being flagged unnecessarily.",
           "comfort_learning_enabled": "Every time you override the temperature, you are saying the plan went too far in one direction. This slowly adjusts the comfort setting from that. The learned value is shown on its own sensor and there is a button to reset it.",
-          "system_identification_enabled": "Lets the optimizer run a small deliberate heating step on a mild, cheap night to measure your house directly, instead of waiting weeks to infer it. The change is kept too small to notice and it stops if the temperature drifts.",
+          "system_identification_enabled": "Lets the optimizer run deliberate heating experiments on a mild, cheap night, and only after you press one of their buttons: a heating step that measures your house directly instead of waiting weeks to infer it, a probe that runs the heat pump at its top to measure its real maximum, and a sweep that holds the heat pump at up to five levels across its power range. The house step is kept too small to notice. The probe and the sweep drive the heat pump to the ends of its range for up to two and a half hours and pause hot water meanwhile. Each stops if the room temperature drifts.",
           "price_prior_enabled": "Tomorrow's prices arrive around 13:00. Until then this fills the rest of the horizon from your learned daily price shape, and the plan marks which hours are estimated. Switched off, the rest of the horizon repeats the last price, which hides every cheap hour ahead.",
           "debug_collect_enabled": "Records one small row per optimization cycle and one full snapshot a day for seven days, then stops by itself. Ending it runs a few self-tests that only read (15 minutes at most; nothing is switched). Download diagnostics on this entry then carries the week and the test results, for a bug report. Turning this off deletes what was collected.",
           "after_save": "Saving writes through immediately; this chooses where the dialog goes next."
@@ -2293,6 +2293,9 @@
       "learning_finalize_debug": {
         "name": "Learning Finalize Debug Collection"
       },
+      "learning_measure_power_response": {
+        "name": "Learning Measure Power Response"
+      },
       "learning_reset_comfort_weight": {
         "name": "Learning Reset Comfort Weight"
       },
diff --git a/custom_components/heatpump_optimizer/sysid.py b/custom_components/heatpump_optimizer/sysid.py
index 01f67cc000..bfa38afc0a 100644
--- a/custom_components/heatpump_optimizer/sysid.py
+++ b/custom_components/heatpump_optimizer/sysid.py
@@ -29,8 +29,8 @@ from __future__ import annotations
 import logging
 import math
 from dataclasses import dataclass, replace
-from datetime import datetime
-from typing import Any, Callable, cast
+from datetime import datetime, timedelta
+from typing import Any, Callable, Sequence, cast
 
 import numpy as np
 
@@ -40,10 +40,11 @@ from .const import (
     DEFAULT_SLAB_HEAT_TRANSFER,
     DEFAULT_SLAB_THERMAL_MASS,
 )
-from .draw_range import DrawRange
+from .draw_range import DrawRange, sweep_rows_at
 from . import quiet_windows
 from .mixing_valve import is_throttling
-from .payload import SysIdResultView, SysIdView
+from .payload import REASON_SYSTEM_IDENTIFICATION, CurrentAction, SysIdResultView, SysIdView
+from .plan_step import PLAN_STEP_MINUTES
 from .thermal_model import (
     TANK_ROOM_AMBIENT_TEMP,
     ThermalModel,
@@ -51,6 +52,7 @@ from .thermal_model import (
     ThermalState,
     ceiling_probe_install,
     learner_room_unread,
+    planned_draw_runs,
 )
 
 _LOGGER = logging.getLogger(__name__)
@@ -104,6 +106,27 @@ PROBE_DAYS_UNLEARNED = 7.0
 PROBE_DAYS_LEARNED = 30.0
 #: A probe step shorter than this many cycles meters too few intervals.
 PROBE_MIN_CYCLES = 2
+PROBE_FLAT_REASON = "a flat price has no cheap hour to probe in"
+#: The power-response sweep (R10-DRAW-MAP-EVIDENCE part B): armed only by its
+#: own button, it commands up to five levels of the band for one cycle each.
+#: The arbiter holds one set-point per level with the power feedback off, so
+#: ``draw_range``'s map rows meter the pump's response to a held set-point.
+#: It fits and adopts nothing.
+KIND_SWEEP = "power_sweep"
+#: The levels as fractions of the band, in run order. Low first: the arbiter
+#: maps every level on the inlet the sweep starts on and the water warms as
+#: it runs, so a low level held late would sit under its own inlet.
+SWEEP_FRACTIONS = (0.0, 0.5, 0.25, 1.0, 0.75)
+#: A sweep of fewer levels fixes neither the map's level nor its gain.
+SWEEP_MIN_LEVELS = 2
+#: The ceiling less the floor set-point a sweep needs, K: on a narrower band
+#: the levels' set-points round onto each other.
+SWEEP_MIN_BAND_K = 8.0
+SWEEP_WARM_REASON = "the water is too warm for a sweep"
+#: How an armed kind is named in the published result.
+KIND_LABELS = {KIND_FIT: "fit", KIND_PROBE: "ceiling probe", KIND_SWEEP: "power-response sweep"}
+#: One cycle, the length of a sweep level, hours.
+CYCLE_HOURS = DEFAULT_OPTIMIZATION_INTERVAL / 60.0
 
 
 def _predict_step_excursion(
@@ -1303,6 +1326,25 @@ def night_gains_prior_kw(plant: ThermalParameters, config: SysIdConfig) -> float
     ]))
 
 
+def _probe_waits(probe: DrawRange, probe_run: datetime | None, now_s: float) -> str | None:
+    """Why the ceiling probe's clock refuses a run now, or ``None``.
+
+    The clock is the store's newest PROBE sample, which persists, or the
+    probe step's start this process saw (``probe_run``), whichever is newer.
+    A sweep's sample at the band top is ceiling evidence but no probe run:
+    it never postpones one.
+    """
+    wait = PROBE_DAYS_LEARNED if probe.learned_max_kw(now_s) is not None else PROBE_DAYS_UNLEARNED
+    since = max(
+        (t for t in (probe.probe_since(), probe_run and probe_run.timestamp()) if t),
+        default=None,
+    )
+    if since is None or (now_s - since) / 86400.0 >= wait:
+        return None
+    days = (now_s - since) / 86400.0
+    return f"the ceiling probe ran {days:.1f} days ago, waiting for the {wait:.0f} day minimum"
+
+
 def armable(
     cfg: SysIdConfig,
     now: datetime,
@@ -1310,35 +1352,307 @@ def armable(
     learner_samples: int,
     probe: DrawRange | None,
     probe_run: datetime | None,
+    sweep: Sequence[tuple[int, float]] | None = None,
+    probe_missed: bool = False,
 ) -> tuple[str | None, str]:
-    """The kind one arm runs now, or ``None`` and why none can (#2808).
+    """The kind one arm runs now and why, or ``None`` and why none can (#2808).
+
+    The one place a press becomes a kind. ``probe`` is the install's draw
+    store where it can run the ceiling probe or a sweep, else ``None``.
 
-    The fit while the house learner is unconverged and its own clock allows;
-    otherwise the ceiling probe, where the install can run one (``probe`` is
-    its draw store) and the probe's clock allows. The probe's clock is the
-    store's newest sample, which persists, or the probe step's start this
-    process saw (``probe_run``), whichever is newer.
+    The sweep's button passes ``sweep``, its candidate levels as (map rows
+    held, kW) in run order; no other press arms a sweep. Its reason is the
+    run's upper cost bound: every level at the band top.
+
+    Otherwise the ceiling probe first where the pump's top is unlearned and
+    the probe's clock allows (R10-DRAW-MAP-EVIDENCE [CE] 2, owner ruling
+    2026-11-14). The learned top sets every plan's booked level. The fit only
+    refines the house. An unconverged house used to keep the probe from
+    ever running. Then the fit while the house learner is unconverged and its
+    own clock allows; then the probe on its clock (``_probe_waits``). An
+    install that cannot probe arms as it always did.
+
+    ``probe_missed``: the last probe could not learn the top and no fit has
+    armed since, so the probe waits behind the fit.
     """
-    if learner_samples < cfg.converged_samples:
-        days = None if last_run is None else utc_elapsed_seconds(now, last_run) / 86400.0
-        if days is None or days >= cfg.min_days_between_runs:
-            return KIND_FIT, ""
-        why = f"ran {days:.1f} days ago; waiting for the {cfg.min_days_between_runs:.0f} day minimum"
-    else:
-        why = "house already converged"
+    if sweep is not None:
+        return _sweep_armable(probe, sweep)
+    now_s = now.timestamp()
+    waits = None if probe is None else _probe_waits(probe, probe_run, now_s)
+    if probe is not None and waits is None and not probe_missed and probe.learned_max_kw(now_s) is None:
+        return KIND_PROBE, "the pump's top is not learned yet"
+    why = _fit_waits(cfg, now, last_run, learner_samples)
+    if why is None:
+        return KIND_FIT, waits or ""
     if probe is None:
         return None, f"{why}, and no metered flow set-point to probe the ceiling on"
-    wait = PROBE_DAYS_LEARNED if probe.learned_max_kw(now.timestamp()) is not None else PROBE_DAYS_UNLEARNED
-    since = max(
-        (t for t in (probe.ceiling_since(), probe_run and probe_run.timestamp()) if t),
-        default=None,
-    )
-    if since is not None and (now.timestamp() - since) / 86400.0 < wait:
-        days = (now.timestamp() - since) / 86400.0
-        return None, f"{why}; the ceiling probe ran {days:.1f} days ago, waiting for the {wait:.0f} day minimum"
+    if waits is not None:
+        return None, f"{why}; {waits}"
     return KIND_PROBE, ""
 
 
+def _fit_waits(cfg: SysIdConfig, now: datetime, last_run: datetime | None, learner_samples: int) -> str | None:
+    """Why the fit may not arm now, or ``None``: the house learner converged,
+    or the fit's own clock waits."""
+    if learner_samples >= cfg.converged_samples:
+        return "house already converged"
+    days = None if last_run is None else utc_elapsed_seconds(now, last_run) / 86400.0
+    if days is None or days >= cfg.min_days_between_runs:
+        return None
+    return f"ran {days:.1f} days ago; waiting for the {cfg.min_days_between_runs:.0f} day minimum"
+
+
+def _sweep_armable(probe: DrawRange | None, sweep: Sequence[tuple[int, float]]) -> tuple[str | None, str]:
+    """The sweep button's press: the sweep and its upper cost bound, every
+    level at the band top, or why this install cannot run one."""
+    if probe is None:
+        return None, "no metered flow set-point to sweep"
+    if len(sweep) < SWEEP_MIN_LEVELS:
+        return None, "the configured power band is too narrow to sweep"
+    top_kw = max(kw for _rows, kw in sweep)
+    return KIND_SWEEP, (
+        f"up to {len(sweep) * CYCLE_HOURS * top_kw:.1f} kWh ({len(sweep)} levels of "
+        f"{CYCLE_HOURS * 60:.0f} minutes at the {top_kw:.1f} kW band top); the metered "
+        "energy follows in the draw diagnostics"
+    )
+
+
+def _whole_bound(cfg: SysIdConfig, two_zone: ThermalParameters | None) -> tuple[float, ThermalModel | None]:
+    """The comfort bound a probe or a sweep is searched against, and the
+    two-zone model to predict on (``None``: the house's own figures).
+
+    The fit's bound less only the two-zone headroom: neither fits anything,
+    so the sensor-noise headroom the fit subtracts
+    (``SIZING_NOISE_HEADROOM_C``) has no noise to absorb.
+    """
+    if two_zone is None:
+        return cfg.max_excursion_c, None
+    return cfg.max_excursion_c - TWO_ZONE_SIZING_HEADROOM_C, ThermalModel(two_zone)
+
+
+def sweep_levels_kw(low_kw: float, high_kw: float) -> tuple[float, ...]:
+    """The sweep's distinct levels on the band, kW, in run order.
+
+    A level the plan's own rule books as not running
+    (``planned_draw_runs``: the bottom of a band with no configured minimum)
+    is no level to hold, and a fixed-speed band has one level, not five.
+    """
+    levels = [low_kw + f * (high_kw - low_kw) for f in SWEEP_FRACTIONS]
+    return tuple(kw for i, kw in enumerate(levels) if planned_draw_runs(kw) and kw not in levels[:i])
+
+
+def sweep_level_count(
+    house: HousePlant,
+    two_zone: ThermalParameters | None,
+    baseline: float,
+    outdoor: float,
+    top_heat_kw: float,
+    cfg: SysIdConfig,
+    most: int,
+) -> int | None:
+    """The most sweep levels, ``most`` down to ``SWEEP_MIN_LEVELS``, tonight's
+    comfort bound admits; ``None`` where not even the fewest fit.
+
+    The room is predicted along k levels of one cycle and the relax, twice.
+    Every level delivering ``top_heat_kw``, the band top's heat: a held
+    set-point commands a draw the pump's own controller sets, up to its top.
+    And every level delivering none: a held set-point the inlet reaches stops
+    the compressor (design review r12; on the 60 building presets the
+    commanded level as the lower bound admitted levels this one refuses,
+    ``dev/audit/harnesses/draw_map_sweep.py``). The bound is the probe's.
+    """
+    bound, model = _whole_bound(cfg, two_zone)
+
+    def fits(k: int) -> bool:
+        return all(
+            _predict_step_excursion_plant(
+                house, baseline, outdoor, q_kw, k * CYCLE_HOURS, cfg.relax_hours, model=model,
+            )[0] <= bound
+            for q_kw in (top_heat_kw, 0.0)
+        )
+
+    return next((k for k in range(most, SWEEP_MIN_LEVELS - 1, -1) if fits(k)), None)
+
+
+def _in_night(cfg: SysIdConfig, hour: int) -> bool:
+    if cfg.start_hour <= cfg.end_hour:
+        return cfg.start_hour <= hour < cfg.end_hour
+    # The window wraps midnight, which is the normal case.
+    return hour >= cfg.start_hour or hour < cfg.end_hour
+
+
+def _cheap_cutoff(cfg: SysIdConfig, price_horizon: Any) -> float | None:
+    """The price an experiment hour may cost at most; ``None`` with no horizon."""
+    if price_horizon is None or not len(price_horizon):
+        return None
+    return float(np.percentile(price_horizon, cfg.max_price_percentile))
+
+
+def _hour_price_refusal(
+    cfg: SysIdConfig, now: datetime, price: float, price_horizon: Any, needs_spread: bool,
+) -> str | None:
+    """Why this hour or its price refuses an experiment, or ``None``.
+
+    ``needs_spread``: the probe's rule, a flat horizon has no cheap hour.
+    """
+    if not _in_night(cfg, now.hour):
+        return "outside the night window"
+    cutoff = _cheap_cutoff(cfg, price_horizon)
+    if needs_spread and (cutoff is None or np.ptp(price_horizon) <= 0.0):
+        return PROBE_FLAT_REASON
+    return "electricity is not cheap enough" if cutoff is not None and price > cutoff else None
+
+
+def cheap_night_cycles(cfg: SysIdConfig, now: datetime, price_horizon: Any, skip: int = 0) -> int:
+    """Whole cycles, counted from ``skip`` cycles after ``now``, that start
+    inside the night window with every horizon price in them at or under the
+    cheap cutoff; a day at most.
+
+    ``price_horizon`` is per plan step from ``now``. With none, no price
+    refuses (as ``conditions_met``); a cycle it does not cover whole is not
+    known cheap.
+    """
+    cutoff = _cheap_cutoff(cfg, price_horizon)
+    steps = round(CYCLE_HOURS * 60.0 / PLAN_STEP_MINUTES)
+    count = 0
+    while count < 24.0 / CYCLE_HOURS and _in_night(cfg, (now + timedelta(hours=(skip + count) * CYCLE_HOURS)).hour):
+        span = () if cutoff is None else price_horizon[(skip + count) * steps:(skip + count + 1) * steps]
+        if cutoff is not None and (len(span) < steps or float(np.max(span)) > cutoff):
+            break
+        count += 1
+    return count
+
+
+def sweep_hold_reason(
+    experiment: "SystemIdentification", band_k: Callable[[], float | None],
+) -> str | None:
+    """Why a sweep that has not begun its levels stands down on the water, or ``None``.
+
+    ``band_k`` reads the heating ceiling less the floor set-point now
+    (``pump_arbiter.sweep_band_k``); it is called only for a sweep still
+    armed or settling. Armed, the sweep waits with this as its hold; through
+    the settle, whose end is where the levels are mapped, it ends with it
+    (design review r15: the water warms through the settle). Once the levels
+    run the floor is held and the live band says nothing.
+    """
+    if experiment.kind != KIND_SWEEP or experiment.phase not in (PHASE_ARMED, PHASE_SETTLING):
+        return None
+    band = band_k()
+    if band is None:
+        return "no flow set-point band is read"
+    return SWEEP_WARM_REASON if band < SWEEP_MIN_BAND_K else None
+
+
+def _sweep_start_refusal(cfg: SysIdConfig, now: datetime, price_horizon: Any) -> str | None:
+    """Why an armed sweep whose hour and price pass still waits, or ``None``.
+
+    The fewest levels must fit the cheap night hours left once the settle is
+    over; the settle itself runs on the plan, and the first level is
+    commanded a cycle after it ends (``step``). The chosen count is checked
+    again there (``_begin_bounded``).
+    """
+    settle = math.ceil(cfg.settle_hours / CYCLE_HOURS) + 1
+    few = cheap_night_cycles(cfg, now, price_horizon, settle) < SWEEP_MIN_LEVELS
+    return "too few cheap night hours are left for a sweep" if few else None
+
+
+def _may_start(
+    experiment: "SystemIdentification", now: datetime, outdoor_temp: float, price: float | None,
+    price_horizon: Any, learner_samples: int,
+) -> tuple[bool, str]:
+    """``conditions_met``, and for a sweep its own start gate, whose refusal
+    is published as the armed experiment's hold.
+
+    A sweep's hold is re-derived on every cycle that reaches here: nothing
+    stood it down this cycle (``hold_reason``, ``sweep_hold_reason``), so a
+    hold from an earlier one no longer describes it.
+    """
+    ok, reason = experiment.conditions_met(now, outdoor_temp, price, price_horizon, learner_samples)
+    if experiment.kind == KIND_PROBE and reason == PROBE_FLAT_REASON and _fit_waits(
+        experiment.config, now, experiment.last_run, learner_samples,
+    ) is None:
+        # [CE] 2's precondition: a probe that cannot learn the top yields to the fit.
+        experiment.abort(f"{PROBE_FLAT_REASON}; the next press arms the fit")
+        experiment.probe_missed = True
+    if experiment.kind != KIND_SWEEP:
+        return ok, reason
+    experiment.held = _sweep_start_refusal(experiment.config, now, price_horizon) if ok else None
+    return ok and experiment.held is None, experiment.held or reason
+
+
+def _begin_bounded(
+    experiment: "SystemIdentification", now: datetime, outdoor_temp: float, max_power_kw: float,
+    cop: float, house: HousePlant, price_horizon: Any,
+) -> None:
+    """Start a probe's or a sweep's step, or abort where none fits.
+
+    Neither sizes a power. A probe steps the configured maximum for the
+    longest whole-cycle duration that fits (:func:`probe_step_hours`). A
+    sweep runs the most levels the comfort bound and the cheap night hours
+    left from the next cycle, its first level's, admit
+    (:func:`sweep_level_count`): those with the fewest map rows at the arm,
+    in run order.
+    """
+    baseline, top_heat_kw = experiment._baseline_temp, max_power_kw * cop
+    if experiment.kind == KIND_PROBE:
+        hours = None if baseline is None else probe_step_hours(
+            house, experiment._two_zone_plant, baseline, outdoor_temp, top_heat_kw, experiment.config,
+        )
+        if hours is None:
+            experiment.abort("no probe step of two cycles fits within the comfort bound")
+            experiment.probe_missed = True
+            return
+        experiment._step_power, experiment._step_hours, experiment.probe_run = max_power_kw, hours, now
+        return
+    levels = experiment._sweep
+    most = min(len(levels), cheap_night_cycles(experiment.config, now, price_horizon, 1))
+    count = None if baseline is None else sweep_level_count(
+        house, experiment._two_zone_plant, baseline, outdoor_temp, top_heat_kw, experiment.config, most,
+    )
+    if count is None:
+        experiment.abort(
+            "no sweep fits within the comfort bound" if most >= SWEEP_MIN_LEVELS
+            else "too few cheap night hours are left for a sweep"
+        )
+        return
+    keep = sorted(sorted(range(len(levels)), key=lambda i: levels[i][0])[:count])
+    # The level's power is ``_sweep_level``'s to set, at each command.
+    experiment._sweep, experiment._step_hours = tuple(levels[i] for i in keep), count * CYCLE_HOURS
+
+
+def _sweep_level(
+    experiment: "SystemIdentification", now: datetime, elapsed: float, price: float | None,
+    price_horizon: Any,
+) -> bool:
+    """Set a sweep's level for the interval starting now; False where the
+    sweep ended instead. Another kind's step power stands.
+
+    At a level boundary the hour and the current price are read again: a
+    sweep that would run on into a dear hour or past the night window ends
+    with the levels it held, whose rows are kept.
+    """
+    levels = experiment._sweep
+    if experiment.kind != KIND_SWEEP:
+        return True
+    index = min(max(round(elapsed / CYCLE_HOURS) - 1, 0), len(levels) - 1)
+    if index and (price is None or _hour_price_refusal(experiment.config, now, price, price_horizon, False)):
+        experiment._sweep = levels[:index]
+        experiment._finish(now)
+        return False
+    experiment._step_power = levels[index][1]
+    return True
+
+
+def _run_reason(experiment: "SystemIdentification") -> str:
+    """What a finished probe or sweep publishes: neither fits anything."""
+    if experiment.kind == KIND_PROBE:
+        return f"ceiling probe ran {experiment._step_hours:.1f} h at {experiment._step_power:.2f} kW"
+    return (
+        f"power-response sweep held {len(experiment._sweep)} of "
+        f"{round(experiment._step_hours / CYCLE_HOURS)} levels; per-level yield in the draw diagnostics"
+    )
+
+
 def probe_step_hours(
     house: HousePlant,
     two_zone: ThermalParameters | None,
@@ -1351,15 +1665,12 @@ def probe_step_hours(
     whose predicted peak stays inside the comfort bound; ``None`` below
     ``PROBE_MIN_CYCLES`` cycles.
 
-    ``q_kw`` is the thermal heat at the configured maximum. The bound is the
-    fit's less only the two-zone headroom: the probe fits nothing, so the
-    sensor-noise headroom the fit subtracts (``SIZING_NOISE_HEADROOM_C``) has
-    no noise to absorb. The peak includes the relax phase's overshoot; the
+    ``q_kw`` is the thermal heat at the configured maximum. The bound is
+    :func:`_whole_bound`'s. The peak includes the relax phase's overshoot; the
     relax's final cooling is the plan's, which resumes after a probe.
     """
     cycle = DEFAULT_OPTIMIZATION_INTERVAL / 60.0
-    bound = cfg.max_excursion_c - (0.0 if two_zone is None else TWO_ZONE_SIZING_HEADROOM_C)
-    model = None if two_zone is None else ThermalModel(two_zone)
+    bound, model = _whole_bound(cfg, two_zone)
     for n in range(int(cfg.step_hours / cycle + 1e-9), PROBE_MIN_CYCLES - 1, -1):
         peak, _ = _predict_step_excursion_plant(
             house, baseline, outdoor, q_kw, n * cycle, cfg.relax_hours, model=model,
@@ -1369,6 +1680,29 @@ def probe_step_hours(
     return None
 
 
+def override_action(
+    action: CurrentAction, override_kw: float, kind: str, max_power_kw: float,
+) -> CurrentAction:
+    """The cycle's action with the experiment's command over it.
+
+    The one place the experiment's action is shaped; ``pump_arbiter`` reads
+    its ``mode``, ``kind`` and ``power``. The experiment's draw is not the
+    plan's. Booked under the overridden plan's reason it would say
+    "cheapest hours" or whatever the plan claimed for this step. So the
+    experiment names itself as the cause on both channels (T6, #2256).
+    """
+    return {
+        **action,
+        "power": float(override_kw),
+        "power_normalized": float(override_kw / max(max_power_kw, 0.1)),
+        "heat_pump_on": planned_draw_runs(float(override_kw)),
+        "mode": "system_identification",
+        "kind": kind,
+        "space_reason": REASON_SYSTEM_IDENTIFICATION,
+        "dhw_reason": REASON_SYSTEM_IDENTIFICATION,
+    }
+
+
 def step_detached(
     experiment: "SystemIdentification", kwargs: dict[str, Any]
 ) -> tuple[dict[str, Any], float | None]:
@@ -1411,10 +1745,15 @@ class SystemIdentification:
         self._baseline_temp: float | None = None
         self._step_power: float = 0.0
         #: The armed kind; its step length (a probe's is searched); the probe
-        #: step's last start; the last arm press; a freeze's hold (#2808).
+        #: step's last start; whether the last probe missed the top (a fit's
+        #: arm clears it); the last arm press; a freeze's hold (#2808).
         self.kind: str = KIND_FIT
         self._step_hours: float = self.config.step_hours
+        #: A sweep's levels as (map rows held at the arm, kW) in run order:
+        #: the candidates until the step begins, then the levels it runs.
+        self._sweep: tuple[tuple[int, float], ...] = ()
         self.probe_run: datetime | None = None
+        self.probe_missed: bool = False
         self.last_attempt: datetime | None = None
         self.held: str | None = None
         #: Slab pair (C_s, k_s) and initial-guess room pair (UA, C_r) from
@@ -1440,13 +1779,16 @@ class SystemIdentification:
 
     def arm(
         self, now: datetime, plant: ThermalParameters | None = None,
-        learner_samples: int = 0, probe: DrawRange | None = None, *, enabled: bool = True,
+        learner_samples: int = 0, probe: DrawRange | None = None,
+        sweep: Sequence[tuple[int, float]] | None = None, *, enabled: bool = True,
     ) -> bool:
         """Arm an experiment, to start when conditions allow.
 
-        :func:`armable` picks the kind; a refusal is published in ``result``.
+        :func:`armable` picks the kind; a refusal is published in ``result``,
+        and so is the kind armed where there is a reason to give.
         ``probe`` is the install's draw store where it can run the ceiling
-        probe (``thermal_model.ceiling_probe_install``), else ``None``.
+        probe (``thermal_model.ceiling_probe_install``), else ``None``;
+        ``sweep`` the sweep button's candidate levels.
 
         ``plant`` is the house the experiment would run on, when the caller
         knows it. #942's identifiability gate then refuses to arm on a plant
@@ -1464,17 +1806,21 @@ class SystemIdentification:
         if self.active:
             return False
         self.last_attempt, self.held = now, None
-        kind, why = armable(self.config, now, self.last_run, learner_samples, probe, self.probe_run)
+        kind, why = armable(self.config, now, self.last_run, learner_samples, probe, self.probe_run, sweep,
+                            self.probe_missed)
         if kind is None:
             _LOGGER.info("System identification not armed: %s", why)
             self.result = SysIdResult(completed=False, reason=why)
             return False
-        self.kind, self._step_hours = kind, self.config.step_hours
+        self.kind, self._step_hours, self._sweep = kind, self.config.step_hours, tuple(sweep or ())
+        self.probe_missed = self.probe_missed and kind != KIND_FIT
+        if why:
+            self.result = SysIdResult(completed=False, reason=f"armed the {KIND_LABELS[kind]}: {why}")
         self._slab_pair = None
         self._slab_prior = None
         self._slab_fit_used = False
         self._two_zone_plant = None
-        if plant is not None and kind == KIND_PROBE:
+        if plant is not None and kind != KIND_FIT:
             self._two_zone_plant = replace(plant) if plant.two_zone_enabled else None
         elif plant is not None:
             identifiable, why = slab_mode_identifiability(plant)
@@ -1544,24 +1890,8 @@ class SystemIdentification:
         if not (cfg.min_outdoor_temp <= outdoor_temp <= cfg.max_outdoor_temp):
             return False, "outdoor temperature outside the safe band"
 
-        hour = now.hour
-        if cfg.start_hour <= cfg.end_hour:
-            in_window = cfg.start_hour <= hour < cfg.end_hour
-        else:
-            # The window wraps midnight, which is the normal case.
-            in_window = hour >= cfg.start_hour or hour < cfg.end_hour
-        if not in_window:
-            return False, "outside the night window"
-
-        if self.kind == KIND_PROBE and (
-            price_horizon is None or not len(price_horizon) or np.ptp(price_horizon) <= 0.0
-        ):
-            return False, "a flat price has no cheap hour to probe in"
-        if price_horizon is not None and len(price_horizon):
-            cutoff = float(np.percentile(price_horizon, cfg.max_price_percentile))
-            if price > cutoff:
-                return False, "electricity is not cheap enough"
-        return True, "ready"
+        why = _hour_price_refusal(cfg, now, price, price_horizon, self.kind == KIND_PROBE)
+        return why is None, why or "ready"
 
     # -- execution ----------------------------------------------------------
 
@@ -1645,23 +1975,16 @@ class SystemIdentification:
 
     def _begin_step_phase(
         self, now: datetime, outdoor_temp: float, max_power_kw: float, cop: float, house: HousePlant,
+        price_horizon: Any = None,
     ) -> None:
         """Enter PHASE_STEP with a comfort-bounded injection; abort if none fits.
 
-        A probe steps the configured maximum for the longest whole-cycle
-        duration that fits (:func:`probe_step_hours`); the fit sizes its power.
+        The fit sizes its power; a probe and a sweep are :func:`_begin_bounded`'s.
         """
         self.phase = PHASE_STEP
         self.phase_started = now
-        if self.kind == KIND_PROBE:
-            hours = None if self._baseline_temp is None else probe_step_hours(
-                house, self._two_zone_plant, self._baseline_temp, outdoor_temp,
-                max_power_kw * max(cop, 0.1), self.config,
-            )
-            if hours is None:
-                self.abort("no probe step of two cycles fits within the comfort bound")
-                return
-            self._step_power, self._step_hours, self.probe_run = max_power_kw, hours, now
+        if self.kind != KIND_FIT:
+            _begin_bounded(self, now, outdoor_temp, max_power_kw, max(cop, 0.1), house, price_horizon)
             return
         if (
             house.ua is not None
@@ -1756,8 +2079,8 @@ class SystemIdentification:
             return None
 
         if self.phase == PHASE_ARMED:
-            ok, reason = self.conditions_met(
-                now, outdoor_temp, price, price_horizon, learner_samples
+            ok, reason = _may_start(
+                self, now, outdoor_temp, price, price_horizon, learner_samples
             )
             if not ok:
                 if "converged" in reason:
@@ -1787,7 +2110,7 @@ class SystemIdentification:
                 self.abort("room temperature drifted beyond the allowed excursion")
                 return None
             if elapsed >= cfg.settle_hours:
-                self._begin_step_phase(now, outdoor_temp, max_power_kw, cop, house)
+                self._begin_step_phase(now, outdoor_temp, max_power_kw, cop, house, price_horizon)
             return None
 
         if self._over_excursion(room_temp):
@@ -1795,6 +2118,8 @@ class SystemIdentification:
             return None
 
         if self.phase == PHASE_STEP:
+            if not _sweep_level(self, now, elapsed, price, price_horizon):
+                return None
             self.samples[-1].power_kw = self._step_power * thermal_cop
             if elapsed >= self._step_hours:
                 self._end_step(now)
@@ -1808,19 +2133,17 @@ class SystemIdentification:
         return None
 
     def _end_step(self, now: datetime) -> None:
-        """A fit relaxes; a probe ends, and the plan resumes after this interval."""
-        if self.kind == KIND_PROBE:
+        """A fit relaxes; a probe or a sweep ends, and the plan resumes after this interval."""
+        if self.kind != KIND_FIT:
             self._finish(now)
         else:
             self.phase, self.phase_started = PHASE_RELAX, now
 
     def _finish(self, now: datetime) -> None:
         self.phase = PHASE_DONE
-        if self.kind == KIND_PROBE:
-            # Nothing is fitted: the meter's draws went to the ceiling store.
-            self.result = SysIdResult(completed=False, reason=(
-                f"ceiling probe ran {self._step_hours:.1f} h at {self._step_power:.2f} kW"
-            ))
+        if self.kind != KIND_FIT:
+            # Nothing is fitted: the meter's draws went to the draw store.
+            self.result = SysIdResult(completed=False, reason=_run_reason(self))
             return
         self.last_run = now
         # #942's wave: an experiment the arm-time gate admitted on a declared
@@ -2469,15 +2792,22 @@ class SystemIdentification:
 
 def arm_from_config(
     ident: SystemIdentification, now: datetime, config: Any, plant: ThermalParameters,
-    learner_samples: int, draw: DrawRange,
+    learner_samples: int, draw: DrawRange, sweep: bool = False,
 ) -> bool:
     """Arm ``ident`` from the entry's configuration (the coordinator's one call).
 
     The switch is the configuration's; the draw store is the probe's only
     where the install can run it (``thermal_model.ceiling_probe_install``).
+    ``sweep``: the press was the sweep button's. Its candidate levels are
+    the hub's band, which the arbiter maps an experiment's step on, each
+    beside the sweep rows the store already holds for it.
     """
     probe = draw if ceiling_probe_install(config) else None
-    armed = ident.arm(now, plant=plant, learner_samples=learner_samples, probe=probe,
+    levels = None if not sweep else tuple(
+        (sweep_rows_at(draw, kw), kw)
+        for kw in sweep_levels_kw(plant.min_electrical_power, plant.max_electrical_power)
+    )
+    armed = ident.arm(now, plant=plant, learner_samples=learner_samples, probe=probe, sweep=levels,
                       enabled=config.system_identification_enabled)
     if armed:
         _LOGGER.info(
@@ -2493,7 +2823,7 @@ ARM_REFUSED_DISABLED = "disabled"
 
 def arm_refusal(
     ident: SystemIdentification, now: datetime, config: Any, plant: ThermalParameters,
-    learner_samples: int, draw: DrawRange,
+    learner_samples: int, draw: DrawRange, sweep: bool = False,
 ) -> str | None:
     """``arm_from_config``, answering why nothing was armed (``None``: armed).
 
@@ -2501,7 +2831,7 @@ def arm_refusal(
     with the option off, else the reason ``arm`` published in ``result``, else
     the experiment already running.
     """
-    if arm_from_config(ident, now, config, plant, learner_samples, draw):
+    if arm_from_config(ident, now, config, plant, learner_samples, draw, sweep):
         return None
     if not config.system_identification_enabled:
         return ARM_REFUSED_DISABLED
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index e1972f35b7..9194eb54cb 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -1204,7 +1204,7 @@
           "staleness_watchdog_enabled": "Eine leere Batterie lässt einen völlig normal aussehenden Wert für immer stehen. Ohne Gegenmaßnahme lernt das Modell aus dieser Flatline, und der Schaden übersteht einen Neustart. Ist dies aktiviert, wird ein alter Wert als fehlend behandelt und das Lernen pausiert stattdessen.",
           "staleness_max_age_scale": "Erhöhe dies, wenn du Sensoren hast, die absichtlich selten melden und unnötigerweise markiert werden.",
           "comfort_learning_enabled": "Jedes Mal, wenn du die Temperatur übersteuerst, sagst du damit, dass der Plan in eine Richtung zu weit ging. Daraus wird die Komforteinstellung langsam angepasst. Der gelernte Wert wird in einem eigenen Sensor angezeigt, und es gibt eine Schaltfläche zum Zurücksetzen.",
-          "system_identification_enabled": "Lässt den Optimierer in einer milden, günstigen Nacht einen kleinen, gezielten Heizschritt ausführen, um dein Haus direkt zu vermessen, statt wochenlang zu warten und es abzuleiten. Die Änderung bleibt so klein, dass man sie nicht bemerkt, und sie wird abgebrochen, wenn die Temperatur abdriftet.",
+          "system_identification_enabled": "Lässt den Optimierer in einer milden, günstigen Nacht gezielte Heizexperimente ausführen, und nur nachdem du eine ihrer Schaltflächen gedrückt hast: einen Heizschritt, der dein Haus direkt vermisst, statt es über Wochen abzuleiten, einen Test, der die Wärmepumpe mit voller Leistung betreibt, um ihr tatsächliches Maximum zu messen, und einen Durchlauf, der die Wärmepumpe auf bis zu fünf Stufen über ihren Leistungsbereich hält. Der Hausschritt bleibt so klein, dass man ihn nicht bemerkt. Der Maximaltest und der Durchlauf fahren die Wärmepumpe bis zu zweieinhalb Stunden an die Enden ihres Leistungsbereichs und pausieren währenddessen das Warmwasser. Jedes Experiment wird abgebrochen, wenn die Raumtemperatur abdriftet.",
           "price_prior_enabled": "Die Preise für morgen treffen gegen 13:00 Uhr ein. Bis dahin füllt dies den Rest des Horizonts aus deinem gelernten Tagespreisprofil auf, und der Plan kennzeichnet, welche Stunden geschätzt sind. Ist es ausgeschaltet, wiederholt der Rest des Horizonts den letzten Preis, was jede günstige Stunde im Voraus verdeckt.",
           "debug_collect_enabled": "Zeichnet pro Optimierungszyklus eine kleine Zeile und einmal täglich einen vollständigen Schnappschuss auf, sieben Tage lang, und endet dann von selbst. Beim Beenden laufen einige rein lesende Selbsttests (höchstens 15 Minuten; es wird nichts geschaltet). Der Download der Diagnosedaten dieses Eintrags enthält danach die Woche und die Testergebnisse, für einen Fehlerbericht. Beim Ausschalten werden die gesammelten Daten gelöscht.",
           "after_save": "Das Speichern wirkt sofort; hier wählst du, wohin der Dialog als Nächstes führt."
@@ -2293,6 +2293,9 @@
       "learning_finalize_debug": {
         "name": "Lernen Debug-Erfassung abschließen"
       },
+      "learning_measure_power_response": {
+        "name": "Lernen Leistungsantwort der Wärmepumpe messen"
+      },
       "learning_reset_comfort_weight": {
         "name": "Lernen Komfortgewicht zurücksetzen"
       },
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index 60f28bf10f..a2f03d2a10 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -1204,7 +1204,7 @@
           "staleness_watchdog_enabled": "A dead battery leaves a perfectly normal-looking value in place forever. Left alone, the model learns from that flatline and the damage survives a restart. With this on, an old value is treated as missing and learning pauses instead.",
           "staleness_max_age_scale": "Raise this if you have sensors that deliberately report rarely and are being flagged unnecessarily.",
           "comfort_learning_enabled": "Every time you override the temperature, you are saying the plan went too far in one direction. This slowly adjusts the comfort setting from that. The learned value is shown on its own sensor and there is a button to reset it.",
-          "system_identification_enabled": "Lets the optimizer run a small deliberate heating step on a mild, cheap night to measure your house directly, instead of waiting weeks to infer it. The change is kept too small to notice and it stops if the temperature drifts.",
+          "system_identification_enabled": "Lets the optimizer run deliberate heating experiments on a mild, cheap night, and only after you press one of their buttons: a heating step that measures your house directly instead of waiting weeks to infer it, a probe that runs the heat pump at its top to measure its real maximum, and a sweep that holds the heat pump at up to five levels across its power range. The house step is kept too small to notice. The probe and the sweep drive the heat pump to the ends of its range for up to two and a half hours and pause hot water meanwhile. Each stops if the room temperature drifts.",
           "price_prior_enabled": "Tomorrow's prices arrive around 13:00. Until then this fills the rest of the horizon from your learned daily price shape, and the plan marks which hours are estimated. Switched off, the rest of the horizon repeats the last price, which hides every cheap hour ahead.",
           "debug_collect_enabled": "Records one small row per optimization cycle and one full snapshot a day for seven days, then stops by itself. Ending it runs a few self-tests that only read (15 minutes at most; nothing is switched). Download diagnostics on this entry then carries the week and the test results, for a bug report. Turning this off deletes what was collected.",
           "after_save": "Saving writes through immediately; this chooses where the dialog goes next."
@@ -2293,6 +2293,9 @@
       "learning_finalize_debug": {
         "name": "Learning Finalize Debug Collection"
       },
+      "learning_measure_power_response": {
+        "name": "Learning Measure Power Response"
+      },
       "learning_reset_comfort_weight": {
         "name": "Learning Reset Comfort Weight"
       },
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index 377d35bff2..f8e149dd82 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -1204,7 +1204,7 @@
           "staleness_watchdog_enabled": "Ett dött batteri lämnar ett helt normalt utseende värde kvar för alltid. Utan åtgärd lär sig modellen av den platta kurvan, och skadan överlever en omstart. Med detta på behandlas ett gammalt värde som saknat och inlärningen pausas i stället.",
           "staleness_max_age_scale": "Höj om du har sensorer som avsiktligt rapporterar sällan och flaggas i onödan.",
           "comfort_learning_enabled": "Varje gång du justerar temperaturen säger du att planen gick för långt åt ett håll. Detta justerar långsamt komfortinställningen utifrån det. Det inlärda värdet visas på en egen sensor och det finns en knapp för att nollställa.",
-          "system_identification_enabled": "Låter optimeraren göra ett litet avsiktligt värmesteg en mild och billig natt för att mäta huset direkt, i stället för att vänta veckor på att härleda det. Steget hålls så litet att det inte märks och avbryts om temperaturen driver.",
+          "system_identification_enabled": "Låter optimeraren köra avsiktliga värmeförsök en mild och billig natt, och bara efter att du tryckt på en av deras knappar: ett värmesteg som mäter huset direkt i stället för att vänta veckor på att härleda det, ett test som kör värmepumpen på topp för att mäta dess verkliga maxeffekt, och ett svep som håller värmepumpen på upp till fem nivåer över dess effektområde. Hussteget hålls så litet att det inte märks. Topptestet och svepet kör värmepumpen till ändarna av dess effektområde i upp till två och en halv timme och pausar varmvattnet under tiden. Alla avbryts om rumstemperaturen driver.",
           "price_prior_enabled": "Morgondagens priser kommer runt kl. 13. Fram till dess fylls resten av horisonten från din inlärda prisprofil över dygnet, och planen märker ut vilka timmar som är uppskattade. Avstängt upprepar resten av horisonten senaste priset, vilket döljer alla billiga timmar framåt.",
           "debug_collect_enabled": "Sparar en liten rad per optimeringscykel och en fullständig ögonblicksbild per dygn i sju dygn och slutar sedan av sig själv. När insamlingen avslutas körs några självtester som bara läser (högst 15 minuter; inget styrs). Hämta diagnostik för den här posten innehåller då veckan och testresultaten, för en felrapport. Stänger du av detta raderas det insamlade.",
           "after_save": "Sparandet slår igenom direkt; detta val avgör vart dialogen går näst."
@@ -2293,6 +2293,9 @@
       "learning_finalize_debug": {
         "name": "Inlärning avsluta felsökningsinsamling"
       },
+      "learning_measure_power_response": {
+        "name": "Inlärning mät värmepumpens effektsvar"
+      },
       "learning_reset_comfort_weight": {
         "name": "Inlärning återställ komfortvikt"
       },
diff --git a/dev/audit/harnesses/draw_map_sweep.py b/dev/audit/harnesses/draw_map_sweep.py
new file mode 100644
index 0000000000..dc1d7b2bf7
--- /dev/null
+++ b/dev/audit/harnesses/draw_map_sweep.py
@@ -0,0 +1,289 @@
+#!/usr/bin/env python3
+"""R10-DRAW-MAP-EVIDENCE part B: the power-response sweep, measured on synthetic plants.
+
+    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/draw_map_sweep.py [ARM ...]
+
+Three arms (all by default), each printing ``RESULT`` lines. Synthetic inputs
+only. An arm whose symbols the tree lacks prints ``absent``.
+
+``comfort`` (design figure P8, review note r12). The 60 building presets
+(``presets.STRUCTURES`` x ``ERAS`` x ``FOUNDATIONS``, 140 m2, one zone) on a
+1.0-4.0 kW band at COP 3.0, baseline 21 degC, at -5 and +10 degC outdoor: how
+many admit 5, 4, 3 and 2 levels of half an hour inside 0.8 K, with every
+level at the band top as the upper bound and three lower bounds: each level
+at its ``commanded`` kW; ``stop``, each level at its commanded kW for its
+first quarter hour and none after (a set-point the inlet reaches stops the
+compressor); ``zero``, no heat at all. Then ``production``: the same counts
+from ``sysid.sweep_level_count``. Null: ``relax=0`` drops the relax phase,
+and every count rises.
+
+``yield`` (design figure P9). Five levels in the sweep's order, 30 minutes
+each, one arbiter pass a minute through the production ``_arbitrate`` on a
+flow set-point install whose inlet starts at 32, 37 or 42 degC and drifts up
+0 to 0.2 K/min whatever the pump does, the entity stepping 0.5 or 1 K. Per
+drift, over the six cases: the most distinct set-points one level wrote, and
+per case how many levels kept at least 10 minutes running (the set-point
+above the inlet). Each twice: the action naming the sweep kind, and
+(``remap``, the null) the same action naming no kind, which every tree maps
+on the inlet of each pass.
+
+``night``. One sweep night through the production experiment (armed as the
+sweep's button arms it), the arbiter and ``draw_range.fold`` on a pump whose
+draw is 0.4 kW + 0.25 kW/K of lift, capped at a 3.2 kW top under a configured
+4.0 kW: the levels held, the yield report, the published cost bound against
+the metered energy and the meter's own integral, where the draws went
+(window, idle, ceiling store and its sources), the band-top sample beside
+its row's steady mean (r17), and compressor starts against the same night
+under the plan at one level (r2).
+"""
+from __future__ import annotations
+
+import asyncio
+import itertools
+import sys
+from datetime import datetime, timedelta, timezone
+from types import SimpleNamespace as NS
+
+from harness import FakeEntry, FakeHass, FakeState
+from heatpump_optimizer import draw_range as dr
+from heatpump_optimizer import presets
+from heatpump_optimizer import pump_arbiter as pa
+from heatpump_optimizer import sysid
+from heatpump_optimizer.entry_config import EntryConfig
+from heatpump_optimizer.thermal_model import ThermalParameters
+
+FRACTIONS = (0.0, 0.5, 0.25, 1.0, 0.75)
+LOW_KW, HIGH_KW, COP, BASE_C, BOUND_K = 1.0, 4.0, 3.0, 21.0, 0.8
+T0 = datetime(2026, 1, 12, 23, 0, tzinfo=timezone.utc)
+SET, INLET, POWER = "number.water_set", "sensor.return", "sensor.power"
+#: The synthetic pump: kW at zero lift, kW per K of lift, and its real top.
+OFFSET_KW, GAIN_KW_PER_K, TOP_KW = 0.4, 0.25, 3.2
+
+
+def _houses():
+    gains = ThermalParameters().internal_gains
+    for s, e, f in itertools.product(presets.STRUCTURES, presets.ERAS, presets.FOUNDATIONS):
+        d = presets.derive(presets.BuildingPreset(structure=s, era=e, foundation=f))
+        yield sysid.HousePlant(ua=d["house_heat_loss_coefficient"], capacity=d["house_thermal_mass"],
+                               gains=gains, slab_mass=d["slab_thermal_mass"],
+                               slab_transfer=d["slab_heat_transfer"])
+
+
+def _peak(house, outdoor, schedule):
+    model = sysid._sizing_model(house.ua, house.capacity, house.gains, house.slab_mass, house.slab_transfer)
+    state, peak = sysid._held_state(model, BASE_C, outdoor), 0.0
+    for q, remaining in schedule:
+        while remaining > 1e-12:
+            dt = min(0.25, remaining)
+            state = sysid._valve_drive(model, state, q, outdoor, dt)
+            peak = max(peak, abs(state.upper_floor_temperature - BASE_C))
+            remaining -= dt
+    return peak
+
+
+def _lower(kind, k):
+    kws = [(LOW_KW + f * (HIGH_KW - LOW_KW)) * COP for f in FRACTIONS[:k]]
+    if kind == "commanded":
+        return [(q, 0.5) for q in kws]
+    if kind == "stop":
+        return [pair for q in kws for pair in ((q, 0.25), (0.0, 0.25))]
+    return [(0.0, 0.5)] * k
+
+
+def comfort_arm() -> None:
+    for relax in (2.0, 0.0):
+        for outdoor in (-5.0, 10.0):
+            for kind in ("commanded", "stop", "zero"):
+                fits = {k: 0 for k in (5, 4, 3, 2)}
+                for house in _houses():
+                    for k in (5, 4, 3, 2):
+                        upper = [(HIGH_KW * COP, 0.5)] * k + [(0.0, relax)]
+                        if max(_peak(house, outdoor, upper),
+                               _peak(house, outdoor, _lower(kind, k) + [(0.0, relax)])) <= BOUND_K:
+                            for j in fits:
+                                fits[j] += j <= k
+                            break
+                print(f"RESULT comfort relax={relax:.0f} outdoor={outdoor:+.0f} lower={kind} "
+                      + " ".join(f"k{k}={n}/60" for k, n in fits.items()))
+    if not hasattr(sysid, "sweep_level_count"):
+        print("RESULT comfort production absent")
+        return
+    for outdoor in (-5.0, 10.0):
+        fits = {k: 0 for k in (5, 4, 3, 2)}
+        for house in _houses():
+            k = sysid.sweep_level_count(house, None, BASE_C, outdoor, HIGH_KW * COP,
+                                        sysid.SysIdConfig(), len(FRACTIONS))
+            for j in fits:
+                fits[j] += k is not None and j <= k
+        print(f"RESULT comfort production outdoor={outdoor:+.0f} "
+              + " ".join(f"k{k}={n}/60" for k, n in fits.items()))
+
+
+class _Flow:
+    """The arbiter's coordinator surface: a flow set-point install with a
+    return sensor and a power meter, band 1.0-4.0 kW, ceiling 55 degC."""
+
+    def __init__(self, inlet_c, step=0.5):
+        self.hass = FakeHass({
+            SET: FakeState("35", attributes={"min": 25, "max": 63, "step": step}),
+            INLET: FakeState(f"{inlet_c:.2f}", unit="°C"),
+        })
+        self._config = EntryConfig.from_mapping({
+            "pump_duty_mode": "control", "space_setpoint_entity": SET, "space_setpoint_unit": "flow",
+            "heat_pump_return_temp_entity": INLET, "heat_pump_power_entity": POWER,
+        })
+        self.action = {"mode": "eco", "power": 2.0}
+        self.params = NS(dhw_setpoint=48.0, dhw_max_temp=48.0, min_electrical_power=LOW_KW,
+                         max_electrical_power=HIGH_KW)
+        self.plan = NS(timestamps=[T0 + timedelta(minutes=15 * i) for i in range(48)],
+                       power_schedule=[2.0] * 48, dhw_power_schedule=[0.0] * 48,
+                       optimal_setpoints=[21.0] * 48)
+        self.entry = FakeEntry(entry_id=f"dms{id(self)}")
+        self.draw = dr.DrawRange()
+        self.power = None
+
+    def _plan_is_stale(self):
+        return False
+
+    def arbiter_inputs(self):
+        kw = dict(
+            hass=self.hass, config=self._config, mode="auto", plan=self.plan, plan_stale=False,
+            entry_released=False, state=NS(outdoor_temperature=2.0, room_temperature=21.0),
+            thermal=NS(params=self.params, curve_flow_temp=lambda _o: 34.2), params=self.params,
+            action=self.action, measured_power_kw=self.power, disinfecting=False,
+        )
+        if "draw" in pa.ArbiterInputs.__dataclass_fields__:
+            kw["draw"] = self.draw
+        return pa.ArbiterInputs(**kw)
+
+
+class _Pump:
+    """The synthetic pump behind ``_Flow``: it runs while the register sits
+    above the inlet, drawing ``OFFSET_KW + GAIN_KW_PER_K x lift`` up to
+    ``TOP_KW``; the inlet starts at ``inlet_c`` and rises ``drift`` K a minute."""
+
+    def __init__(self, coord, inlet_c, drift):
+        self.coord, self.inlet, self.drift = coord, inlet_c, drift
+        self.held = pa.state_for(coord)
+        self.held.loaded = True
+        self.register, self.seen, self.starts, self.running = 35.0, 0, 0, False
+        self.kwh = 0.0
+
+    def kw(self):
+        lift = self.register - self.inlet
+        return min(OFFSET_KW + GAIN_KW_PER_K * lift, TOP_KW) if lift > 0.0 else 0.05
+
+    def minute(self, now):
+        """One arbiter pass at ``now``, then a minute of plant; the write sent, if any."""
+        c = self.coord
+        c.power = round(self.kw(), 3)
+        c.hass.states.get(INLET).state = f"{self.inlet:.2f}"
+        asyncio.run(pa._arbitrate(c, self.held, c.arbiter_inputs(), "control", now))
+        sent = [float(d["value"]) for _dom, _s, d in c.hass.services.calls[self.seen:]
+                if (d or {}).get("entity_id") == SET]
+        self.seen = len(c.hass.services.calls)
+        if sent:
+            self.register = sent[-1]
+            c.hass.states.get(SET).state = f"{self.register}"
+        runs = self.register > self.inlet
+        self.starts += runs and not self.running
+        self.running = runs
+        self.kwh += self.kw() / 60.0
+        self.inlet += self.drift
+        return self.register
+
+
+def _yield_case(inlet_c, drift, step, kind):
+    coord = _Flow(inlet_c, step)
+    pump = _Pump(coord, inlet_c, drift)
+    per_level, kept = [], 0
+    for i, f in enumerate(FRACTIONS):
+        coord.action = {"mode": "system_identification", "power": LOW_KW + f * (HIGH_KW - LOW_KW), **kind}
+        registers, ran = set(), 0
+        for m in range(30):
+            registers.add(pump.minute(T0 + timedelta(minutes=30 * i + m)))
+            ran += pump.running
+        per_level.append(len(registers))
+        kept += ran >= 10
+    return per_level, kept
+
+
+def yield_arm() -> None:
+    for label, kind in (("sweep", {"kind": "power_sweep"}), ("remap", {})):
+        for drift in (0.0, 0.05, 0.1, 0.2):
+            cases = [_yield_case(inlet_c, drift, step, kind)
+                     for inlet_c, step in itertools.product((32.0, 37.0, 42.0), (0.5, 1.0))]
+            print(f"RESULT yield {label} drift={drift} cases={len(cases)} "
+                  f"most_setpoints_in_a_level={max(max(p) for p, _ in cases)} "
+                  f"levels_10min={sorted(k for _, k in cases)}")
+
+
+def _night(sweep: bool):
+    """One night on the synthetic pump: the experiment's steps and folds as
+    the coordinator pairs them (an interval's own mode, split and command,
+    folded a cycle later). ``sweep`` False runs the plan at 2.0 kW."""
+    coord = _Flow(30.0)
+    pump = _Pump(coord, 30.0, 0.02)
+    s = sysid.SystemIdentification(sysid.SysIdConfig())
+    house = sysid.HousePlant(ua=0.35, capacity=12.0, gains=0.3)
+    if sweep:
+        levels = tuple((dr.sweep_rows_at(coord.draw, kw), kw) for kw in sysid.sweep_levels_kw(LOW_KW, HIGH_KW))
+        assert s.arm(T0, learner_samples=482, probe=coord.draw, sweep=levels), s.result.reason
+    armed = s.result.reason
+    pending, meter, ceiling_rows = None, 0.0, []
+    for k in range(10):
+        now = T0 + timedelta(minutes=30 * k)
+        if pending is not None:
+            before = len(coord.draw.ceiling)
+            dr.fold(coord.draw, round(pump.kw(), 3), (pending["kw"], 0.0), coord.params, frozen=False,
+                    distorted=False, defrost=False, command=pending["cmd"],
+                    experiment_s=pending["when"] if pending["sid"] else None)
+            if len(coord.draw.ceiling) > before:
+                ceiling_rows.append((round(pump.kw(), 3), pending["when"]))
+        if sweep and (why := sysid.sweep_hold_reason(s, lambda: pa.sweep_band_k(coord.arbiter_inputs()))):
+            s.stand_down(why)  # the coordinator's order: the hold first, then the step
+        override = s.step(now, 21.0, 2.0, 0.5, [0.5] * 96, 482, HIGH_KW, cop=COP, plan_power_kw=2.0,
+                          house=house) if sweep else None
+        coord.action = ({"mode": "eco", "power": 2.0} if override is None else
+                        {"mode": "system_identification", "kind": s.kind, "power": override})
+        in_run = override is not None
+        for m in range(30):
+            kwh = pump.kwh
+            pump.minute(now + timedelta(minutes=m))
+            meter += (pump.kwh - kwh) if in_run else 0.0
+        pending = {"sid": in_run, "kw": 2.0 if override is None else override, "when": now.timestamp(),
+                   "cmd": pa._flow_command(coord.arbiter_inputs(), pump.held)}
+    return NS(coord=coord, pump=pump, sysid=s, armed=armed, meter=meter, ceiling_rows=ceiling_rows)
+
+
+def night_arm() -> None:
+    if not hasattr(sysid, "KIND_SWEEP"):
+        print("RESULT night absent")
+        return
+    n, plan = _night(True), _night(False)
+    d, y = n.coord.draw, dr.sweep_yield(n.coord.draw)
+    print("RESULT night armed:", n.armed)
+    print("RESULT night outcome:", n.sysid.result.reason)
+    for lv in y["levels"]:
+        print(f"RESULT night level fraction={lv['fraction']} held_c={lv['held_c']} "
+              f"steady_min={lv['steady_minutes']} drawn_mean_kw={lv['drawn_mean_kw']} "
+              f"inlet_mean_c={lv['inlet_mean_c']}")
+    bound = len(y["levels"]) * 0.5 * HIGH_KW
+    print(f"RESULT night cost bound_kwh={bound:.1f} metered_kwh={y['metered_kwh']} "
+          f"meter_integral_kwh={n.meter:.3f}")
+    sources = [c[2] for c in d.ceiling]
+    print(f"RESULT night routing window={len(d.samples)} idle={len(d.idle)} ceiling={len(d.ceiling)} "
+          f"sources={sorted(set(sources))} probe_since={d.probe_since()} "
+          f"plan_night_window={len(plan.coord.draw.samples)}")
+    top = [r for r in d.map.rows if r[15] == "sweep" and r[6] == HIGH_KW]
+    print(f"RESULT night r17 ceiling_sample_kw={[kw for kw, _ in n.ceiling_rows]} "
+          f"row_drawn_mean_kw={[r[13] for r in top]} (the store takes the interval's closing meter reading)")
+    print(f"RESULT night starts sweep={n.pump.starts} plan_at_one_level={plan.pump.starts}")
+    print(f"RESULT night held_floor_after={n.pump.held.sweep_floor_c}")
+
+
+ARMS = {"comfort": comfort_arm, "yield": yield_arm, "night": night_arm}
+
+if __name__ == "__main__":
+    for name in sys.argv[1:] or ARMS:
+        ARMS[name]()
diff --git a/dev/audit/rounds/round11/D2/s3/m5_tankfall.py b/dev/audit/rounds/round11/D2/s3/m5_tankfall.py
index c8e75ec855..ba6a5700d7 100644
--- a/dev/audit/rounds/round11/D2/s3/m5_tankfall.py
+++ b/dev/audit/rounds/round11/D2/s3/m5_tankfall.py
@@ -22,6 +22,8 @@ Run:  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round11
       --perturb-skip-heated : async_fold_draw_stats books nothing on an interval that
       starts or ends on a heated sample (charge or the learner's heating flag): long
       shapes' booked_kwh must go to_zero.
+  unplanned        : long_a's charge with the plan's flag never set (the pump charged itself)
+  draw_then_charge : a real 4 K draw, then the charge it triggers (carry 5's null control)
 Expected at baseline: short ~0; long_a and long_b ~ 4 K x store capacity on every cell.
 Baseline 92d38ecb640bd462f2e19c0814d0f0b7df1ee692, machine B6 (shared).
 """
@@ -73,18 +75,21 @@ def trace(shape, learner, t0, T0):
     dt = timedelta(minutes=10)
     # unplanned (R11-SEAM-learners, design section 5): long_a's charge with the plan's
     # flag never set -- the pump charged on its own; the learner sees every sample unheated.
-    heat_on = {"short": (2, 2), "long_a": (2, 7), "long_b": (2, 7), "unplanned": (-1, -1)}[shape]
+    # draw_then_charge (carry 5's null control): a real 4 K draw lands in the same interval,
+    # and the pump's own charge it triggers climbs as the unplanned one does, no dip.
+    heat_on = {"short": (2, 2), "long_a": (2, 7), "long_b": (2, 7), "unplanned": (-1, -1),
+               "draw_then_charge": (-1, -1)}[shape]
     for k in range(30):
         heating = heat_on[0] <= k <= heat_on[1]
         rows.append((t, T, heating))
         # evolve to next sample
         sb = learner._standby_rate(T) * (dt.total_seconds() / 3600.0)
         nxt = T - sb
-        if shape in ("long_a", "unplanned") and k == 1:
-            nxt -= 4.0          # the dip lands at the first heated sample (k=2)
+        if shape in ("long_a", "unplanned", "draw_then_charge") and k == 1:
+            nxt -= 4.0          # the dip (the draw) lands at the first heated sample (k=2)
         if shape == "long_b" and k == 2:
             nxt -= 4.0          # the dip lands at the second heated sample (k=3)
-        if shape in ("long_a", "long_b", "unplanned") and 3 <= k <= 6:
+        if shape in ("long_a", "long_b", "unplanned", "draw_then_charge") and 3 <= k <= 6:
             nxt += 3.0          # the charge climbs, heated
         if shape == "short" and k == 2:
             nxt -= 4.0          # the dip after the one-sample slot (settling)
@@ -133,15 +138,19 @@ async def run_cell(kind, shape):
 worst_long = 0.0
 worst_short = 0.0
 worst_unplanned = 0.0
+worst_draw = 0.0
+identical = True
 for kind in ("external_station", "internal_coil", "tank_in_tank"):
     parts = []
-    for shape in ("short", "long_a", "long_b", "unplanned"):
+    for shape in ("short", "long_a", "long_b", "unplanned", "draw_then_charge"):
         booked, cap = asyncio.run(run_cell(kind, shape))
         parts.append(f"{shape}:booked={booked:.4f}kWh dip_equiv={4.0 * cap:.4f}kWh")
         if shape == "short":
             worst_short = max(worst_short, abs(booked))
         elif shape == "unplanned":
             worst_unplanned = max(worst_unplanned, booked)
+        elif shape == "draw_then_charge":
+            worst_draw = max(worst_draw, booked)
         else:
             worst_long = max(worst_long, booked)
     print(f"CELL tank-fall-after-charge combi_tank={kind} cap={cap:.4f}kWh/K " + " ".join(parts))
@@ -149,4 +158,13 @@ dt_util.freeze(None)
 print(f"RESULT booked_kwh_long_max={worst_long:.4f} kWh")
 print(f"RESULT booked_kwh_short_max={worst_short:.4f} kWh")
 print(f"RESULT booked_kwh_unplanned_max={worst_unplanned:.4f} kWh")
+# The learner's whole input is (time, reading, plan flag): where the two shapes' rows are
+# equal, no rule over that input books one and not the other (carry 5).
+for kind in ("external_station", "internal_coil", "tank_in_tank"):
+    _l = dhw_learning.DhwProfileLearner(harness.FakeHass(), "e", lambda: params_for(kind), publish=lambda **k: None,
+                                        frozen=_frozen, heating_active=lambda: False, external_heat_active=lambda: False)
+    _t0 = datetime(2026, 1, 14, 6, 0, tzinfo=timezone.utc)
+    identical = identical and trace("unplanned", _l, _t0, 50.0) == trace("draw_then_charge", _l, _t0, 50.0)
+print(f"RESULT booked_kwh_draw_then_charge_max={worst_draw:.4f} kWh")
+print(f"RESULT unplanned_inputs_equal_draw_then_charge={identical}")
 footer()
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index 7ad30a37e8..2b4c35501b 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -2,9 +2,9 @@
  {
   "id": "C1",
   "source": "README.md:Entities",
-  "claim": "All 83 entities are created on every install",
+  "claim": "All 84 entities are created on every install",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented=83 measured=83",
+  "result": "documented=84 measured=84",
   "verdict": "true",
   "truth": ""
  },
@@ -29,18 +29,18 @@
  {
   "id": "C4",
   "source": "README.md:### Buttons",
-  "claim": "Buttons (6 total)",
+  "claim": "Buttons (7 total)",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented=6 measured=6",
+  "result": "documented=7 measured=7",
   "verdict": "true",
   "truth": ""
  },
  {
   "id": "C5",
   "source": "docs/architecture.md:mermaid",
-  "claim": "83 entities / 62 sensors / 6 binary sensors / 6 buttons / 7 switches / 1 climate / 1 datetime",
+  "claim": "84 entities / 62 sensors / 6 binary sensors / 7 buttons / 7 switches / 1 climate / 1 datetime",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented=(83, 62, 6, 6, 7, 1, 1) measured=(83, 62, 6, 6, 7, 1, 1)",
+  "result": "documented=(84, 62, 6, 7, 7, 1, 1) measured=(84, 62, 6, 7, 7, 1, 1)",
   "verdict": "true",
   "truth": ""
  },
@@ -112,7 +112,7 @@
   "source": "README.md:### Buttons",
   "claim": "the button table names exactly the buttons the platform constructs",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented=['Learning Finalize Debug Collection', 'Learning Reset Comfort Weight', 'Learning Reset Heat Loss', 'Learning Run System Identification', 'Optimize Now', 'Prediction Accuracy Diagnose Last Interval'] measured=['Learning Finalize Debug Collection', 'Learning Reset Comfort Weight', 'Learning Reset Heat Loss', 'Learning Run System Identification', 'Optimize Now', 'Prediction Accuracy Diagnose Last Interval']",
+  "result": "documented=['Learning Finalize Debug Collection', 'Learning Measure Power Response', 'Learning Reset Comfort Weight', 'Learning Reset Heat Loss', 'Learning Run System Identification', 'Optimize Now', 'Prediction Accuracy Diagnose Last Interval'] measured=['Learning Finalize Debug Collection', 'Learning Measure Power Response', 'Learning Reset Comfort Weight', 'Learning Reset Heat Loss', 'Learning Run System Identification', 'Optimize Now', 'Prediction Accuracy Diagnose Last Interval']",
   "verdict": "true",
   "truth": ""
  },
@@ -1030,7 +1030,7 @@
   "source": "README.md",
   "claim": "the Swedish translation actually differs from the English entity names",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "0 of 90 entity names identical in sv and en",
+  "result": "0 of 91 entity names identical in sv and en",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index 13b965ccbf..09914f4484 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -4,11 +4,11 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 
 | id | source | claim | check | result | verdict | if false, the truth |
 |---|---|---|---|---|---|---|
-| C1 | `README.md:Entities` | All 83 entities are created on every install | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=83 measured=83 | **true** |  |
+| C1 | `README.md:Entities` | All 84 entities are created on every install | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=84 measured=84 | **true** |  |
 | C2 | `README.md:### Sensors` | Sensors (62 total) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=62 measured=62 | **true** |  |
 | C3 | `README.md:### Binary Sensors` | Binary Sensors (6 total) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=6 measured=6 | **true** |  |
-| C4 | `README.md:### Buttons` | Buttons (6 total) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=6 measured=6 | **true** |  |
-| C5 | `docs/architecture.md:mermaid` | 83 entities / 62 sensors / 6 binary sensors / 6 buttons / 7 switches / 1 climate / 1 datetime | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=(83, 62, 6, 6, 7, 1, 1) measured=(83, 62, 6, 6, 7, 1, 1) | **true** |  |
+| C4 | `README.md:### Buttons` | Buttons (7 total) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=7 measured=7 | **true** |  |
+| C5 | `docs/architecture.md:mermaid` | 84 entities / 62 sensors / 6 binary sensors / 7 buttons / 7 switches / 1 climate / 1 datetime | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=(84, 62, 6, 7, 7, 1, 1) measured=(84, 62, 6, 7, 7, 1, 1) | **true** |  |
 | C6 | `README.md:Entities` | Twenty entities are disabled by default, and these are they (#1335) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Buffer Tank Temperature', 'Compressor Frequency Advisor', 'Compressor Starts', 'Cost Contract Comparison', 'Cost Monthly Peak Power', 'Cost Power Headroom', 'DHW Heavy Day Demand', 'DHW Mixed Water', 'DHW Temperature', 'Floor Heating Return Temperature', 'Heat-Curve Displace', 'Heat-Curve Effective Displace', 'Lower Floor Temperature', 'Measured Power', 'Slab Temperature (Estimated)', 'Solar Surplus Forecast', 'Upper Floor Temperature', 'Valve Target Recommendation', 'Wood Cheaper Than Heat Pump', 'Wood-Burn Night Advisor'] measured=['Buffer Tank Temperature', 'Compressor Frequency Advisor', 'Compressor Starts', 'Cost Contract Comparison', 'Cost Monthly Peak Power', 'Cost Power Headroom', 'DHW Heavy Day Demand', 'DHW Mixed Water', 'DHW Temperature', 'Floor Heating Return Temperature', 'Heat-Curve Displace', 'Heat-Curve Effective Displace', 'Lower Floor Temperature', 'Measured Power', 'Slab Temperature (Estimated)', 'Solar Surplus Forecast', 'Upper Floor Temperature', 'Valve Target Recommendation', 'Wood Cheaper Than Heat Pump', 'Wood-Burn Night Advisor'] | **true** |  |
 | C7 | `README.md:Entities` | exactly twenty entities are disabled by default (#1335) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=20 measured=20 | **true** |  |
 | C8 | `README.md:### Sensors` | the sensor table names exactly the sensors the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Buffer Tank Temperature', 'Compressor Frequency Advisor', 'Compressor Starts', 'Cost Baseline', 'Cost Contract Comparison', 'Cost Electricity Price (now)', 'Cost Monthly Peak Power', 'Cost Power Headroom', 'Cost Predicted', 'DHW Cost (lifetime)', 'DHW Energy (lifetime)', 'DHW Heating Cost (next 24 h)', 'DHW Heating Schedule', 'DHW Heavy Day Demand', 'DHW Mixed Water', 'DHW Setpoint Advisor', 'DHW Temperature', 'Floor Heating Return Temperature', 'Heat Pump Action', 'Heat-Curve Displace', 'Heat-Curve Effective Displace', 'Indoor Temperature (Optimizer)', 'Indoor Temperature (Predicted)', 'Last Optimization', 'Learning Comfort Weight', 'Learning Estimated COP', 'Learning Model Status', 'Learning Observed COP', 'Lifetime Space Heating Cost', 'Lifetime Space Heating Energy', 'Lifetime Total Energy', 'Lifetime Total Heating Cost', 'Lower Floor Temperature', 'Measured Power', 'Model Restart Advisor', 'Next Optimization', 'Optimal Setpoint', 'Optimization Mode', 'Optimization Schedule', 'Optimization Schedule Steps', 'Optimization Status', 'Outdoor Temperature (Optimizer)', 'Plan DHW Heating (next 24 h)', 'Plan Monthly Savings', 'Plan Narrative', 'Plan Optimization Score', 'Plan Predicted Savings', 'Plan Savings Percentage', 'Plan Space Heating (next 24 h)', 'Prediction Accuracy', 'Predictive Optimization Insight', 'Recommended Power', 'Sensor-Gap Advisor', 'Slab Temperature (Estimated)', 'Solar Heat Gain', 'Solar Irradiance', 'Solar Surplus Forecast', 'Thermal Battery Charge', 'Thermal Battery Energy', 'Upper Floor Temperature', 'Valve Target Recommendation', 'Wood-Burn Night Advisor'] measured=['Buffer Tank Temperature', 'Compressor Frequency Advisor', 'Compressor Starts', 'Cost Baseline', 'Cost Contract Comparison', 'Cost Electricity Price (now)', 'Cost Monthly Peak Power', 'Cost Power Headroom', 'Cost Predicted', 'DHW Cost (lifetime)', 'DHW Energy (lifetime)', 'DHW Heating Cost (next 24 h)', 'DHW Heating Schedule', 'DHW Heavy Day Demand', 'DHW Mixed Water', 'DHW Setpoint Advisor', 'DHW Temperature', 'Floor Heating Return Temperature', 'Heat Pump Action', 'Heat-Curve Displace', 'Heat-Curve Effective Displace', 'Indoor Temperature (Optimizer)', 'Indoor Temperature (Predicted)', 'Last Optimization', 'Learning Comfort Weight', 'Learning Estimated COP', 'Learning Model Status', 'Learning Observed COP', 'Lifetime Space Heating Cost', 'Lifetime Space Heating Energy', 'Lifetime Total Energy', 'Lifetime Total Heating Cost', 'Lower Floor Temperature', 'Measured Power', 'Model Restart Advisor', 'Next Optimization', 'Optimal Setpoint', 'Optimization Mode', 'Optimization Schedule', 'Optimization Schedule Steps', 'Optimization Status', 'Outdoor Temperature (Optimizer)', 'Plan DHW Heating (next 24 h)', 'Plan Monthly Savings', 'Plan Narrative', 'Plan Optimization Score', 'Plan Predicted Savings', 'Plan Savings Percentage', 'Plan Space Heating (next 24 h)', 'Prediction Accuracy', 'Predictive Optimization Insight', 'Recommended Power', 'Sensor-Gap Advisor', 'Slab Temperature (Estimated)', 'Solar Heat Gain', 'Solar Irradiance', 'Solar Surplus Forecast', 'Thermal Battery Charge', 'Thermal Battery Energy', 'Upper Floor Temperature', 'Valve Target Recommendation', 'Wood-Burn Night Advisor'] | **true** |  |
@@ -16,7 +16,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C10 | `README.md:### Sensors` | every row whose Notes begin `Diagnostic` is EntityCategory.DIAGNOSTIC, and no other row is | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | mismatches=[] | **true** |  |
 | C11 | `README.md:### Sensors` | every row whose Notes say `disabled by default` has entity_registry_enabled_default False, and no other row does | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | mismatches=[] | **true** |  |
 | C12 | `README.md:### Binary Sensors` | the binary-sensor table names exactly the binary sensors the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] measured=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] | **true** |  |
-| C13 | `README.md:### Buttons` | the button table names exactly the buttons the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Learning Finalize Debug Collection', 'Learning Reset Comfort Weight', 'Learning Reset Heat Loss', 'Learning Run System Identification', 'Optimize Now', 'Prediction Accuracy Diagnose Last Interval'] measured=['Learning Finalize Debug Collection', 'Learning Reset Comfort Weight', 'Learning Reset Heat Loss', 'Learning Run System Identification', 'Optimize Now', 'Prediction Accuracy Diagnose Last Interval'] | **true** |  |
+| C13 | `README.md:### Buttons` | the button table names exactly the buttons the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Learning Finalize Debug Collection', 'Learning Measure Power Response', 'Learning Reset Comfort Weight', 'Learning Reset Heat Loss', 'Learning Run System Identification', 'Optimize Now', 'Prediction Accuracy Diagnose Last Interval'] measured=['Learning Finalize Debug Collection', 'Learning Measure Power Response', 'Learning Reset Comfort Weight', 'Learning Reset Heat Loss', 'Learning Run System Identification', 'Optimize Now', 'Prediction Accuracy Diagnose Last Interval'] | **true** |  |
 | C14 | `README.md:Switches` | Optimizer Active, Away, Block DHW, Block Space Heating, DHW Boost, Boost Space Heating and External Heat Block Override are the switches | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] measured=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] | **true** |  |
 | C15 | `README.md:## Services` | 15 services are registered under the heatpump_optimizer domain | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=15 measured=15 | **true** |  |
 | C16 | `docs/configuration.md:## Services` | 15 services are registered | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=15 measured=15 | **true** |  |
@@ -118,7 +118,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C112 | `strings.json + translations/*.json` | every translation file carries exactly the keys strings.json declares | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | languages=['de', 'en', 'sv'], missing={'de': 0, 'en': 0, 'sv': 0}, extra={'de': 0, 'en': 0, 'sv': 0} | **true** |  |
 | C113 | `README.md` | entity names are translated into English, Swedish and German | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['de', 'en', 'sv'] measured=['de', 'en', 'sv'] | **true** |  |
 | C114 | `README.md` | every entity's display name comes from the translation files | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | untranslated=[] | **true** |  |
-| C115 | `README.md` | the Swedish translation actually differs from the English entity names | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 0 of 90 entity names identical in sv and en | **true** |  |
+| C115 | `README.md` | the Swedish translation actually differs from the English entity names | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 0 of 91 entity names identical in sv and en | **true** |  |
 | C116 | `README.md` | the integration domain is heatpump_optimizer | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='heatpump_optimizer' measured='heatpump_optimizer' | **true** |  |
 | C117 | `manifest.json` | config_flow is declared | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=True measured=True | **true** |  |
 | C118 | `README.md` | the documentation url in the manifest points at the project | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='https://github.com/tvofi/heatpump_optimizer' measured='https://github.com/tvofi/heatpump_optimizer' | **true** |  |
diff --git a/dev/programme/delivery/3933.md b/dev/programme/delivery/3933.md
new file mode 100644
index 0000000000..a9714c6a5f
--- /dev/null
+++ b/dev/programme/delivery/3933.md
@@ -0,0 +1 @@
+- [#3933](https://github.com/tvofi/heatpump_optimizer/pull/3933) — **open**, R11-SEAM-learners part 2 of 3: carries 5-9 (R11-SEAM-learners)
diff --git a/docs/architecture.md b/docs/architecture.md
index ee783737c1..d653645ae6 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -28,7 +28,7 @@ flowchart TB
         states["Entity states<br/>temperatures, power, tank probes,<br/>presence, humidity"]
 
         subgraph glue["Integration glue — imports homeassistant"]
-            entities["Entity layer<br/>83 entities<br/>62 sensors, 6 binary sensors,<br/>6 buttons, 7 switches,<br/>1 climate, 1 datetime"]
+            entities["Entity layer<br/>84 entities<br/>62 sensors, 6 binary sensors,<br/>7 buttons, 7 switches,<br/>1 climate, 1 datetime"]
             ui["config_flow · services · frontend<br/>repairs · diagnostics · notifier"]
             reader["inputs.py — InputReader<br/>freshness and unit guards"]
             coord["coordinator.py<br/>HeatPumpOptimizerCoordinator<br/>the orchestration seam"]
diff --git a/docs/configuration.md b/docs/configuration.md
index d3b5d85467..d6fbab4516 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -307,7 +307,7 @@ Saving this page moves to the review screen.
 
 Every route ends here: a read-only picture of what you described, the zones,
 the tanks and every sensor slot with what is assigned to it. Confirming it is
-what creates the entry. All 83 entities appear at once and the first plan is
+what creates the entry. All 84 entities appear at once and the first plan is
 solved within one optimization interval.
 
 ### Reauthenticate Tibber
@@ -1209,7 +1209,7 @@ opt-in learners are on **Advanced learning features**.
 | Ignore sensors that stop updating | on | on/off | A dead battery leaves a normal-looking value in place forever. With this on, an old value is treated as missing and learning pauses instead of learning the flatline. |
 | Allow this much extra age | 1.0 | 0.5–10.0, 0.5 steps | Raise it if sensors that deliberately report rarely are being flagged. |
 | Learn my comfort preference from overrides | off | on/off | Every temperature override says the plan went too far one way. This adjusts the comfort weight from that, shows the result on its own sensor, and has a reset button. |
-| Allow a one-off measurement experiment | off | on/off | Lets the optimizer run a small deliberate heating step on a mild, cheap night to measure your house directly instead of inferring it over weeks. Kept too small to notice, and stopped if the temperature drifts. |
+| Allow a one-off measurement experiment | off | on/off | Lets the optimizer run deliberate heating experiments on a mild, cheap night, and only after you press one of their buttons: a heating step that measures your house directly instead of inferring it over weeks, a probe that runs the heat pump at its top to measure its real maximum, and a sweep that holds it at up to five levels across its power range. The house step is kept too small to notice. The probe and the sweep drive the heat pump to the ends of its range for up to two and a half hours and pause hot water meanwhile. Each stops if the room temperature drifts. |
 | Collect a week of debug data | off | on/off | Records one small row per optimization cycle and one full snapshot a day for seven days, then stops by itself. Download diagnostics then carries the week for a bug report. The `debug_collect` service and the Learning Finalize Debug Collection button drive the same collection. |
 | Estimate prices past the published horizon | on | on/off | Tomorrow's prices arrive around 13:00. Until then this uses your learned daily price shape instead of a flat repeat, and the plan marks which hours are estimated. |
 
diff --git a/docs/how-it-works.md b/docs/how-it-works.md
index 00b8bfc18e..1461cbfce4 100644
--- a/docs/how-it-works.md
+++ b/docs/how-it-works.md
@@ -1248,9 +1248,9 @@ Self-learning and diagnostics, and then trigger it with the **Run System
 Identification** button — until the option is on, that button does nothing but
 log that identification is disabled.
 
-**The ceiling probe.** Once the house has converged, or while the fit waits
-for its 30-day gap, the same button arms a second experiment where the install
-can run it: **Pump duty control** set to Control, the space set-point written
+**The ceiling probe.** While the pump's maximum is not learned yet, and after
+that once the house has converged or while the fit waits for its 30-day gap,
+the same button arms a second experiment where the install can run it: **Pump duty control** set to Control, the space set-point written
 as a flow or return temperature, a power meter on the heat pump, and the plan
 not writing compressor power itself (a compressor frequency entity with its
 control set to Control skips the probe, since the plan already sets the draw
@@ -1270,6 +1270,40 @@ at most every 7 days until a maximum is learned and every 30 days after. The
 **Learning Model Status** sensor publishes the maximum in use and where it came
 from (`pump_max_power`, `pump_max_power_source`, `pump_max_power_reason`), and
 the last experiment's kind, phase and result in `system_identification_outcome`.
+When a press arms something, that result says which experiment and why: the
+probe comes first while the maximum is unlearned, because the maximum sets the
+power every plan books and the fit only refines the house.
+
+**The power-response sweep.** A third experiment, armed only by its own button,
+**Learning Measure Power Response**, on an install that can run the probe. It
+measures how much the pump draws at a held water set-point, which the plan
+today takes from a straight line between the *Heating flow ceiling* and the
+inlet temperature plus the minimum lift. On the same kind of night it settles
+for an hour, then commands up to five levels across the configured power
+range, half an hour each, lowest first. The set-points for all levels are
+worked out once, from the inlet temperature when the first level starts, and
+each is then held unchanged with the power feedback off, so the draw read
+beside it is the pump's own answer to that set-point. It needs at least 8 K
+between the ceiling and the floor set-point, and waits with "the water is too
+warm for a sweep" until it has them.
+
+How many levels run is decided before the first one: the room is predicted
+twice, once with every level delivering the pump's full heat and once with
+none delivered, and the most levels that keep both inside the comfort bound
+are used, at least two, taking first the levels with the fewest readings so
+far. A flat price is allowed. Before each further level the hour and the price
+are checked again, and the sweep ends early, keeping what it measured, if the
+night window has closed or the price has risen out of the cheapest 30 %.
+Hot water pauses during the levels, up to two and a half hours, except that a
+tank below the pump's own hot-water start temperature is served first. The
+most a sweep can use is the number of levels times half an hour times **Heat
+pump max power** (10 kWh for five levels at 4 kW); the button's result states
+that figure when it arms, and the energy actually metered is in Download
+diagnostics afterwards, with the minutes each level ran steadily, its held
+set-point and its mean draw. The level held at the top set-point also counts
+towards the learned maximum above. A sweep changes no setting and no learned
+value besides that: its intervals are left out of the efficiency learning, as
+the probe's and the fit's are, and out of the running power range.
 
 The minimum is learned from the meter too, from the runs the plan asked at the
 minimum in force: the configured **Heat pump min power**, or the learned
diff --git a/tests/closures.json b/tests/closures.json
index 756b1b4e9b..57fb7e7d5b 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -2952,6 +2952,7 @@
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
    "custom_components/heatpump_optimizer/boost.py",
+   "custom_components/heatpump_optimizer/button.py",
    "custom_components/heatpump_optimizer/circulation.py",
    "custom_components/heatpump_optimizer/comfort_band.py",
    "custom_components/heatpump_optimizer/comfort_floor.py",
@@ -3053,6 +3054,7 @@
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/button.py",
    "tests/hastub/homeassistant/components/diagnostics.py",
    "tests/hastub/homeassistant/components/mqtt.py",
    "tests/hastub/homeassistant/components/recorder/__init__.py",
@@ -3067,6 +3069,7 @@
    "tests/hastub/homeassistant/helpers/config_validation.py",
    "tests/hastub/homeassistant/helpers/device_registry.py",
    "tests/hastub/homeassistant/helpers/entity.py",
+   "tests/hastub/homeassistant/helpers/entity_platform.py",
    "tests/hastub/homeassistant/helpers/entity_registry.py",
    "tests/hastub/homeassistant/helpers/event.py",
    "tests/hastub/homeassistant/helpers/issue_registry.py",
@@ -3078,6 +3081,7 @@
    "tests/hastub/homeassistant/loader.py",
    "tests/hastub/homeassistant/util/__init__.py",
    "tests/hastub/homeassistant/util/dt.py",
+   "tests/profiles.py",
    "tools/devices/gen_device_fixtures.py"
   ],
   "tests/finite_boundary.py": [
@@ -5097,6 +5101,7 @@
    "dev/audit/harnesses/drain_admission_probe.py",
    "dev/audit/harnesses/draw_map_linearity.py",
    "dev/audit/harnesses/draw_map_rows.py",
+   "dev/audit/harnesses/draw_map_sweep.py",
    "dev/audit/harnesses/draw_range_evidence.py",
    "dev/audit/harnesses/dual_path.py",
    "dev/audit/harnesses/early_cutoff_closed_loop.py",
@@ -6776,7 +6781,7 @@
   },
   "tests/features_surface.py": {
    "rc": 0,
-   "seconds": 2.8
+   "seconds": 13.1
   },
   "tests/finite_boundary.py": {
    "rc": 0,
diff --git a/tests/entities.py b/tests/entities.py
index c2efded266..569c18736f 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -7864,10 +7864,11 @@ R.section("Buttons")
 
 buttons = collect(button)
 btn_by_name = {display_name("button", b): b for b in buttons}
-R.check("six buttons are added", len(buttons) == 6, str(len(buttons)))
+R.check("seven buttons are added", len(buttons) == 7, str(len(buttons)))
 for name in (
     "Optimize Now",
     "Learning Run System Identification",
+    "Learning Measure Power Response",
     "Learning Reset Comfort Weight",
     "Learning Finalize Debug Collection",
     "Prediction Accuracy Diagnose Last Interval",
@@ -28258,6 +28259,8 @@ R.check(
 _ACTION_PRODUCERS = {
     "optimizer.py": {"get_current_action", "_idle_action"},
     "coordinator.py": {"_fixed_mode_action", "_run_system_identification"},
+    # The experiment's command over the plan (R10-DRAW-MAP-EVIDENCE part B).
+    "sysid.py": {"override_action"},
 }
 _emitted_modes = set()
 for _fname, _names in _ACTION_PRODUCERS.items():
diff --git a/tests/features.py b/tests/features.py
index ade0e976e4..318a61f6d8 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -52213,7 +52213,7 @@ _RC2_ROWS += [
      ("coordinator._house_heat_loss_scale", 1.0)),
     (_rc2_button.ForceOptimizationButton, "async_press", (), ("mode", "auto"), None),
     (_rc2_button.DiagnoseIntervalButton, "async_press", (), ("mode", "auto"), None),
-    (_rc2_button.SystemIdentificationButton, "async_press", (), ("mode", "auto"), None),
+    (_rc2_button.SystemIdentificationButton, "async_press", (), ("mode", "auto"), None), (_rc2_button.PowerResponseSweepButton, "async_press", (), ("mode", "auto"), None),
     # The final flag lives in the debug store, not on the coordinator.
     (_rc2_button.DebugFinalizeButton, "async_press", (), ("mode", "auto"), None),
 ]
@@ -86107,11 +86107,12 @@ for _sr_name in ("coordinator.py", "boost.py"):
             _sr_adopt_sites.append((_sr_name, _sr_node.lineno, "plan"))
             continue
         # A builder method (``_fixed_mode_action``) hands over one of its own
-        # mode-keyed dict literals, so each of those is a site.
-        _sr_dicts = [_sr_arg]
+        # mode-keyed dict literals, so each of those is a site (read, reasons too, in a sibling module's).
+        _sr_dicts, _sr_home = [_sr_arg], _sr_mod
         if isinstance(_sr_arg, _sr_ast.Call):
+            _sr_home = next((_o for _o in [getattr(_sr_mod, getattr(getattr(_sr_arg.func, "value", None), "id", ""), None)] if getattr(_o, "__file__", None)), _sr_mod)
             _sr_dicts = [
-                _d for _f in _sr_ast.walk(_sr_tree)
+                _d for _f in _sr_ast.walk(_sr_ast.parse(_sr_Path(_sr_home.__file__).read_text()))
                 if isinstance(_f, _sr_ast.FunctionDef)
                 and _f.name == getattr(_sr_arg.func, "attr", None)
                 for _d in _sr_ast.walk(_f)
@@ -86139,7 +86140,7 @@ for _sr_name in ("coordinator.py", "boost.py"):
             for _sr_key in ("space_reason", "dhw_reason"):
                 _sr_value = _sr_keys.get(_sr_key)
                 _sr_code = (
-                    getattr(_sr_mod, _sr_value.id, None)
+                    getattr(_sr_home, _sr_value.id, None)
                     if isinstance(_sr_value, _sr_ast.Name)
                     else _sr_value.value
                     if isinstance(_sr_value, _sr_ast.Constant)
@@ -93298,7 +93299,7 @@ R.check(
     "nothing, nor does a ceiling draw at the idle draw or a sub-ceiling one; the same "
     "1.4 kW with the ceiling written does",
     _cp_dr.is_running_space(1.4, 5.0, 0.0, frozen=False, distorted=False, defrost=False)
-    and [d for d, _t in _cp_held.ceiling] == [1.4],
+    and [d for d, *_ in _cp_held.ceiling] == [1.4],
     f"{list(_cp_held.ceiling)}",
 )
 # The latch (F6, F7): 48 ceiling samples through ``observe`` on an empty
@@ -93320,7 +93321,7 @@ R.check(
         _cp_latch_s, _cp_params(), _CpNS(plan_writes_power=lambda: False, can_duty_cycle=lambda: False),
         _CP_NOW + 47 * 1800.0,
     ) == {**_cp_latch_s.summary(), "effective_min_kw": None, "effective_max_kw": None,
-          "learned_max_kw": 3.0},
+          "learned_max_kw": 3.0, "last_sweep": None},
     f"window {_cp_latch_w.engaged} {_cp_latch_w.planned(1.0, 5.0)} store {_cp_latch_s.engaged}",
 )
 
@@ -93378,7 +93379,7 @@ _cp_junk = _cp_dr.DrawRange.from_dict({
 })
 R.check(
     "an unreadable store row is dropped, not the record; a non-count overdraw reads 0",
-    list(_cp_junk.ceiling) == [(3.0, _CP_NOW)] and _cp_junk.overdraws == 0,
+    list(_cp_junk.ceiling) == [(3.0, _CP_NOW, "probe")] and _cp_junk.overdraws == 0,
     f"{list(_cp_junk.ceiling)} {_cp_junk.overdraws}",
 )
 
@@ -93428,13 +93429,12 @@ _cp_armable = {
         _cp_cfg(), _CP_T0, None, 482, _cp_dr.DrawRange(), _CP_T0 - timedelta(days=3)),
 }
 R.check(
-    "the kind: the fit while unconverged (150, 199), the probe once converged where "
-    "the install can run one, and a published refusal where it cannot",
+    "the kind: the fit while unconverged (150, 199), the probe once converged where the install can run one (no learned top here), a refusal where it cannot",
     _cp_armable["unconverged"] == ("fit", "") and _cp_armable["199"] == ("fit", "")
-    and _cp_armable["converged, probe"] == ("ceiling_probe", "")
+    and _cp_armable["converged, probe"] == ("ceiling_probe", "the pump's top is not learned yet")
     and _cp_armable["converged, no probe"][0] is None
     and "house already converged" in _cp_armable["converged, no probe"][1]
-    and _cp_armable["fit clock, probe"] == ("ceiling_probe", ""),
+    and _cp_armable["fit clock, probe"] == ("ceiling_probe", "the pump's top is not learned yet"),
     f"{_cp_armable}",
 )
 R.check(
@@ -93574,7 +93574,7 @@ def _cp_coord(samples=482, **config):
 
 _cp_c_probe = _cp_coord(**_CP_PROBE_CFG)
 _cp_c_none = _cp_coord()
-_cp_c_fit = _cp_coord(samples=150, **_CP_PROBE_CFG)
+_cp_c_fit = _cp_coord(samples=150)  # one that can probe, top unlearned, arms the probe first
 R.check(
     "the button's route: a converged flow-metered install arms the probe, a converged "
     "duty-cycling one is refused with the reason, an unconverged one arms the fit",
@@ -94042,7 +94042,7 @@ R.check(
 )
 R.check(
     "the probe's clock is inclusive: exactly 7 days after the newest store sample arms it",
-    _cp_sid.armable(_cp_cfg(), _CP_T0, None, 482, _cp_probe_store(4, 7), None) == ("ceiling_probe", ""),
+    _cp_sid.armable(_cp_cfg(), _CP_T0, None, 482, _cp_probe_store(4, 7), None) == ("ceiling_probe", "the pump's top is not learned yet"),
 )
 _cp_fit200 = _cp_sid.SystemIdentification(_cp_cfg())
 _cp_fit200.arm(_CP_T0, learner_samples=0)
@@ -94084,7 +94084,7 @@ _cp_rows = _cp_dr.DrawRange.from_dict({
 })
 R.check(
     "a stored row at the standby floor is dropped, one above it kept; a negative count reads 0",
-    [d for d, _t in _cp_rows.ceiling] == [0.26] and _cp_rows.overdraws == 0,
+    [d for d, *_ in _cp_rows.ceiling] == [0.26] and _cp_rows.overdraws == 0,
 )
 _cp_plain = _cp_arbitrate({"mode": "eco", "power": 0.0}, power_schedule=(5.0,))
 R.check(
@@ -94146,7 +94146,7 @@ R.check(
 
 def _cp_begin(house, cop=3.0, kind="fit"):
     s = _cp_sid.SystemIdentification(_cp_cfg())
-    s.arm(_CP_T0, learner_samples=0 if kind == "fit" else 482, probe=_cp_dr.DrawRange())
+    s.arm(_CP_T0, learner_samples=0 if kind == "fit" else 482, probe=None if kind == "fit" else _cp_dr.DrawRange())
     s.phase, s._baseline_temp = _cp_sid.PHASE_SETTLING, 21.0
     s._begin_step_phase(_CP_T0, 2.0, 5.0, cop, house)
     return s.phase == _cp_sid.PHASE_STEP, s._step_power, s.phase
diff --git a/tests/features_surface.py b/tests/features_surface.py
index fdd2210b02..7edc96a8fe 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -623,6 +623,1641 @@ R.check(
     f"events={len(_fl_events.episodes)} cycles={len(_fl_cycles.episodes)}",
 )
 
+# --- R10-DRAW-MAP-EVIDENCE part B (design/R10-DRAW-MAP-EVIDENCE at 9aa450f5,
+# approved at design-verdict f10dd418, its notes r12 and r14 to r18, and the
+# owner's rulings of 2026-11-14). This is the power-response sweep, armed only by its
+# own button. It holds up to five levels of the band at one set-point each. Its
+# intervals feed the map rows and, at the band top, the ceiling store, and
+# nothing else; and the button arms the ceiling probe before the fit where
+# the pump's top is unlearned. Synthetic fixtures throughout.
+R.section("R10-DRAW-MAP-EVIDENCE part B: the power-response sweep and the ceiling evidence")
+# The fixtures this span's checks read from tests/features.py, rebuilt here (a seam script shares no process with the frozen file).
+from datetime import datetime, timedelta, timezone
+from harness import FakeHass, FakeState, Results, UTC, SHIPPED_CATALOGUES, TRANSLATED_LANGS, minutes_ago, with_config
+from profiles import solve_inputs  # noqa: E402
+import numpy as np
+from heatpump_optimizer.entry_config import EntryConfig
+from heatpump_optimizer.sysid import (
+    HousePlant,
+    PHASE_ARMED,
+    PHASE_DONE,
+    SysIdConfig,
+    SystemIdentification,
+)
+from heatpump_optimizer.thermal_model import (
+    ThermalModel, ThermalParameters, ThermalState, WeatherSeries)
+_spread_prices = np.full(96, 1.80)
+_spread_prices[np.arange(96) * 0.25 < 5] = 0.90
+_spread_prices[(np.arange(96) * 0.25 >= 16) & (np.arange(96) * 0.25 < 20)] = 7.40
+from datetime import datetime, timezone as _tz_wf
+from types import SimpleNamespace as _PaNS  # noqa: E402
+from harness import FakeEntry as _pa_entry  # noqa: E402
+from heatpump_optimizer.const import MODE_AUTO as _PA_AUTO, MODE_OFF as _PA_OFF  # noqa: E402
+import asyncio as _cp_aio  # noqa: E402
+from types import SimpleNamespace as _CpNS  # noqa: E402
+from harness import FakeEntry as _CpEntry  # noqa: E402
+from heatpump_optimizer import boost as _cp_boost  # noqa: E402
+from heatpump_optimizer import coordinator as _cp_cmod  # noqa: E402
+from heatpump_optimizer import draw_range as _cp_dr  # noqa: E402
+from heatpump_optimizer import sysid as _cp_sid  # noqa: E402
+_CP_T0 = datetime(2026, 1, 10, 23, 0, tzinfo=UTC)
+_CP_OPTS = ("Heating", "DHW (Hot Water)", "Heating + DHW")
+_CP_LEAKY = _cp_sid.HousePlant(ua=0.35, capacity=12.0, gains=0.3)
+_CP_TIGHT = _cp_sid.HousePlant(ua=0.12, capacity=4.0, gains=0.3)
+_CP_WEE = _cp_sid.HousePlant(ua=0.05, capacity=1.2, gains=0.3)
+def _cp_cfg(**kw):
+    return _cp_sid.SysIdConfig(**kw)
+_CP_COORD_DATA = {"tibber_token": "x", "weather_entity": "weather.home"}
+_CP_PROBE_CFG = {
+    "pump_duty_mode": "control", "space_setpoint_unit": "flow",
+    "space_setpoint_entity": "number.water_set", "heat_pump_power_entity": "sensor.hp_power",
+}
+def _cp_coord(samples=482, **config):
+    c = _cp_cmod.HeatPumpOptimizerCoordinator(FakeHass(), _CpEntry(data={**_CP_COORD_DATA, **config}))
+    c._house_heat_loss_samples = samples
+    with_config(c, {"system_identification_enabled": True})
+
+    c.arm_system_identification()
+    return c
+def _cp_sysid_cycle(host):
+    async def _unusable(hass, fn, *args):
+        raise _cp_cmod.ProcessWorkerUnavailable("features: executor route")
+
+    real, _cp_cmod._await_process = _cp_cmod._await_process, _unusable
+    try:
+        return _cp_aio.run(host._run_system_identification(np.array([1.0])))
+    finally:
+        _cp_cmod._await_process = real
+_CPD_CAP = _CpNS(plan_writes_power=lambda: False)
+def _cp_begin(house, cop=3.0, kind="fit"):
+    s = _cp_sid.SystemIdentification(_cp_cfg())
+    # The fit on an install that cannot probe: one that can arms the probe first.
+    s.arm(_CP_T0, learner_samples=0 if kind == "fit" else 482, probe=None if kind == "fit" else _cp_dr.DrawRange())
+    s.phase, s._baseline_temp = _cp_sid.PHASE_SETTLING, 21.0
+    s._begin_step_phase(_CP_T0, 2.0, 5.0, cop, house)
+    return s.phase == _cp_sid.PHASE_STEP, s._step_power, s.phase
+class _CpOnCfg(dict):
+    system_identification_enabled = True
+import asyncio as _fb_aio  # noqa: E402
+import random as _fb_random  # noqa: E402
+from heatpump_optimizer import pump_arbiter as _fb_pa  # noqa: E402
+_FB_T0 = datetime(2026, 1, 12, 8, 0, tzinfo=UTC)
+_FB_SET = "number.fb_return_set"
+_FB_RETURN = "sensor.fb_return"
+_FB_IDS = __import__("itertools").count()
+_FB_LIMIT_KEYS = ("space_setpoint_low_limit_entity", "space_setpoint_high_limit_entity")
+_FB_LIMITS = ("sensor.fb_low_limit", "sensor.fb_high_limit")
+class _FbCoord:
+    """The published surface the arbiter reads, with the meter and defrost
+    flag the simulation sets each pass."""
+
+    def __init__(self, *, unit="return", power_entity=True, feedback=None, lift=0.5,
+                 ceiling=32.0, plan_kw=0.53, step=0.1, mode=None, limits=(None, None)):
+        self.hass = FakeHass({
+            _FB_SET: FakeState("26.0", attributes={"min": 15, "max": 45, "step": step}),
+            _FB_RETURN: FakeState("25.9", unit="°C"),
+        })
+        config = {
+            "pump_duty_mode": "control", "space_setpoint_entity": _FB_SET,
+            "space_setpoint_unit": unit, "heat_pump_return_temp_entity": _FB_RETURN,
+            "flow_min_lift_k": lift, "flow_heat_c": ceiling,
+        }
+        # The controller's own limits on the set-point as sensors (a Luxtronik's
+        # inputs 10104 and 10103): a FakeState, or a state string, per side.
+        for key, entity, limit in zip(_FB_LIMIT_KEYS, _FB_LIMITS, limits):
+            if limit is not None:
+                config[key] = entity
+                self.hass.states.set(entity, limit if isinstance(limit, FakeState)
+                                     else FakeState(str(limit), unit="°C"))
+        if power_entity:
+            config["heat_pump_power_entity"] = "sensor.fb_power"
+        if feedback is not None:
+            config["space_setpoint_power_feedback"] = feedback
+        self._config = EntryConfig.from_mapping(config)
+        self._mode = mode or _PA_AUTO
+        self._current_action = {"mode": "eco"}
+        stamps = [_FB_T0 + timedelta(minutes=15 * i) for i in range(24)]
+        plan = list(plan_kw) if isinstance(plan_kw, (list, tuple)) else [plan_kw] * 24
+        self._optimization_result = _PaNS(
+            timestamps=stamps, power_schedule=plan,
+            dhw_power_schedule=[0.0] * 24, optimal_setpoints=[21.0] * 24)
+        self._thermal_model = _PaNS(
+            params=_PaNS(min_electrical_power=0.53), curve_flow_temp=lambda _o: 34.0)
+        self._thermal_params = _PaNS(
+            dhw_setpoint=48.0, dhw_max_temp=48.0, min_electrical_power=0.53, max_electrical_power=2.2)
+        self._current_state = _PaNS(outdoor_temperature=4.0, room_temperature=21.0)
+        # Weak-referenceable, as a real entry is: a space write arms off_restore.
+        self.entry = _pa_entry(entry_id=f"fb{next(_FB_IDS)}")
+        self.power = None
+        self.defrosting = False
+
+    def arbiter_inputs(self):
+        return _fb_pa.ArbiterInputs(
+            hass=self.hass, config=self._config, mode=self._mode,
+            plan=self._optimization_result, plan_stale=False, entry_released=False,
+            state=self._current_state, thermal=self._thermal_model,
+            params=self._thermal_params, action=self._current_action,
+            measured_power_kw=self.power, disinfecting=False, defrosting=self.defrosting)
+def _fb_draw_kw(hz):
+    return 0.0 if hz <= 0 else 0.5 + (hz - 26.0) * 0.0269
+def _fb_sim(*, minutes=180, hyst=0.5, stop_hyst=None, clamp=(10.0, 50.0), revert_at=None,
+            defrost=(), seed=7, **coord_kw):
+    """Run the controller and the arbiter for ``minutes``; a dict of traces.
+
+    One pass at each minute, plus a listener pass at a random second in about
+    a third of the minutes; the physics steps every 10 s. ``revert_at`` (min)
+    drops the register to 35.0 degC with the compressor still running (the
+    SHI's 600 s volatility); ``defrost`` is a set of minutes the flag reads on.
+    """
+    rng = _fb_random.Random(seed)
+    coord = _FbCoord(**coord_kw)
+    held = _fb_pa.state_for(coord)
+    held.loaded = True
+    stop_hyst = hyst if stop_hyst is None else stop_hyst
+    ret, reg, hz, prog = 25.9, 26.0, 0.0, 0.0
+    starts, writes, trace, issues_seen = 0, [], [], []
+    seen = 0
+    for minute in range(minutes):
+        passes = [0] + ([rng.randint(5, 55)] if rng.random() < 0.34 else [])
+        for second in range(0, 60, 10):
+            now = _FB_T0 + timedelta(minutes=minute, seconds=second)
+            for at in passes:
+                if second <= at < second + 10:
+                    coord.power = round(_fb_draw_kw(hz), 3)
+                    coord.defrosting = minute in defrost
+                    coord.hass.states.get(_FB_RETURN).state = f"{ret:.2f}"
+                    _fb_aio.run(_fb_pa._arbitrate(
+                        coord, held, coord.arbiter_inputs(), "control",
+                        now + timedelta(seconds=at - second)))
+                    for _d, _s, data in coord.hass.services.calls[seen:]:
+                        if (data or {}).get("entity_id") == _FB_SET:
+                            sent = float(data["value"])
+                            reg = min(max(sent, clamp[0]), clamp[1])
+                            writes.append((minute, sent, round(ret, 2)))
+                            coord.hass.states.get(_FB_SET).state = f"{reg:.1f}"
+                    seen = len(coord.hass.services.calls)
+                    if held.retry:
+                        issues_seen.append(minute)
+            if revert_at is not None and minute == revert_at and second == 0:
+                reg = 35.0
+                coord.hass.states.get(_FB_SET).state = "35.0"
+            dt = 10.0 / 60.0
+            if hz <= 0 and ret <= reg - hyst + 1e-9:
+                hz, prog, starts = 52.0, 3.0, starts + 1
+            elif hz > 0 and ret >= reg + stop_hyst - 1e-9:
+                hz = 0.0
+            elif hz > 0 and prog > 0:
+                prog -= dt
+            elif hz > 0:
+                hz = min(max(hz + 0.9 * (reg - ret) * dt, 26.0), 90.0)
+            ret += (25.0 + 3.0 * _fb_draw_kw(hz) - ret) * dt / 60.0
+        run = held.feedback
+        trace.append((minute, hz, _fb_draw_kw(hz), reg, ret,
+                      None if run is None else run.start))
+    return {"coord": coord, "held": held, "starts": starts, "writes": writes,
+            "trace": trace, "issues": issues_seen}
+import asyncio as _fb_aio  # noqa: E402
+from types import SimpleNamespace as _DspNS  # noqa: E402
+import heatpump_optimizer.optimizer as _dsp_om  # noqa: E402
+from heatpump_optimizer import duty_legs as _dsp_dl, pump_arbiter as _dsp_pa  # noqa: E402
+from heatpump_optimizer.dhw_planner import DhwPlanner as _DspPlanner  # noqa: E402
+from heatpump_optimizer.optimizer import (  # noqa: E402
+    HeatPumpOptimizer as _DspOpt,
+    OptimizationConfig as _DspCfg,
+)
+from heatpump_optimizer.thermal_model import (  # noqa: E402
+    ThermalModel as _DspTM,
+    ThermalParameters as _DspTP,
+    ThermalState as _DspTS,
+)
+_DSP_STEPS = np.arange(96)
+_DSP_PRICES = 1.3 + 0.9 * np.sin(2 * np.pi * (_DSP_STEPS - 30) / 96.0)
+_DSP_PAIR, _DSP_OFF = (1.0, 0.0), (501.0, 0.0)
+def _dsp_opt(pair=(0.0, 0.0), off=(0.0, 0.0), *, clamp=False, p_min=1.5, p_max=5.5, cyc=0.3,
+             unlatched=(False, False)):
+    params = _DspTP()
+    params.mixing_valve_mode = "none"
+    params.buffer_tank_volume = 750.0
+    params.min_electrical_power, params.max_electrical_power = p_min, p_max
+    params.dhw_enabled = True
+    cfg = _DspCfg(clamp_planned_levels=clamp, cycling_cost=cyc)
+    if pair is not None:
+        cfg.duty_switch_stop_probability, cfg.duty_switch_off_seconds = pair, off
+        cfg.duty_switch_unlatched = unlatched
+    return _DspOpt(_DspTM(params), cfg)
+def _dsp_solve(pair=(0.0, 0.0), off=(0.0, 0.0), *, pins=None, legionella_h=20.0, out_mean=2.0,
+               unlatched=(False, False), **install):
+    """One full ``optimize``; the planner builds, the published simulation's
+    inputs and the objective closures are recorded beside the result."""
+    opt = _dsp_opt(pair, off, unlatched=unlatched, **install)
+    seen = _DspNS(
+        builds=[], sims=[], objectives=[], solves=[], solved=[], min_runs=[],
+        energy=[None], vectors=[0], vectors_outside=[0], solving=[0], stages=[], opt=opt,
+    )
+    real_build, real_stage = _DspPlanner._build_dhw_requirements, _dsp_om._commit_runs
+    real_sim, real_objectives = opt.model.simulate_trajectory_with_dhw, opt._solve_objectives
+    real_solve, real_min_run = opt._solve_space, _DspPlanner._apply_dhw_min_run
+
+    real_energy, real_vector = opt._energy_cost_fn, _dsp_om._stop_availability
+
+    def solve_space(*args):
+        seen.solves.append(args)
+        seen.solving[0] += 1
+        try:
+            seen.solved.append(real_solve(*args))
+        finally:
+            seen.solving[0] -= 1
+        return seen.solved[-1]
+
+    def energy_cost_fn(*args):
+        cost_of = real_energy(*args)
+
+        def recorded(power):
+            seen.energy[0] = np.array(power, float)
+            return cost_of(power)
+        return recorded
+
+    def vector(*args):
+        seen.vectors[0] += 1
+        seen.vectors_outside[0] += not seen.solving[0]
+        return real_vector(*args)
+
+    def min_run(self, **kwargs):
+        out = real_min_run(self, **kwargs)
+        seen.min_runs.append((np.array(kwargs["plan"], float), np.array(out, float)))
+        return out
+
+    def build(self, h, **kwargs):
+        out = real_build(self, h, **kwargs)
+        seen.builds.append((kwargs, out, h, self))
+        return out
+
+    def sim(**kwargs):
+        seen.sims.append(kwargs)
+        return real_sim(**kwargs)
+
+    def objectives(h):
+        out = real_objectives(h)
+        seen.objectives.append(out)
+        return out
+
+    def stage(*args):
+        seen.stages.append((args, real_stage(*args)))
+        return seen.stages[-1][1]
+
+    opt.model.simulate_trajectory_with_dhw, opt._solve_objectives = sim, objectives
+    opt._solve_space, opt._energy_cost_fn = solve_space, energy_cost_fn
+    _dsp_om._stop_availability, _dsp_om._commit_runs = vector, stage
+    _DspPlanner._build_dhw_requirements = build
+    _DspPlanner._apply_dhw_min_run = min_run
+    outdoor = out_mean + 3.0 * np.sin(2 * np.pi * (_DSP_STEPS - 50) / 96.0)
+    try:
+        seen.result = opt.optimize(inputs=solve_inputs(
+            initial_state=_DspTS(
+                room_temperature=20.5, upper_floor_temperature=20.5,
+                lower_floor_temperature=20.5, slab_temperature=21.0,
+                outdoor_temperature=float(outdoor[0]),
+                buffer_tank_temperature=30.0, dhw_temperature=45.0,
+                dhw_hours_since_legionella=legionella_h,
+            ),
+            prices=_DSP_PRICES, outdoor_temps=outdoor,
+            start_time=datetime(2026, 1, 10, tzinfo=UTC), dhw_pins=pins,
+        ))
+    finally:
+        _DspPlanner._build_dhw_requirements = real_build
+        _DspPlanner._apply_dhw_min_run = real_min_run
+        _dsp_om._stop_availability, _dsp_om._commit_runs = real_vector, real_stage
+    seen.space = np.asarray(seen.result.power_schedule, float)
+    seen.dhw = np.asarray(seen.result.dhw_power_schedule, float)
+    seen.bans = [k["placement_ban"] for k, *_ in seen.builds if "placement_ban" in k]
+    return seen
+_dsp_pin = np.full(96, np.nan)
+_dsp_pin[12] = 1.0
+_dsp_leg = _dsp_solve(None, legionella_h=200.0, pins=_dsp_pin)
+_dsp_leg_kw, (_dsp_leg_plan, _dsp_leg_req), _dsp_leg_h, _dsp_leg_planner = _dsp_leg.builds[0]
+_dsp_g_step = int(_dsp_leg_plan.legionella_step)
+_dsp_g_space = np.zeros(96)
+_dsp_g_space[_dsp_g_step + 1 : _dsp_g_step + 3] = 3.0
+_dsp_g_ban = _dsp_dl.switch_ban(_dsp_g_space, _DSP_PAIR, None)
+_dsp_om._dhw_build = lambda *a, **k: (_dsp_leg_plan, _dsp_leg_req)
+_dsp_g_half = np.full(96, np.nan)
+_dsp_g_half[_dsp_g_ban & (np.asarray(_dsp_leg_plan.schedule, float) > 0)] = 0.5
+_dsp_om._dhw_build = lambda *a, **k: (_dsp_leg_plan, _dsp_leg_req)
+_dsp_g_trickle = np.asarray(_dsp_leg_plan.schedule, float).copy()
+_dsp_g_trickle[_dsp_g_ban] = np.where(_dsp_g_trickle[_dsp_g_ban] > 0, 0.8, 0.0)
+_dsp_om._dhw_build = lambda *a, **k: (
+    _DspNS(schedule=_dsp_g_trickle, draw_rates=_dsp_leg_plan.draw_rates), _dsp_leg_req
+)
+_dsp_real_plans, _dsp_real_term = _dsp_om._relaxed_plans, _dsp_om._switch_cost_fn
+_dsp_descents = []
+_dsp_real_min = _dsp_om._multi_start_minimize
+_dsp_caps, _dsp_call_caps = [], []
+def _dsp_counted_plans(*args):
+    """The real relaxed plans, their count and the caps their multi-starts ran under."""
+    seen = len(_dsp_caps)
+    out = _dsp_real_plans(*args)
+    _dsp_descents.append(len(out[1]))
+    _dsp_call_caps.append(tuple(_dsp_caps[seen:]))
+    return out
+def _dsp_capped_min(*args, **kw):
+    _dsp_caps.append(kw.get("maxiter"))
+    return _dsp_real_min(*args, **kw)
+_dsp_om._relaxed_plans, _dsp_om._multi_start_minimize = _dsp_counted_plans, _dsp_capped_min
+_dsp_marked = np.full(96, 0.5)
+_dsp_om._commit_runs = lambda _opt, _h, scope, relaxed, *_rest: (relaxed[0], (*scope[:3], _dsp_marked))
+import asyncio as _mr_aio  # noqa: E402
+from heatpump_optimizer import draw_range as _mr_dr  # noqa: E402
+from heatpump_optimizer import pump_arbiter as _mr_pa  # noqa: E402
+from heatpump_optimizer import store as _mr_store  # noqa: E402
+from dataclasses import replace as _mr_dc_replace  # noqa: E402
+_MR_T0 = datetime(2026, 1, 12, 8, 0, tzinfo=timezone.utc)
+_MR_MIN0 = int(_MR_T0.timestamp() // 60)
+def _mr_pass(minute, written=35.0, drawn=2.0, *, level=2.0, duty="space", origin="plan",
+             inlet=30.0, defrost=False):
+    return _mr_dr.PassRecord(
+        _MR_T0 + timedelta(minutes=minute), written, 25.0, 45.0, 31.0, level, 0.5, 4.0, 45.0,
+        inlet, drawn, 4.0, duty, "heat", defrost, origin)
+_mr_plain = _mr_dr.DrawRange()
+class _MrParams:
+    min_electrical_power, max_electrical_power, flow_lift_power_floor_kw = 0.5, 4.0, 0.4
+_mr_now = _MR_T0 + timedelta(hours=1)
+from heatpump_optimizer import button as _sw_button  # noqa: E402
+from heatpump_optimizer import sysid as _sw_sid  # noqa: E402
+from heatpump_optimizer.thermal_model import FLOW_MIN_LIFT_K as _SW_LIFT  # noqa: E402
+from heatpump_optimizer.thermal_model import flow_setpoint_for_level as _sw_map  # noqa: E402
+
+_SW_T0 = datetime(2026, 1, 12, 23, 0, tzinfo=UTC)
+_SW_S0 = _SW_T0.timestamp()
+_SW_LEVELS = tuple((0, kw) for kw in _sw_sid.sweep_levels_kw(1.0, 4.0))
+_SW_HEAVY = HousePlant(ua=0.15, capacity=20.0, gains=0.3, slab_mass=10.0, slab_transfer=1.0)
+_SW_FLAT = np.full(96, 0.5)
+
+
+def _sw_cfg(**kw):
+    return _sw_sid.SysIdConfig(**kw)
+
+
+def _sw_store(n, days_ago, source=_mr_dr.SOURCE_PROBE, kw=3.0):
+    d = _mr_dr.DrawRange()
+    for i in range(n):
+        d.observe_ceiling(kw, _SW_S0 - days_ago * 86400.0 - (n - 1 - i) * 1800.0, source)
+    return d
+
+
+# The levels and the arm (sysid.armable, the one place a press becomes a kind).
+R.check(
+    "the sweep's levels are the band's five fractions in run order, low first; a "
+    "band with no minimum drops the level the plan books as off; a fixed-speed "
+    "band is one level",
+    _sw_sid.SWEEP_FRACTIONS == (0.0, 0.5, 0.25, 1.0, 0.75)
+    and _sw_sid.sweep_levels_kw(1.0, 4.0) == (1.0, 2.5, 1.75, 4.0, 3.25)
+    and _sw_sid.sweep_levels_kw(0.0, 4.0) == (2.0, 1.0, 4.0, 3.0)
+    and _sw_sid.sweep_levels_kw(3.0, 3.0) == (3.0,),
+    f"{_sw_sid.sweep_levels_kw(1.0, 4.0)} {_sw_sid.sweep_levels_kw(0.0, 4.0)}",
+)
+_sw_unasked = {
+    _sw_sid.armable(_sw_cfg(), _SW_T0, last, samples, probe, None)[0]
+    for last in (None, _SW_T0 - timedelta(days=3))
+    for samples in (150, 482)
+    for probe in (None, _mr_dr.DrawRange(), _sw_store(12, 31), _sw_store(4, 3))
+}
+_sw_asked = _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None, _SW_LEVELS)
+R.check(
+    "no press but the sweep button's arms a sweep: over 16 arms without its levels "
+    "the kind is the fit, the probe or none; with them it is the sweep, on a house "
+    "converged or not, and its reason is the upper cost bound, every level at the "
+    "band top (5 x 0.5 h x 4.0 kW)",
+    _sw_unasked == {"fit", "ceiling_probe", None}
+    and _sw_asked[0] == _sw_sid.KIND_SWEEP == "power_sweep"
+    and _sw_asked[1].startswith("up to 10.0 kWh (5 levels of 30 minutes at the 4.0 kW band top)")
+    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _sw_store(12, 1), _SW_T0, _SW_LEVELS)[0] == "power_sweep"
+    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None,
+                        ((0, 1.0), (0, 4.0), (0, 2.5)))[1].startswith("up to 6.0 kWh (3 levels"),
+    f"{_sw_unasked} {_sw_asked}",
+)
+R.check(
+    "a sweep is refused, with the reason, where the install has no metered flow "
+    "set-point, and where the band holds fewer than two levels (one refuses, two arm)",
+    _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, None, None, _SW_LEVELS)
+    == (None, "no metered flow set-point to sweep")
+    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None, _SW_LEVELS[:1])
+    == (None, "the configured power band is too narrow to sweep")
+    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None, _SW_LEVELS[:2])[0] == "power_sweep",
+)
+# [CE] 2 (owner ruling S3): the probe before the fit where the top is unlearned.
+_sw_ce = {
+    "unlearned": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None),
+    "no probe": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, None, None),
+    "learned": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _sw_store(12, 31), None),
+    "learned, waits": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _sw_store(12, 1), None),
+    "unlearned, waits": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _sw_store(4, 3), None),
+    "unlearned, due": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _sw_store(4, 7), None),
+    "converged, waits": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _sw_store(4, 3), None),
+    "attempt": _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), _SW_T0 - timedelta(days=3)),
+}
+R.check(
+    "[CE] 2: an unconverged house whose pump's top is unlearned arms the probe first, "
+    "with the reason; only unlearned, capable and clock-allowed moves -- with no "
+    "probe install (null), a learned top, or the probe's clock waiting, the fit arms "
+    "as before, naming the probe's wait where there is one",
+    _sw_ce["unlearned"] == ("ceiling_probe", "the pump's top is not learned yet")
+    and _sw_ce["unlearned, due"] == ("ceiling_probe", "the pump's top is not learned yet")
+    and _sw_ce["no probe"] == ("fit", "") and _sw_ce["learned"] == ("fit", "")
+    and _sw_ce["learned, waits"] == ("fit", "the ceiling probe ran 1.0 days ago, waiting for the 30 day minimum")
+    and _sw_ce["unlearned, waits"] == ("fit", "the ceiling probe ran 3.0 days ago, waiting for the 7 day minimum")
+    and _sw_ce["attempt"] == ("fit", "the ceiling probe ran 3.0 days ago, waiting for the 7 day minimum")
+    and _sw_ce["converged, waits"] == (
+        None, "house already converged; the ceiling probe ran 3.0 days ago, waiting for the 7 day minimum"),
+    f"{_sw_ce}",
+)
+# r14: the probe's clock reads probe rows only; the lapse and the solve band read every row.
+_sw_mixed = _sw_store(11, 50)
+_sw_mixed.observe_ceiling(3.0, _SW_S0 - 86400.0, _mr_dr.SOURCE_SWEEP)
+_sw_only = _sw_store(12, 1, _mr_dr.SOURCE_SWEEP)
+_sw_over = _sw_store(6, 2)
+for _sw_i in range(6):
+    _sw_over.observe_ceiling(3.0, _SW_S0 - 3600.0, _mr_dr.SOURCE_SWEEP)
+_sw_over_n = len(_sw_over.ceiling)
+for _sw_i in range(_mr_dr.CEILING_OVERDRAWS):
+    _sw_over.observe(4.0, 4.0, 1.0, 5.0, (55.0, 55.0))
+R.check(
+    "r14: twelve sweep-only samples learn a top and leave the probe's clock unset, so "
+    "a sweep sample never postpones a probe (four sweep samples a day old still arm "
+    "it, four probe samples a day old do not); the lapse runs from the newest sample "
+    "of either source; and an overdraw clears both sources alike",
+    _sw_only.learned_max_kw(_SW_S0) == 3.0 and _sw_only.probe_since() is None
+    and _sw_only.ceiling_since() == _SW_S0 - 86400.0
+    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _sw_store(4, 1, _mr_dr.SOURCE_SWEEP), None)[0] == "ceiling_probe"
+    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _sw_store(4, 1), None)[0] is None
+    and _sw_mixed.learned_max_kw(_SW_S0) == 3.0 and _sw_store(11, 50).learned_max_kw(_SW_S0) is None
+    and _sw_mixed.probe_since() == _SW_S0 - 50 * 86400.0
+    and _sw_mixed.ceiling_since() == _SW_S0 - 86400.0
+    and _sw_over_n == 12 and len(_sw_over.ceiling) == 0,
+    f"{_sw_only.probe_since()} {_sw_mixed.probe_since()} {len(_sw_over.ceiling)}",
+)
+_sw_src_doc = _sw_mixed.as_dict()
+_sw_src_back = _mr_dr.DrawRange.from_dict(_sw_src_doc)
+R.check(
+    "the ceiling row's source: a sweep's is a third cell, a probe's row keeps its two "
+    "(a store with no sweep is unchanged); a two-cell row reads the probe's, an "
+    "unknown source is dropped alone, and store.DOMAINS declares the cell",
+    _sw_src_doc["ceiling"][0] == [3.0, _SW_S0 - 50 * 86400.0 - 18000.0]
+    and _sw_src_doc["ceiling"][-1] == [3.0, _SW_S0 - 86400.0, "sweep"]
+    and [c[2] for c in _sw_src_back.ceiling] == ["probe"] * 11 + ["sweep"]
+    and list(_sw_src_back.ceiling) == list(_sw_mixed.ceiling)
+    and [c[2] for c in _mr_dr.DrawRange.from_dict(
+        {"ceiling": [[3.0, 1.0], [3.0, 2.0, "x"], [3.0, 3.0, "sweep"]]}).ceiling] == ["probe", "sweep"]
+    and _mr_store.off_domain("hpo_accuracy", {"accuracy": {"draw": _sw_src_doc}}) == []
+    and _mr_store.off_domain("hpo_accuracy", {"accuracy": {"draw": {
+        **_sw_src_doc, "ceiling": [[3.0, 1.0, 7]]}}}) == ["accuracy/draw/ceiling/0/2"],
+    f"{_sw_src_doc['ceiling'][-2:]}",
+)
+
+
+def _sw_arm(samples=150, probe=True, sweep=None, **cfg):
+    s = _sw_sid.SystemIdentification(_sw_cfg(**cfg))
+    before = s.result
+    probe = _mr_dr.DrawRange() if probe is True else probe or None
+    return s, s.arm(_SW_T0, learner_samples=samples, probe=probe, sweep=sweep), before
+
+
+_sw_a_probe, _sw_a_fit, _sw_a_none, _sw_a_sweep = (
+    _sw_arm(), _sw_arm(probe=_sw_store(4, 3)), _sw_arm(probe=False), _sw_arm(sweep=_SW_LEVELS))
+R.check(
+    "what the button says: the armed result names the kind and why (the probe first, "
+    "the fit beside the probe's wait, the sweep with its cost bound); an install that "
+    "cannot probe arms the fit and its result is the object it was (null)",
+    all(a[1] for a in (_sw_a_probe, _sw_a_fit, _sw_a_none, _sw_a_sweep))
+    and _sw_a_probe[0].result.reason == "armed the ceiling probe: the pump's top is not learned yet"
+    and _sw_a_fit[0].result.reason
+    == "armed the fit: the ceiling probe ran 3.0 days ago, waiting for the 7 day minimum"
+    and (_sw_a_none[0].kind, _sw_a_none[0].result) == ("fit", _sw_a_none[2])
+    and _sw_a_none[0].result is _sw_a_none[2]
+    and _sw_a_sweep[0].result.reason.startswith("armed the power-response sweep: up to 10.0 kWh")
+    and _sw_a_sweep[0].result.completed is False and _sw_a_sweep[0].kind == "power_sweep"
+    and _sw_a_sweep[0]._sweep == _SW_LEVELS and _sw_a_probe[0]._sweep == (),
+    f"{_sw_a_probe[0].result.reason!r} {_sw_a_fit[0].result.reason!r} {_sw_a_sweep[0].result.reason!r}",
+)
+_sw_two = ThermalParameters(two_zone_enabled=True)
+R.check(
+    "a sweep arms on the probe's branch: no slab identifiability gate, no slab pair, "
+    "and a two-zone plant kept for the comfort prediction",
+    (lambda s: s.arm(_SW_T0, plant=_sw_two, learner_samples=150, probe=_mr_dr.DrawRange(), sweep=_SW_LEVELS)
+     and s._slab_pair is None and s._two_zone_plant is not None)(_sw_sid.SystemIdentification(_sw_cfg())),
+)
+
+# The comfort pre-check (r12): every level at the band top, and every level at none.
+_sw_cc = lambda house, outdoor, top, most=5: _sw_sid.sweep_level_count(  # noqa: E731
+    house, None, 21.0, outdoor, top, _sw_cfg(), most)
+_sw_one = lambda house, outdoor, q, k: _sw_sid._predict_step_excursion_plant(  # noqa: E731
+    house, 21.0, outdoor, q, k * 0.5, 2.0)[0]
+R.check(
+    "the sweep's comfort bound, both sides: on the leaky house at -5 degC five levels "
+    "at the band top fit 0.8 K but five with no heat do not, so four run (r12's zero "
+    "lower bound); on the tight house five with no heat fit but five at the top do "
+    "not, so three run; the heavy house runs five",
+    _sw_cc(_CP_LEAKY, -5.0, 12.0) == 4 and _sw_one(_CP_LEAKY, -5.0, 12.0, 5) <= 0.8 < _sw_one(_CP_LEAKY, -5.0, 0.0, 5)
+    and _sw_cc(_CP_TIGHT, -5.0, 12.0) == 3 and _sw_one(_CP_TIGHT, -5.0, 0.0, 5) <= 0.8 < _sw_one(_CP_TIGHT, -5.0, 12.0, 5)
+    and _sw_cc(_SW_HEAVY, 2.0, 12.0) == 5,
+    f"{_sw_cc(_CP_LEAKY, -5.0, 12.0)} {_sw_cc(_CP_TIGHT, -5.0, 12.0)}",
+)
+R.check(
+    "the count never exceeds the levels on offer, and under two it is None: the wee "
+    "house fits none, and no house fits a sweep of one",
+    _sw_cc(_SW_HEAVY, 2.0, 12.0, 3) == 3 and _sw_cc(_SW_HEAVY, 2.0, 12.0, 2) == 2
+    and _sw_cc(_SW_HEAVY, 2.0, 12.0, 1) is None and _sw_cc(_CP_WEE, 2.0, 15.0) is None,
+)
+R.check(
+    "a two-zone plant is predicted on its own model under the two-zone headroom",
+    _sw_sid._whole_bound(_sw_cfg(), None) == (0.8, None)
+    and _sw_sid._whole_bound(_sw_cfg(), _sw_two)[0] == 0.8 - _sw_sid.TWO_ZONE_SIZING_HEADROOM_C
+    and _sw_sid._whole_bound(_sw_cfg(), _sw_two)[1].params is _sw_two,
+)
+
+# The hour, the price and the start gate.
+_SW_SPIKE = np.where(np.arange(96) == 5, 2.0, 0.5)
+R.check(
+    "the cheap night cycles from now: twelve from 23:00 on a flat horizon or with "
+    "none, three from 03:30; a dear quarter in the third half hour leaves two, and "
+    "counted from the fourth it leaves the nine after it; a horizon that ends leaves "
+    "the cycles it covers whole",
+    _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_FLAT) == 12
+    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, None) == 12
+    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0.replace(hour=3, minute=30), _SW_FLAT) == 3
+    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0.replace(hour=12), _SW_FLAT) == 0
+    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_SPIKE) == 2
+    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_SPIKE, 3) == 9
+    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_FLAT, 11) == 1
+    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_FLAT, 12) == 0
+    and _sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, np.full(5, 0.5)) == 2
+    and _sw_sid.cheap_night_cycles(_sw_cfg(start_hour=0, end_hour=24), _SW_T0, _SW_FLAT) == 48,
+    f"{_sw_sid.cheap_night_cycles(_sw_cfg(), _SW_T0, _SW_SPIKE)}",
+)
+_sw_gate = lambda at, horizon: _sw_sid._sweep_start_refusal(_sw_cfg(), at, horizon)  # noqa: E731
+R.check(
+    "the sweep's start gate: two levels must fit the cheap night hours left once the "
+    "settle and the cycle after it are over (02:30 starts, 03:00 does not); a dear "
+    "quarter in the second level's half hour defers, one during the settle or in the "
+    "third level's does not",
+    _sw_gate(_SW_T0, _SW_FLAT) is None
+    and _sw_gate(_SW_T0.replace(hour=2, minute=30), _SW_FLAT) is None
+    and _sw_gate(_SW_T0.replace(hour=3), _SW_FLAT) == "too few cheap night hours are left for a sweep"
+    and _sw_gate(_SW_T0, np.where(np.arange(96) == 8, 2.0, 0.5))
+    == "too few cheap night hours are left for a sweep"
+    and _sw_gate(_SW_T0, _SW_SPIKE) is None
+    and _sw_gate(_SW_T0, np.where(np.arange(96) == 10, 2.0, 0.5)) is None,
+)
+
+
+def _sw_at(kind, phase, band, calls=None):
+    s = _sw_sid.SystemIdentification(_sw_cfg())
+    s.kind, s.phase = kind, phase
+
+    def read():
+        if calls is not None:
+            calls.append(kind)
+        return band
+
+    return _sw_sid.sweep_hold_reason(s, read)
+
+
+_sw_band_reads = []
+R.check(
+    "the sweep's hold on the water: armed or settling, a band of 8 K passes and one "
+    "under it reads 'the water is too warm for a sweep'; with no band read it says "
+    "so; once the levels run, and for any other kind, nothing is held and the band is "
+    "not even read",
+    _sw_at("power_sweep", _sw_sid.PHASE_ARMED, 8.0) is None
+    and _sw_at("power_sweep", _sw_sid.PHASE_ARMED, 7.9) == _sw_sid.SWEEP_WARM_REASON
+    == "the water is too warm for a sweep"
+    and _sw_at("power_sweep", _sw_sid.PHASE_SETTLING, 7.9) == _sw_sid.SWEEP_WARM_REASON
+    and _sw_at("power_sweep", _sw_sid.PHASE_SETTLING, 8.0) is None
+    and _sw_at("power_sweep", _sw_sid.PHASE_ARMED, None) == "no flow set-point band is read"
+    and all(_sw_at("power_sweep", phase, 1.0, _sw_band_reads) is None for phase in (
+        _sw_sid.PHASE_STEP, _sw_sid.PHASE_DONE, _sw_sid.PHASE_ABORTED, _sw_sid.PHASE_IDLE))
+    and all(_sw_at(kind, _sw_sid.PHASE_ARMED, 1.0, _sw_band_reads) is None for kind in ("fit", "ceiling_probe"))
+    and _sw_band_reads == [],
+    f"{_sw_band_reads}",
+)
+
+
+def _sw_run(prices=_SW_FLAT, price=0.5, band=20.0, cycles=10, at=_SW_T0, house=_SW_HEAVY, levels=_SW_LEVELS,
+            sweep=True, **cfg):
+    """An armed sweep (or, ``sweep`` False, a probe) stepped ``cycles`` times;
+    ``prices``, ``price`` and ``band`` may be callables of the cycle index."""
+    s = _sw_sid.SystemIdentification(_sw_cfg(**cfg))
+    s.arm(at, learner_samples=482, probe=_mr_dr.DrawRange(), sweep=levels if sweep else None)
+    call = lambda v, k: v(k) if callable(v) else v  # noqa: E731
+    out = []
+    for k in range(cycles):
+        # The coordinator's order: the hold first, then the step.
+        why = _sw_sid.sweep_hold_reason(s, lambda: call(band, k))
+        if why is not None:
+            s.stand_down(why)
+        out.append(None if why is not None else s.step(
+            at + timedelta(minutes=30 * k), 21.0, 2.0, call(price, k), call(prices, k), 482, 4.0,
+            cop=3.0, plan_power_kw=2.0, house=house))
+    return s, out
+
+
+_sw_full, _sw_full_out = _sw_run()
+R.check(
+    "a sweep night on a flat price (owner ruling S1): it settles an hour on the plan, "
+    "commands its five levels for one cycle each in run order, then hands back to the "
+    "plan; it fits and adopts nothing, never sets the fit's last run or the probe's "
+    "clock, and its outcome counts the levels held",
+    _sw_full_out == [None, None, None, 1.0, 2.5, 1.75, 4.0, 3.25, None, None]
+    and _sw_full.phase == _sw_sid.PHASE_DONE and _sw_full.result.completed is False
+    and _sw_full.result.reason
+    == "power-response sweep held 5 of 5 levels; per-level yield in the draw diagnostics"
+    and _sw_full.last_run is None and _sw_full.probe_run is None and _sw_full.held is None
+    and _sw_full.as_dict()["kind"] == "power_sweep",
+    f"{_sw_full_out} {_sw_full.result.reason!r}",
+)
+_sw_probe_flat, _sw_probe_flat_out = _sw_run(sweep=False)
+R.check(
+    "null: the same flat night arms a probe that never starts (only the probe "
+    "refuses a flat price)",
+    _sw_probe_flat.kind == "ceiling_probe" and _sw_probe_flat.phase == _sw_sid.PHASE_ARMED
+    and _sw_probe_flat_out == [None] * 10,
+)
+
+
+def _sw_starve(prices, house, max_kw, nights=2):
+    """[CE] 2's precondition (fix review of #3933): presses on an unconverged
+    house with an unlearned top, one per night, each night stepped ten cycles;
+    the kind, phase and reason each press ends in."""
+    s, store, out = _sw_sid.SystemIdentification(_sw_cfg()), _mr_dr.DrawRange(), []
+    for night in range(nights):
+        at = _SW_T0 + timedelta(days=night)
+        s.arm(at, learner_samples=150, probe=store)
+        for k in range(10):
+            s.step(at + timedelta(minutes=30 * k), 21.0, 2.0, 0.5, prices, 150, max_kw,
+                   cop=3.0, plan_power_kw=2.0, house=house)
+        out.append((s.kind, s.phase, s.result.reason))
+    return out
+
+
+_SW_SPREAD = np.linspace(0.5, 2.0, 96)
+_SW_LIGHT = HousePlant(ua=0.10, capacity=1.5, gains=0.3)
+_sw_starved = {
+    "flat": _sw_starve(_SW_FLAT, _SW_HEAVY, 4.0),
+    "no step": _sw_starve(_SW_SPREAD, _SW_LIGHT, 8.0),
+    "spread": _sw_starve(_SW_SPREAD, _SW_HEAVY, 4.0, nights=1),
+}
+R.check(
+    "[CE] 2's precondition: a probe-first arm that cannot learn the top hands the next "
+    "press to the fit -- on a flat price the armed probe stands down at its first night "
+    "cycle, where no two-cycle step fits it aborts as before -- and the next press runs "
+    "the fit; null, a spread price on the heavy house runs the probe itself",
+    _sw_starved["flat"][0] == ("ceiling_probe", _sw_sid.PHASE_ABORTED,
+                               "a flat price has no cheap hour to probe in; the next press arms the fit")
+    and _sw_starved["flat"][1][:2] == ("fit", _sw_sid.PHASE_RELAX)
+    and _sw_starved["no step"][0] == ("ceiling_probe", _sw_sid.PHASE_ABORTED,
+                                      "no probe step of two cycles fits within the comfort bound")
+    and _sw_starved["no step"][1][0] == "fit" and _sw_starved["no step"][1][1] != _sw_sid.PHASE_ARMED
+    and _sw_starved["spread"] == [("ceiling_probe", _sw_sid.PHASE_DONE, "ceiling probe ran 2.0 h at 4.00 kW")],
+    f"{_sw_starved}",
+)
+R.check(
+    "[CE] 2's precondition, the arm: a missed probe skips the probe-first arm only while "
+    "the fit may arm; a fit armed since clears it, and with the fit waiting or the house "
+    "converged the probe arms on its clock as before",
+    _sw_sid.armable(_sw_cfg(), _SW_T0, None, 150, _mr_dr.DrawRange(), None, probe_missed=True) == ("fit", "")
+    and _sw_sid.armable(_sw_cfg(), _SW_T0, None, 482, _mr_dr.DrawRange(), None, probe_missed=True)
+    == ("ceiling_probe", "")
+    and _sw_sid.armable(_sw_cfg(), _SW_T0, _SW_T0 - timedelta(days=1), 150, _mr_dr.DrawRange(), None,
+                        probe_missed=True) == ("ceiling_probe", ""),
+    "",
+)
+_sw_cleared = _sw_sid.SystemIdentification(_sw_cfg())
+_sw_cleared.probe_missed = True
+_sw_cleared.arm(_SW_T0, learner_samples=150, probe=_mr_dr.DrawRange())
+_sw_cleared_kind = _sw_cleared.kind
+_sw_cleared.phase = _sw_sid.PHASE_IDLE
+_sw_cleared.arm(_SW_T0, learner_samples=150, probe=_mr_dr.DrawRange())
+R.check(
+    "a press after the fit armed tries the probe first again (the miss is cleared by "
+    "the fit's arm, not by time)",
+    (_sw_cleared_kind, _sw_cleared.kind, _sw_cleared.probe_missed) == ("fit", "ceiling_probe", False),
+    f"{_sw_cleared_kind} {_sw_cleared.kind} {_sw_cleared.probe_missed}",
+)
+_sw_warm, _sw_warm_out = _sw_run(band=6.0, cycles=3)
+_sw_cooled, _sw_cooled_out = _sw_run(band=lambda k: 6.0 if k < 2 else 20.0, cycles=4)
+R.check(
+    "an armed sweep on water too warm stays armed and publishes the reason as its "
+    "hold; once the band opens it starts and the hold clears",
+    _sw_warm.phase == _sw_sid.PHASE_ARMED and _sw_warm.held == "the water is too warm for a sweep"
+    and _sw_warm_out == [None] * 3 and _sw_warm.as_dict()["held"] == _sw_warm.held
+    and _sw_cooled.phase == _sw_sid.PHASE_SETTLING and _sw_cooled.held is None,
+    f"{_sw_warm.phase} {_sw_warm.held!r} / {_sw_cooled.phase} {_sw_cooled.held!r}",
+)
+_sw_stale = _sw_sid.SystemIdentification(_sw_cfg())
+_sw_stale.arm(_SW_T0, learner_samples=482, probe=_mr_dr.DrawRange(), sweep=_SW_LEVELS)
+_sw_stale.stand_down("an open window")
+_sw_stale.step(_SW_T0.replace(hour=12), 21.0, 2.0, 0.5, _SW_FLAT, 482, 4.0, house=_SW_HEAVY)
+_sw_stale_noon = (_sw_stale.phase, _sw_stale.held)
+_sw_stale.step(_SW_T0.replace(hour=3), 21.0, 2.0, 0.5, _SW_FLAT, 482, 4.0, house=_SW_HEAVY)
+_sw_stale_probe = _sw_sid.SystemIdentification(_sw_cfg())
+_sw_stale_probe.arm(_SW_T0, learner_samples=482, probe=_mr_dr.DrawRange())
+_sw_stale_probe.stand_down("an open window")
+_sw_stale_probe.step(_SW_T0.replace(hour=12), 21.0, 2.0, 0.5, _SW_FLAT, 482, 4.0, house=_SW_HEAVY)
+R.check(
+    "an armed sweep's hold is the cycle's own: a cycle nothing stood down clears an "
+    "earlier hold while the hour is wrong, and at 03:00 names the short night; a "
+    "probe's hold is untouched by this (as before)",
+    _sw_stale_noon == (_sw_sid.PHASE_ARMED, None)
+    and (_sw_stale.phase, _sw_stale.held) == (_sw_sid.PHASE_ARMED, "too few cheap night hours are left for a sweep")
+    and _sw_stale_probe.held == "an open window",
+    f"{_sw_stale_noon} {_sw_stale.held!r} {_sw_stale_probe.held!r}",
+)
+_sw_r15, _sw_r15_out = _sw_run(band=lambda k: 20.0 if k < 2 else 7.0)
+_sw_running, _sw_running_out = _sw_run(band=lambda k: 20.0 if k < 3 else 2.0)
+R.check(
+    "r15: the band is read through the settle, to the cycle that maps the levels; "
+    "collapsed there, the sweep ends with the reason and commands nothing; collapsed "
+    "only once the levels run (the water has warmed under a held floor), it runs on",
+    _sw_r15.phase == _sw_sid.PHASE_ABORTED and _sw_r15.result.reason == "the water is too warm for a sweep"
+    and _sw_r15_out == [None] * 10 and _sw_running_out == _sw_full_out,
+    f"{_sw_r15.phase} {_sw_r15.result.reason!r}",
+)
+_sw_late, _sw_late_out = _sw_run(at=_SW_T0.replace(hour=2) + timedelta(days=1), cycles=8)
+_sw_edge, _sw_edge_out = _sw_run(at=_SW_T0.replace(hour=2, minute=30) + timedelta(days=1), cycles=6)
+R.check(
+    "r15: the levels are cut to the cheap night cycles left after the settle: armed at "
+    "02:00 three levels run (03:30 to 05:00), those first in run order since none "
+    "holds a row; armed at 02:30 two do",
+    _sw_late_out == [None, None, None, 1.0, 2.5, 1.75, None, None]
+    and _sw_late.result.reason.startswith("power-response sweep held 3 of 3 levels")
+    and _sw_edge_out == [None, None, None, 1.0, 2.5, None],
+    f"{_sw_late_out} {_sw_edge_out}",
+)
+_sw_short, _ = _sw_run(prices=lambda k: _SW_FLAT if k < 2 else np.where(np.arange(96) == 4, 2.0, 0.5), cycles=4)
+_sw_cold, _ = _sw_run(house=_CP_WEE, cycles=4)
+R.check(
+    "after the settle a sweep with under two cheap cycles left, or one no two levels "
+    "of which fit the comfort bound, aborts with its own reason",
+    _sw_short.phase == _sw_sid.PHASE_ABORTED
+    and _sw_short.result.reason == "too few cheap night hours are left for a sweep"
+    and _sw_cold.phase == _sw_sid.PHASE_ABORTED
+    and _sw_cold.result.reason == "no sweep fits within the comfort bound",
+    f"{_sw_short.result.reason!r} {_sw_cold.result.reason!r}",
+)
+_sw_dear, _sw_dear_out = _sw_run(price=lambda k: 0.5 if k < 5 else 1.5,
+                                 prices=lambda k: _SW_FLAT if k < 5 else np.linspace(0.5, 2.0, 96))
+_sw_unpriced, _sw_unpriced_out = _sw_run(price=lambda k: 0.5 if k < 6 else None)
+_sw_noon, _ = _sw_run(cycles=5)
+_sw_noon_kept = _sw_sid._sweep_level(_sw_noon, _SW_T0.replace(hour=12), 1.5, 0.5, _SW_FLAT)
+R.check(
+    "at a level boundary the hour and the price are read again: a price past the "
+    "cutoff before the third level ends the sweep with two held, a price gone unread "
+    "before the fourth with three, and an hour outside the night window ends it too; "
+    "nothing is aborted and the levels held are counted",
+    _sw_dear_out == [None, None, None, 1.0, 2.5, None, None, None, None, None]
+    and _sw_dear.phase == _sw_sid.PHASE_DONE
+    and _sw_dear.result.reason.startswith("power-response sweep held 2 of 5 levels")
+    and _sw_unpriced_out == [None, None, None, 1.0, 2.5, 1.75, None, None, None, None]
+    and _sw_unpriced.phase == _sw_sid.PHASE_DONE
+    and _sw_unpriced.result.reason.startswith("power-response sweep held 3 of 5 levels")
+    and _sw_noon_kept is False and _sw_noon.phase == _sw_sid.PHASE_DONE
+    and _sw_noon.result.reason.startswith("power-response sweep held 2 of 5 levels"),
+    f"{_sw_dear_out} {_sw_dear.result.reason!r} / {_sw_unpriced_out} / {_sw_noon.result.reason!r}",
+)
+
+
+def _sw_level_at(elapsed_h):
+    s = _sw_sid.SystemIdentification(_sw_cfg())
+    s.kind, s._sweep = _sw_sid.KIND_SWEEP, ((0, 1.0), (0, 2.5))
+    try:
+        return _sw_sid._sweep_level(s, _SW_T0, elapsed_h, 0.5, _SW_FLAT), s._step_power, s.phase
+    except IndexError as err:
+        return f"IndexError: {err}"
+
+
+_sw_lv = {h: _sw_level_at(h) for h in (0.0, 0.1, _sw_sid.CYCLE_HOURS, 2 * _sw_sid.CYCLE_HOURS,
+                                         3 * _sw_sid.CYCLE_HOURS, 9 * _sw_sid.CYCLE_HOURS)}
+R.check(
+    "a sweep's level index is clamped at both ends of its run: a pass at or minutes "
+    "into the step, before the first boundary, holds the first level (not the last), "
+    "and a tick landing a cycle or more past the last level holds the last one, still "
+    "running, rather than indexing past the levels",
+    _sw_lv[0.0][:2] == _sw_lv[0.1][:2] == _sw_lv[_sw_sid.CYCLE_HOURS][:2] == (True, 1.0)
+    and _sw_lv[2 * _sw_sid.CYCLE_HOURS][:2] == (True, 2.5)
+    and _sw_lv[3 * _sw_sid.CYCLE_HOURS][:2] == _sw_lv[9 * _sw_sid.CYCLE_HOURS][:2] == (True, 2.5)
+    and all(v[2] != _sw_sid.PHASE_DONE for v in _sw_lv.values()),
+    f"{_sw_lv}",
+)
+_sw_first_dear, _sw_first_dear_out = _sw_run(price=lambda k: 0.5 if k < 3 else 1.5,
+                                             prices=lambda k: _SW_FLAT if k < 3 else np.linspace(0.5, 2.0, 96),
+                                             cycles=5)
+R.check(
+    "the first level runs on the start's own judgement: a price that turned dear by "
+    "its command still holds it, and the second boundary ends the sweep with one",
+    _sw_first_dear_out == [None, None, None, 1.0, None]
+    and _sw_first_dear.result.reason.startswith("power-response sweep held 1 of 5 levels"),
+    f"{_sw_first_dear_out}",
+)
+_sw_rows = tuple((rows, kw) for rows, kw in zip((2, 0, 1, 3, 0), _sw_sid.sweep_levels_kw(1.0, 4.0)))
+_sw_pick, _sw_pick_out = _sw_run(levels=_sw_rows, at=_SW_T0.replace(hour=2) + timedelta(days=1), cycles=8)
+R.check(
+    "successive presses complete the set: of three levels the night admits, the three "
+    "holding the fewest rows at the arm run (2.5, 1.75 and 3.25 kW; the bottom and "
+    "the top, with 2 and 3 rows, wait), still in run order",
+    _sw_pick_out == [None, None, None, 2.5, 1.75, 3.25, None, None]
+    and _sw_pick._sweep == ((0, 2.5), (1, 1.75), (0, 3.25)),
+    f"{_sw_pick_out} {_sw_pick._sweep}",
+)
+_sw_p_run, _ = _sw_run(prices=np.linspace(0.5, 2.0, 96), sweep=False)
+R.check(
+    "a probe's outcome is worded as before, and its step power is not the sweep's to set",
+    _sw_p_run.result.reason == "ceiling probe ran 2.0 h at 4.00 kW" and _sw_p_run.probe_run is not None,
+    f"{_sw_p_run.result.reason!r}",
+)
+_sw_act = _sw_sid.override_action(
+    {"power": 2.0, "dhw_power": 1.0, "mode": "eco", "space_reason": "cheap", "dhw_reason": "cheap"},
+    3.25, "power_sweep", 4.0)
+R.check(
+    "the experiment's action has one owner: the plan's action with the command, its "
+    "normalised power, the supply it books, the experiment's mode, its kind, and the "
+    "experiment as both channels' reason; a zero command books the supply off and a "
+    "zero band top does not divide by zero",
+    _sw_act == {"power": 3.25, "dhw_power": 1.0, "mode": "system_identification", "kind": "power_sweep",
+                "power_normalized": 0.8125, "heat_pump_on": True,
+                "space_reason": "system_identification", "dhw_reason": "system_identification"}
+    and _sw_sid.override_action({}, 0.0, "fit", 4.0)["heat_pump_on"] is False
+    and _sw_sid.override_action({}, 0.05, "fit", 0.0)["power_normalized"] == 0.5,
+    f"{_sw_act}",
+)
+
+# The arbiter: the origin, the held floor, the hot-water bound.
+_sw_in = _FbCoord().arbiter_inputs()
+_sw_action = lambda kind, kw=2.0: {"mode": "system_identification", "power": kw, "kind": kind}  # noqa: E731
+R.check(
+    "pass_origin maps the sweep kind to the sweep origin, whatever duty the pass "
+    "served; draw_range's routing reads the same word",
+    _mr_pa.pass_origin(_mr_dc_replace(_sw_in, action=_sw_action("power_sweep")), "space", False, None, _mr_now)
+    == _mr_pa.pass_origin(_mr_dc_replace(_sw_in, action=_sw_action("power_sweep")), "dhw", False, None, _mr_now)
+    == _mr_pa.ORIGIN_SWEEP == _mr_dr.ORIGIN_SWEEP == "sweep"
+    and _mr_pa._experiment_kind(_mr_dc_replace(_sw_in, action=_sw_action("power_sweep"))) == "power_sweep"
+    and _mr_pa._experiment_kind(_mr_dc_replace(_sw_in, action={"mode": "system_identification"})) == ""
+    and _mr_pa._experiment_kind(_mr_dc_replace(_sw_in, action={"mode": "eco", "kind": "power_sweep"})) is None
+    and _mr_pa._experiment_kind(_mr_dc_replace(_sw_in, action=None)) is None,
+)
+
+
+class _SwCoord:
+    """The arbiter's coordinator surface on a flow set-point install with a
+    return sensor, a meter and a tank: band 1.0-4.0 kW, ceiling 55 degC."""
+
+    SET, INLET = "number.sw_set", "sensor.sw_return"
+
+    def __init__(self, inlet=30.0, step=0.5):
+        self.hass = FakeHass({
+            self.SET: FakeState("35", attributes={"min": 25, "max": 63, "step": step}),
+            self.INLET: FakeState(f"{inlet:.2f}", unit="°C"),
+            "select.sw_mode": FakeState("Heating", attributes={"options": list(_CP_OPTS)}),
+            "number.sw_dhw": FakeState("48", attributes={"min": 40, "max": 63}),
+        })
+        self._config = EntryConfig.from_mapping({
+            "pump_duty_mode": "control", "space_setpoint_entity": self.SET, "space_setpoint_unit": "flow",
+            "heat_pump_return_temp_entity": self.INLET, "heat_pump_power_entity": "sensor.sw_power",
+            "heat_pump_mode_entity": "select.sw_mode", "dhw_setpoint_entity": "number.sw_dhw",
+        })
+        self._current_action = {"mode": "eco", "power": 2.0}
+        self._thermal_params = _PaNS(dhw_setpoint=48.0, dhw_max_temp=48.0, min_electrical_power=1.0,
+                                     max_electrical_power=4.0)
+        self._optimization_result = _PaNS(
+            timestamps=[_SW_T0 + timedelta(minutes=15 * i) for i in range(48)], power_schedule=[2.0] * 48,
+            dhw_power_schedule=[0.0] * 48, optimal_setpoints=[21.0] * 48)
+        self.state = _PaNS(outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=None,
+                           dhw_start_hysteresis_k=None)
+        self.entry = _pa_entry(entry_id=f"sw{next(_FB_IDS)}")
+        self.draw, self.power = _mr_dr.DrawRange(), None
+
+    def _plan_is_stale(self):
+        return False
+
+    def arbiter_inputs(self):
+        return _mr_pa.ArbiterInputs(
+            hass=self.hass, config=self._config, mode=_PA_AUTO, plan=self._optimization_result,
+            plan_stale=False, entry_released=False, state=self.state,
+            thermal=_PaNS(params=self._thermal_params, curve_flow_temp=lambda _o: 34.2),
+            params=self._thermal_params, action=self._current_action, measured_power_kw=self.power,
+            disinfecting=False, draw=self.draw)
+
+
+class _SwPump:
+    """A synthetic pump behind ``_SwCoord``. It runs while the register sits
+    above the inlet. It draws 0.4 kW + 0.25 kW per K of lift up to a 3.2 kW
+    top under the configured 4.0. The inlet rises ``drift`` K a minute."""
+
+    def __init__(self, coord, inlet=30.0, drift=0.02):
+        self.coord, self.inlet, self.drift = coord, inlet, drift
+        self.held = _mr_pa.state_for(coord)
+        self.held.loaded = True
+        self.register, self.seen, self.starts, self.running = 35.0, 0, 0, False
+        self.readings = []
+
+    def kw(self):
+        lift = self.register - self.inlet
+        return min(0.4 + 0.25 * lift, 3.2) if lift > 0.0 else 0.05
+
+    def minute(self, now):
+        c = self.coord
+        c.power = round(self.kw(), 3)
+        self.readings.append((now, c.power))
+        c.hass.states.get(c.INLET).state = f"{self.inlet:.2f}"
+        _mr_aio.run(_mr_pa._arbitrate(c, self.held, c.arbiter_inputs(), "control", now))
+        sent = [float(d["value"]) for _dom, _s, d in c.hass.services.calls[self.seen:]
+                if (d or {}).get("entity_id") == c.SET]
+        self.seen = len(c.hass.services.calls)
+        if sent:
+            self.register = sent[-1]
+            c.hass.states.get(c.SET).state = f"{self.register}"
+        runs = self.register > self.inlet
+        self.starts += runs and not self.running
+        self.running = runs
+        self.inlet += self.drift
+        return self.register
+
+
+def _sw_hold(kind, drift=0.05, minutes=30):
+    """Five levels of ``minutes`` each under an experiment action naming
+    ``kind``: the set-points written per level, and the floor held."""
+    coord = _SwCoord(32.0, step=1.0)
+    pump = _SwPump(coord, 32.0, drift)
+    written, floors = [], []
+    for i, kw in enumerate(_sw_sid.sweep_levels_kw(1.0, 4.0)):
+        coord._current_action = {"mode": "system_identification", "power": kw, **kind}
+        written.append(sorted({pump.minute(_SW_T0 + timedelta(minutes=minutes * i + m)) for m in range(minutes)}))
+        floors.append(pump.held.sweep_floor_c)
+    return written, floors, coord, pump
+
+
+_sw_held, _sw_held_floors, _sw_held_c, _sw_held_p = _sw_hold({"kind": "power_sweep"})
+_sw_remap, _sw_remap_floors, _, _ = _sw_hold({"kind": "fit"})
+_sw_floor0 = _sw_held_floors[0]
+R.check(
+    "through the production _arbitrate, the inlet rising 0.05 K a minute: a sweep "
+    "writes one set-point per level, each the map of its level on the floor its "
+    "first pass read (the inlet then plus the lift), five distinct; the same levels "
+    "under the fit's kind (null) re-map on the inlet of each pass and write several",
+    all(len(w) == 1 for w in _sw_held) and len({w[0] for w in _sw_held}) == 5
+    and _sw_held_floors == [_sw_floor0] * 5 and _sw_floor0 == 32.0 + _SW_LIFT
+    and [w[0] for w in _sw_held] == [
+        float(round(_sw_map(kw, 1.0, 4.0, 55.0, _sw_floor0))) for kw in _sw_sid.sweep_levels_kw(1.0, 4.0)]
+    and max(len(w) for w in _sw_remap) > 1 and _sw_remap_floors == [None] * 5,
+    f"held {_sw_held} floor {_sw_held_floors} remap {_sw_remap}",
+)
+_sw_held_c._current_action = {"mode": "eco", "power": 2.0}
+_sw_after = _sw_held_p.minute(_SW_T0 + timedelta(minutes=151))
+_sw_after_floor = _sw_held_p.held.sweep_floor_c
+_sw_live_floor = _sw_held_p.held.last_pass.floor_c
+R.check(
+    "r16: the first pass whose action is not a sweep's forgets the held floor, and "
+    "the plan's level maps on the inlet of that pass (r1: a reload starts from a "
+    "fresh state, which holds none)",
+    _sw_after_floor is None and _mr_pa.ArbiterState().sweep_floor_c is None
+    and abs(_sw_live_floor - (_sw_held_p.inlet - 0.05 + _SW_LIFT)) < 1e-6
+    and _sw_live_floor > _sw_floor0 + 5.0,
+    f"{_sw_after_floor} live {_sw_live_floor} held {_sw_floor0}",
+)
+_sw_idle_c = _SwCoord()
+_sw_idle_c._current_action = _sw_action("power_sweep", 0.0)
+_sw_idle_p = _SwPump(_sw_idle_c)
+_sw_idle_p.held.sweep_floor_c = 40.0
+_sw_idle_c._current_action = _sw_action("ceiling_probe", 4.0)
+_sw_idle_p.minute(_SW_T0)
+R.check(
+    "r16: a probe's pass forgets a sweep's floor too (any kind but the sweep's)",
+    _sw_idle_p.held.sweep_floor_c is None,
+)
+_sw_band_c = _SwCoord(30.0)
+_sw_indoor = _SwCoord(30.0)
+_sw_indoor._config = EntryConfig.from_mapping({**_sw_indoor._config.raw, "space_setpoint_unit": "indoor"})
+R.check(
+    "the band a sweep is gated on is the heating ceiling less the floor a level maps "
+    "on now (55 - (30 + lift)); a warmer inlet narrows it; an install driving no flow "
+    "set-point reads none",
+    _mr_pa.sweep_band_k(_sw_band_c.arbiter_inputs()) == 55.0 - (30.0 + _SW_LIFT)
+    and _mr_pa.sweep_band_k(_SwCoord(45.0).arbiter_inputs()) == 55.0 - (45.0 + _SW_LIFT)
+    and _mr_pa.sweep_band_k(_sw_indoor.arbiter_inputs()) is None,
+    f"{_mr_pa.sweep_band_k(_sw_band_c.arbiter_inputs())}",
+)
+
+
+def _sw_duty(kind, tank, hysteresis, kw=2.0):
+    c = _SwCoord()
+    c._current_action = _sw_action(kind, kw)
+    c.state = _PaNS(outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=tank,
+                    dhw_start_hysteresis_k=hysteresis)
+    return _mr_pa._planned_duty(c, c.arbiter_inputs(), _SW_T0)
+
+
+R.check(
+    "the sweep's hot-water bound: with the tank below the pump's own start "
+    "temperature (48 - 5 = 43 degC) the pass serves hot water; at it, above it, with "
+    "no tank reading or no hysteresis read it stays space; a probe and a fit keep "
+    "today's suspension on the same cold tank",
+    _sw_duty("power_sweep", 42.9, 5.0) == "dhw" and _sw_duty("power_sweep", 43.0, 5.0) == "space"
+    and _sw_duty("power_sweep", 47.0, 5.0) == "space" and _sw_duty("power_sweep", None, 5.0) == "space"
+    and _sw_duty("power_sweep", 30.0, None) == "space" and _sw_duty("power_sweep", 30.0, 5.0, kw=0.0) == "dhw"
+    and _sw_duty("ceiling_probe", 30.0, 5.0) == "space" and _sw_duty("fit", 30.0, 5.0) == "space",
+)
+_sw_fb = _FbCoord(unit="flow", feedback=True, plan_kw=1.0)
+_sw_fb_in = _sw_fb.arbiter_inputs()
+R.check(
+    "the power feedback is off in a sweep's hold: a plan step at the level is the "
+    "loop's, the same level under the sweep's action is not",
+    _mr_pa._feedback_on(_sw_fb_in, "space", _FB_T0, _cp_boost.BoostState()) is True
+    and _mr_pa._feedback_on(_mr_dc_replace(_sw_fb_in, action=_sw_action("power_sweep", 1.0)), "space",
+                            _FB_T0, _cp_boost.BoostState()) is False,
+)
+
+# draw_range: the routing invariant, the yield, the store.
+_SW_CEIL, _SW_MID, _SW_GATE = (_mr_pa.FlowCommand(w, 25.0, 55.0) for w in (55.0, 40.0, 25.0))
+
+
+def _sw_fold(draw, drawn, command, experiment=True, *, sweep_pass=True, split=(2.0, 0.0), **flags):
+    if sweep_pass:
+        _mr_dr.note_pass(draw, _mr_pass(0, origin="sweep"))
+    kw = {"frozen": False, "distorted": False, "defrost": False, **flags}
+    _mr_dr.fold(draw, drawn, split, _MrParams(), command=command,
+                experiment_s=_SW_S0 if experiment else None, **kw)
+    return len(draw.samples), len(draw.idle), [c[2] for c in draw.ceiling]
+
+
+R.check(
+    "the routing invariant (draw_range.fold, the one place): a sweep's interval below "
+    "the band top reaches no window, no idle reading and no ceiling row; at the band "
+    "top it is a ceiling row marked sweep and still no window sample; held at the "
+    "gate it is no idle reading",
+    _sw_fold(_mr_dr.DrawRange(), 2.0, _SW_MID) == (0, 0, [])
+    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL) == (0, 0, ["sweep"])
+    and _sw_fold(_mr_dr.DrawRange(), 0.3, _SW_GATE, split=(0.0, 0.0)) == (0, 0, []),
+)
+R.check(
+    "null: the same three intervals with no sweep pass in them route as before -- "
+    "the window, a ceiling row marked probe, an idle reading",
+    _sw_fold(_mr_dr.DrawRange(), 2.0, _SW_MID, sweep_pass=False) == (1, 0, [])
+    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, sweep_pass=False) == (0, 0, ["probe"])
+    and _sw_fold(_mr_dr.DrawRange(), 0.3, _SW_GATE, split=(0.0, 0.0), sweep_pass=False) == (0, 1, []),
+)
+R.check(
+    "a sweep's band-top interval is ceiling evidence only by the probe's own rule: "
+    "not frozen, distorted or defrosting, running above standby, an experiment's "
+    "interval, with no hot water asked",
+    _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, frozen=True) == (0, 0, [])
+    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, distorted=True) == (0, 0, [])
+    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, defrost=True) == (0, 0, [])
+    and _sw_fold(_mr_dr.DrawRange(), 0.2, _SW_CEIL) == (0, 0, [])
+    and _sw_fold(_mr_dr.DrawRange(), None, _SW_CEIL) == (0, 0, [])
+    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, experiment=False) == (0, 0, [])
+    and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL, split=(2.0, 1.0)) == (0, 0, []),
+)
+_sw_seq = _mr_dr.DrawRange()
+_sw_seq_first = _sw_fold(_sw_seq, 2.0, _SW_MID)
+_sw_seq_flag = _sw_seq.map.sweep_seen
+_sw_seq_next = _sw_fold(_sw_seq, 2.0, _SW_MID, experiment=False, sweep_pass=False)
+_sw_dhw_pass = _mr_dr.DrawRange()
+_mr_dr.note_pass(_sw_dhw_pass, _mr_pass(0, origin="sweep", duty="dhw"))
+R.check(
+    "the flag is the interval's: the fold reads and clears it, so the first plan "
+    "interval after a sweep reaches the window again; a hot-water stand-down pass "
+    "marks its interval a sweep's too",
+    _sw_seq_first == (0, 0, []) and _sw_seq_flag is False and _sw_seq_next == (1, 0, [])
+    and _sw_dhw_pass.map.sweep_seen is True
+    and _sw_fold(_sw_dhw_pass, 2.0, _SW_MID, sweep_pass=False) == (0, 0, []),
+)
+R.check(
+    "the idle rule by name: the gate held, no hot water asked, nothing blocked on the "
+    "meter; one set-point step above the gate tolerance is not idle; and an interval "
+    "with no reading is none",
+    _mr_dr.is_idle_reading(0.0, _SW_GATE, blocked=False) is True
+    and _mr_dr.is_idle_reading(0.0, _mr_pa.FlowCommand(25.25, 25.0, 55.0), blocked=False) is True
+    and _mr_dr.is_idle_reading(0.0, _mr_pa.FlowCommand(25.3, 25.0, 55.0), blocked=False) is False
+    and _mr_dr.is_idle_reading(1.0, _SW_GATE, blocked=False) is False
+    and _mr_dr.is_idle_reading(0.0, _SW_GATE, blocked=True) is False
+    and _mr_dr.is_idle_reading(0.0, None, blocked=False) is False
+    and _sw_fold(_mr_dr.DrawRange(), None, _SW_GATE, split=(0.0, 0.0), sweep_pass=False) == (0, 0, []),
+)
+
+
+def _sw_level_pass(minute, level, written, drawn=2.0, duty="space", origin="sweep"):
+    return _mr_dc_replace(_mr_pass(minute, written=written, drawn=drawn, level=level, duty=duty, origin=origin),
+                          band_low_kw=1.0, band_high_kw=4.0)
+
+
+_sw_y = _mr_dr.DrawRange()
+for _sw_m in range(30):
+    _mr_dr.note_pass(_sw_y, _sw_level_pass(_sw_m, 1.0, 37.0, drawn=1.5 if _sw_m < 20 else 1.8))
+for _sw_m in range(30, 60):  # a level whose compressor never ran: a level, and no row
+    _mr_dr.note_pass(_sw_y, _sw_level_pass(_sw_m, 2.5, 46.0, drawn=0.1))
+for _sw_m in range(60, 70):  # the hot-water stand-down: its draw is the sweep's cost, no level
+    _mr_dr.note_pass(_sw_y, _sw_level_pass(_sw_m, 4.0, 25.0, drawn=3.0, duty="dhw"))
+for _sw_m in range(70, 90):
+    _mr_dr.note_pass(_sw_y, _sw_level_pass(_sw_m, 4.0, 55.0, drawn=3.2))
+_mr_dr.note_pass(_sw_y, _mr_pass(90, origin="plan"))
+_mr_dr.note_pass(_sw_y, _mr_pass(91, origin="plan", drawn=9.0))
+_mr_dr.fold(_sw_y, 2.0, (2.0, 0.0), _MrParams(), frozen=False, distorted=False, defrost=False, command=_SW_MID)
+_sw_yield = _mr_dr.sweep_yield(_sw_y)
+_sw_kwh = (20 * 1.5 + 10 * 1.8 + 30 * 0.1 + 10 * 3.0 + 20 * 3.2) / 60.0
+R.check(
+    "the yield report: per commanded level its fraction of the band, the set-point "
+    "held, and its rows' steady minutes with the minute-weighted drawn and inlet "
+    "means; a level whose compressor never ran is a level with zero steady minutes "
+    "and no means, never a point; a hot-water stand-down is no level",
+    [(lv["fraction"], lv["level_kw"], lv["held_c"], lv["steady_minutes"]) for lv in _sw_yield["levels"]]
+    == [(0.0, 1.0, 37.0, 27), (0.5, 2.5, 46.0, 0), (1.0, 4.0, 55.0, 17)]
+    and _sw_yield["levels"][0]["drawn_mean_kw"] == round((17 * 1.5 + 10 * 1.8) / 27, 3)
+    and _sw_yield["levels"][0]["inlet_mean_c"] == 30.0
+    and (_sw_yield["levels"][1]["drawn_mean_kw"], _sw_yield["levels"][1]["inlet_mean_c"]) == (None, None)
+    and _sw_yield["levels"][2]["drawn_mean_kw"] == 3.2,
+    f"{_sw_yield}",
+)
+R.check(
+    "the sweep's metered energy is each sweep pass's reading held to the next pass, "
+    "the stand-down's draw included, closed by the first pass after it and no "
+    "further (null: the 9.0 kW plan minute after it adds nothing)",
+    abs(_sw_yield["metered_kwh"] - round(_sw_kwh, 3)) < 1e-9 and _sw_yield["started_s"] == _MR_T0.timestamp()
+    and _sw_y.map.sweep.open_kw is None,
+    f"{_sw_yield['metered_kwh']} vs {_sw_kwh}",
+)
+_sw_y_doc = _sw_y.as_dict()
+_sw_y_back = _mr_dr.DrawRange.from_dict(_sw_y_doc)
+R.check(
+    "the last sweep is stored beside the rows and read back to the same yield; "
+    "store.DOMAINS declares its leaves; a record with none keeps no key; one that "
+    "does not read whole reads none",
+    _mr_dr.sweep_yield(_sw_y_back) == _sw_yield
+    and _mr_store.off_domain("hpo_accuracy", {"accuracy": {"draw": _sw_y_doc}}) == []
+    and "sweep" not in _mr_plain.as_dict() and _mr_dr.sweep_yield(_mr_plain) is None
+    and all(_mr_dr.DrawRange.from_dict({"sweep": bad}).map.sweep is None for bad in (
+        None, "x", {}, {**_sw_y_doc["sweep"], "kwh": "x"}, {**_sw_y_doc["sweep"], "kwh": float("nan")},
+        {**_sw_y_doc["sweep"], "levels": [[1.0, 1.0, 4.0]]}, {**_sw_y_doc["sweep"], "levels": 3})),
+    f"{_sw_y_doc['sweep']}",
+)
+_sw_again = _mr_dr.DrawRange.from_dict(_sw_y_doc)
+_mr_dr.note_pass(_sw_again, _sw_level_pass(89 + _mr_dr.SWEEP_GAP_MIN, 1.75, 41.0))
+_sw_same = _sw_again.map.sweep.start_s
+_mr_dr.note_pass(_sw_again, _sw_level_pass(90 + 2 * _mr_dr.SWEEP_GAP_MIN, 3.25, 50.0))
+R.check(
+    "sweep passes within SWEEP_GAP_MIN of the last are the same sweep; past it a new "
+    "one opens, its levels and energy its own",
+    _sw_same == _MR_T0.timestamp() and _sw_again.map.sweep.start_s > _sw_same
+    and [lv[0] for lv in _sw_again.map.sweep.levels] == [3.25] and _sw_again.map.sweep.kwh == 0.0,
+    f"{_sw_again.map.sweep}",
+)
+R.check(
+    "the rows a level already holds (sysid's choice of levels reads it): sweep rows "
+    "at that level only, to a stored cell's precision; none without a store",
+    _mr_dr.sweep_rows_at(_sw_y, 1.0) == 1 and _mr_dr.sweep_rows_at(_sw_y, 1.0004) == 1
+    and _mr_dr.sweep_rows_at(_sw_y, 1.002) == 0 and _mr_dr.sweep_rows_at(_sw_y, 2.5) == 0
+    and _mr_dr.sweep_rows_at(_sw_y, 2.0) == 0 and _mr_dr.sweep_rows_at(None, 1.0) == 0,
+)
+R.check(
+    "the draw diagnostics publish the last sweep (none: null)",
+    _mr_dr.diagnostics_view(_sw_y, _MrParams(), _CPD_CAP, _SW_S0)["last_sweep"] == _sw_yield
+    and _mr_dr.diagnostics_view(_mr_dr.DrawRange(), _MrParams(), _CPD_CAP, _SW_S0)["last_sweep"] is None,
+)
+
+
+# One sweep night through the production experiment, arbiter and fold, on the
+# synthetic pump: the coordinator's pairing (an interval's own mode, split and
+# command, folded a cycle later).
+def _sw_night(sweep=True, levels=None, tank=None):
+    coord = _SwCoord(30.0)
+    if tank is not None:
+        coord.state = _PaNS(outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=tank,
+                            dhw_start_hysteresis_k=5.0)
+    pump = _SwPump(coord)
+    s = _sw_sid.SystemIdentification(_sw_cfg())
+    if sweep:
+        assert s.arm(_SW_T0, learner_samples=482, probe=coord.draw, sweep=levels or tuple(
+            (_mr_dr.sweep_rows_at(coord.draw, kw), kw) for kw in _sw_sid.sweep_levels_kw(1.0, 4.0)))
+    pending, taken, run_minutes = None, [], []
+    for k in range(10):
+        now = _SW_T0 + timedelta(minutes=30 * k)
+        if pending is not None:
+            before = len(coord.draw.ceiling)
+            _mr_dr.fold(coord.draw, round(pump.kw(), 3), (pending["kw"], 0.0), coord._thermal_params,
+                        frozen=False, distorted=False, defrost=False, command=pending["cmd"],
+                        experiment_s=pending["when"] if pending["sid"] else None)
+            taken += [round(pump.kw(), 3)] * (len(coord.draw.ceiling) - before)
+        why = _sw_sid.sweep_hold_reason(s, lambda: _mr_pa.sweep_band_k(coord.arbiter_inputs()))
+        assert why is None, why
+        override = s.step(now, 21.0, 2.0, 0.5, _SW_FLAT, 482, 4.0, cop=3.0, plan_power_kw=2.0,
+                          house=_SW_HEAVY) if sweep else None
+        coord._current_action = ({"mode": "eco", "power": 2.0} if override is None else
+                                 _sw_sid.override_action({"mode": "eco"}, override, s.kind, 4.0))
+        for m in range(30):
+            pump.minute(now + timedelta(minutes=m))
+            run_minutes += [pump.readings[-1][1]] if override is not None else []
+        pending = {"sid": override is not None, "kw": 2.0 if override is None else override,
+                   "when": now.timestamp(), "cmd": _mr_pa._flow_command(coord.arbiter_inputs(), pump.held)}
+    return _PaNS(coord=coord, pump=pump, sysid=s, taken=taken, run_kwh=sum(run_minutes) / 60.0)
+
+
+_sw_n, _sw_n_plan = _sw_night(), _sw_night(sweep=False)
+_sw_n_y = _mr_dr.sweep_yield(_sw_n.coord.draw)
+_sw_n_rows = [r for r in _sw_n.coord.draw.map.rows if r[15] == "sweep"]
+R.check(
+    "the synthetic sweep night: five levels held at five distinct set-points mapped "
+    "on the floor the first step pass read, each one segment of 27 steady minutes "
+    "(the rule's 30 less the settle), their draws rising with the set-point up to "
+    "the pump's 3.2 kW top, every row marked sweep and space",
+    [lv["fraction"] for lv in _sw_n_y["levels"]] == [0.0, 0.5, 0.25, 1.0, 0.75]
+    and len({lv["held_c"] for lv in _sw_n_y["levels"]}) == 5
+    and [lv["steady_minutes"] for lv in _sw_n_y["levels"]] == [27] * 5
+    and len(_sw_n_rows) == 5 and all(r[16] == "space" for r in _sw_n_rows)
+    and len({r[5] for r in _sw_n_rows}) == 1
+    and _sw_n_y["levels"][0]["drawn_mean_kw"] < _sw_n_y["levels"][2]["drawn_mean_kw"]
+    < _sw_n_y["levels"][3]["drawn_mean_kw"] == 3.2,
+    f"{_sw_n_y}",
+)
+R.check(
+    "the cost: the published metered energy equals the meter's own minute readings "
+    "summed over the run, and sits under the published bound (5 x 0.5 h x 4.0 kW)",
+    abs(_sw_n_y["metered_kwh"] - round(_sw_n.run_kwh, 3)) < 1e-9 and _sw_n_y["metered_kwh"] < 10.0
+    and _sw_n.sysid.result.reason.startswith("power-response sweep held 5 of 5 levels"),
+    f"{_sw_n_y['metered_kwh']} vs {_sw_n.run_kwh}",
+)
+R.check(
+    "where the night's draws went: the band-top level is the one ceiling row, marked "
+    "sweep, and the probe's clock is unmoved; no sweep interval reached the window "
+    "(4 plan intervals folded, against 9 on the same night with no sweep) or an idle "
+    "reading",
+    [c[2] for c in _sw_n.coord.draw.ceiling] == ["sweep"] and _sw_n.coord.draw.probe_since() is None
+    and len(_sw_n.coord.draw.samples) == 4 and len(_sw_n_plan.coord.draw.samples) == 9
+    and not _sw_n.coord.draw.idle and not _sw_n_plan.coord.draw.ceiling,
+    f"{list(_sw_n.coord.draw.ceiling)} window {len(_sw_n.coord.draw.samples)}",
+)
+_sw_no_top = _sw_night(levels=tuple((0, kw) for kw in (1.0, 2.5, 1.75, 3.25)))
+R.check(
+    "null: the same night without its band-top level leaves the ceiling store empty",
+    not _sw_no_top.coord.draw.ceiling and len(_mr_dr.sweep_yield(_sw_no_top.coord.draw)["levels"]) == 4,
+)
+_sw_top_row = [r for r in _sw_n_rows if r[6] == 4.0][0]
+R.check(
+    "r17: the store takes the meter's reading at the close of the band-top interval, "
+    "the probe's pairing; on this run it equals that segment's steady drawn mean",
+    _sw_n.taken == [3.2] and abs(_sw_top_row[13] - _sw_n.taken[0]) < 1e-9
+    and _sw_n.coord.draw.ceiling[0][0] == 3.2,
+    f"{_sw_n.taken} row {_sw_top_row[13]}",
+)
+R.check(
+    "r2: the sweep night starts the compressor no more often than the same night "
+    "under the plan at one level; and the floor it held is forgotten by the night's end",
+    _sw_n.pump.starts <= _sw_n_plan.pump.starts == 1 and _sw_n.pump.held.sweep_floor_c is None,
+    f"{_sw_n.pump.starts} vs {_sw_n_plan.pump.starts}",
+)
+_sw_readers = lambda n: (  # noqa: E731
+    _mr_dr.ask_evidence(n.coord.draw), n.coord.draw.engaged, list(n.coord.draw.idle),
+    _mr_dr.power_floor_kw(n.coord.draw, _MrParams()))
+_sw_plan_only = _mr_dr.DrawRange()
+for _sw_s, _sw_c in zip(_sw_n.coord.draw.samples, _sw_n.coord.draw.commands):
+    _sw_plan_only.observe(_sw_s[0], _sw_s[1], 1.0, 4.0, _sw_c)
+R.check(
+    "null: the window after the sweep night holds only its plan intervals -- "
+    "samples, commands, the latch and the ask evidence are those of a window fed "
+    "those four intervals and nothing else",
+    list(_sw_plan_only.samples) == list(_sw_n.coord.draw.samples)
+    and list(_sw_plan_only.commands) == list(_sw_n.coord.draw.commands)
+    and _sw_plan_only.engaged == _sw_n.coord.draw.engaged
+    and _mr_dr.ask_evidence(_sw_plan_only) == _mr_dr.ask_evidence(_sw_n.coord.draw)
+    and all(a == 2.0 for _d, a in _sw_n.coord.draw.samples),
+)
+_sw_tank = _sw_night(tank=30.0)
+_sw_tank_y = _mr_dr.sweep_yield(_sw_tank.coord.draw)
+R.check(
+    "a sweep night on a tank below its start temperature serves hot water on every "
+    "pass: no level is held and no row kept, the passes are still the sweep's (the "
+    "window gets none of them), and the energy is metered",
+    _sw_tank_y["levels"] == [] and not [r for r in _sw_tank.coord.draw.map.rows if r[15] == "sweep"]
+    and len(_sw_tank.coord.draw.samples) == 4 and not _sw_tank.coord.draw.ceiling
+    and _sw_tank_y["metered_kwh"] > 0.0,
+    f"{_sw_tank_y}",
+)
+
+# The sweep's hot-water stand-down and the minimum mode legs (#3859). The
+# stand-down passes them by, as a boost, a block and a disinfection hold do.
+# A pass outside the experiment, on the same tank, leg and plan, still keeps
+# the heating leg the pump is in.
+_sw_ds, _sw_pm = _mr_pa.duty_switch, _mr_pa.pump_mode  # the arbiter's own, the module under test
+
+
+def _sw_legged(action):
+    """(planned duty, the duty a hot-water ask is served, the minimum hot-water
+    leg, the minutes the plan keeps hot water) on a tank at 30 degC below its
+    43 degC start, a heating leg one minute old."""
+    coord = _SwCoord(30.0)
+    coord._config = EntryConfig.from_mapping({**coord._config, "mode_leg_dhw_min_minutes": 10})
+    coord.state = _PaNS(outdoor_temperature=2.0, room_temperature=21.0, dhw_temperature=30.0,
+                        dhw_start_hysteresis_k=5.0)
+    coord._current_action = action
+    rec = _sw_ds.record_for(coord)
+    rec.loaded, rec.leg = True, (_sw_pm.MODE_HEAT, _SW_T0 - timedelta(minutes=1), None)
+    inp = coord.arbiter_inputs()
+    i = _mr_pa.plan_step_index(inp.plan, _SW_T0)
+    rule = _sw_ds.leg_rule(rec, inp.config)
+    legs = _sw_ds._plan_legs(inp.plan, rule, _mr_pa.PLAN_STEP_MINUTES)
+    return (_mr_pa._planned_duty(coord, inp, _SW_T0), _mr_pa._served(coord, inp, "dhw", _SW_T0),
+            _mr_pa._share(coord, inp, "dhw", _SW_T0),
+            rule.dhw_min, _sw_ds._kept_minutes(legs[i:], inp.plan.timestamps[i], _SW_T0, "dhw"))
+
+
+_sw_leg_sweep = _sw_legged({**_sw_action("power_sweep"), "heat_pump_on": True})
+_sw_leg_plan = _sw_legged({"mode": "eco", "power": 2.0})
+R.check(
+    "a sweep pass on a tank below its start temperature serves hot water at once, "
+    "past a 10-minute minimum hot-water leg the plan keeps for 0 minutes and a "
+    "heating leg one minute old; the plan step's own share still keeps that leg "
+    "(null: a plan pass on the same tank, leg and plan, asked for hot water, "
+    "is served the heating leg)",
+    _sw_leg_sweep == ("dhw", "dhw", "space", 10.0, 0.0) and _sw_leg_plan == ("space", "space", "space", 10.0, 0.0),
+    f"sweep {_sw_leg_sweep} plan {_sw_leg_plan}",
+)
+
+
+# The coordinator and the buttons.
+_sw_c_sweep = _cp_coord(samples=150, **_CP_PROBE_CFG)
+_sw_c_sweep._sysid.phase = _sw_sid.PHASE_IDLE
+_sw_c_sweep.arm_system_identification(sweep=True)
+_sw_c_none = _cp_coord(samples=150)
+_sw_c_none._sysid.phase = _sw_sid.PHASE_IDLE
+_sw_c_none_refused = _sw_c_none.arm_system_identification(sweep=True)
+_sw_c_first = _cp_coord(samples=150, **_CP_PROBE_CFG)
+_sw_c_p = _sw_c_sweep._ctx._thermal_params if hasattr(_sw_c_sweep, "_ctx") else _sw_c_sweep._thermal_params
+R.check(
+    "the coordinator's route: the sweep press arms the sweep on a flow-metered "
+    "install, its levels the hub's band beside the rows held, and is refused with the "
+    "reason on one that cannot run it; the system-identification press on an "
+    "unconverged, unlearned install arms the probe first and says so",
+    _sw_c_sweep._sysid.kind == "power_sweep" and _sw_c_sweep._sysid.active
+    and [kw for _n, kw in _sw_c_sweep._sysid._sweep]
+    == list(_sw_sid.sweep_levels_kw(_sw_c_p.min_electrical_power, _sw_c_p.max_electrical_power))
+    and all(n == 0 for n, _kw in _sw_c_sweep._sysid._sweep)
+    and not _sw_c_none._sysid.active and _sw_c_none._sysid.result.reason == "no metered flow set-point to sweep"
+    and _sw_c_none_refused == "no metered flow set-point to sweep"
+    and _sw_c_first._sysid.kind == "ceiling_probe"
+    and _sw_c_first._sysid.result.reason == "armed the ceiling probe: the pump's top is not learned yet",
+    f"{_sw_c_sweep._sysid.kind} {_sw_c_sweep._sysid._sweep} {_sw_c_none._sysid.result.reason!r}",
+)
+_sw_seen_band = []
+_sw_band_real = _mr_pa.sweep_band_k
+_sw_hold_real = _sw_sid.hold_reason
+_sw_band_now = [20.0]
+_mr_pa.sweep_band_k = lambda inp: _sw_seen_band.append(inp) or _sw_band_now[0]
+_sw_sid.hold_reason = lambda *args: None  # these stub installs configure no room sensor
+try:
+    _sw_band_now[0] = 3.0
+    _cp_sysid_cycle(_sw_c_sweep)
+    _sw_c_held = (_sw_c_sweep._sysid.phase, _sw_c_sweep._sysid.held)
+    _sw_band_now[0] = 20.0
+    _cp_sysid_cycle(_sw_c_sweep)
+    _sw_band_calls = len(_sw_seen_band)
+    _cp_sysid_cycle(_sw_c_first)
+finally:
+    _mr_pa.sweep_band_k, _sw_sid.hold_reason = _sw_band_real, _sw_hold_real
+R.check(
+    "through the coordinator's cycle: an armed sweep on warm water waits, held with "
+    "the reason, and once the band opens that hold is gone; the band is read from the "
+    "arbiter's inputs for a sweep's cycle only -- an armed probe's cycle reads no "
+    "entity for it",
+    _sw_c_held == (_sw_sid.PHASE_ARMED, "the water is too warm for a sweep")
+    and _sw_c_sweep._sysid.held is None
+    and _sw_band_calls == 2 and len(_sw_seen_band) == 2
+    and all(isinstance(i, _mr_pa.ArbiterInputs) for i in _sw_seen_band),
+    f"{_sw_c_held} {_sw_c_sweep._sysid.phase} {_sw_band_calls} {len(_sw_seen_band)}",
+)
+
+
+class _SwPress:
+    """The coordinator half a button press reaches."""
+
+    system_identification_active = False
+    last_update_success = True
+
+    def __init__(self):
+        self.armed = []
+
+    def arm_system_identification(self, sweep=False):
+        self.armed.append(sweep)
+
+    async def async_request_refresh(self):
+        pass
+
+
+class _SwEntry:
+    """The entry a press hands its work to; run here, after the press returned."""
+
+    def __init__(self):
+        self.work = []
+
+    def async_create_background_task(self, hass, work, name=None):
+        self.work.append(work)
+
+
+_sw_press, _sw_entry = _SwPress(), _SwEntry()
+for _sw_cls in (_sw_button.SystemIdentificationButton, _sw_button.PowerResponseSweepButton):
+    _sw_b = object.__new__(_sw_cls)
+    _sw_b.coordinator, _sw_b.hass, _sw_b._entry = _sw_press, None, _sw_entry
+    _cp_aio.run(_sw_cls.async_press(_sw_b))
+    _cp_aio.run(_sw_entry.work.pop())
+R.check(
+    "the two buttons: the system-identification press asks for no sweep, the "
+    "power-response press asks for one, and the sweep button is the "
+    "system-identification button's kind (its gate and its busy state)",
+    _sw_press.armed == [False, True]
+    and issubclass(_sw_button.PowerResponseSweepButton, _sw_button.SystemIdentificationButton),
+    f"{_sw_press.armed}",
+)
+
+
+# The boundaries and wiring the block above does not reach on its way.
+_sw_pred_real = _sw_sid._predict_step_excursion_plant
+_sw_sid._predict_step_excursion_plant = lambda *args, **kw: (0.8, 5.0)
+try:
+    _sw_at_bound = _sw_cc(_SW_HEAVY, 2.0, 12.0)
+finally:
+    _sw_sid._predict_step_excursion_plant = _sw_pred_real
+R.check(
+    "the comfort bound reads the predicted peak, not the final, and a peak exactly on "
+    "the bound fits",
+    _sw_at_bound == 5,
+    f"{_sw_at_bound}",
+)
+_sw_night_of = lambda start, end: [  # noqa: E731
+    h for h in range(24) if _sw_sid._in_night(_sw_cfg(start_hour=start, end_hour=end), h)]
+R.check(
+    "the night window: 23 to 5 wraps midnight and excludes 5; 1 to 5 does not wrap; "
+    "a window whose two ends are the same hour is empty",
+    _sw_night_of(23, 5) == [0, 1, 2, 3, 4, 23] and _sw_night_of(1, 5) == [1, 2, 3, 4]
+    and _sw_night_of(3, 3) == [],
+    f"{_sw_night_of(23, 5)} {_sw_night_of(1, 5)} {_sw_night_of(3, 3)}",
+)
+_sw_hp = lambda price, horizon, spread=False, at=_SW_T0: _sw_sid._hour_price_refusal(  # noqa: E731
+    _sw_cfg(), at, price, horizon, spread)
+_SW_RAMP = np.linspace(0.5, 1.0, 96)
+R.check(
+    "the hour and the price: outside the window refuses first; a price above the "
+    "horizon's 30th percentile refuses and one on it does not; with no horizon no "
+    "price refuses; and only a kind that needs a spread (the probe) refuses a flat "
+    "horizon or none, a spread of half a krona being one",
+    _sw_hp(0.5, _SW_FLAT, at=_SW_T0.replace(hour=12)) == "outside the night window"
+    and _sw_hp(float(np.percentile(_SW_RAMP, 30.0)), _SW_RAMP) is None
+    and _sw_hp(float(np.percentile(_SW_RAMP, 30.0)) + 1e-9, _SW_RAMP) == "electricity is not cheap enough"
+    and _sw_hp(9.0, None) is None and _sw_hp(0.5, _SW_FLAT) is None
+    and _sw_hp(0.5, _SW_FLAT, True) == _sw_hp(0.5, None, True) == "a flat price has no cheap hour to probe in"
+    and _sw_hp(0.5, _SW_RAMP, True) is None,
+)
+_SW_THIN = HousePlant(ua=0.05, capacity=0.8, gains=0.3, slab_mass=0.1, slab_transfer=1.0)
+R.check(
+    "the COP floor a probe's heat is sized on is 0.1, not more: at a COP of 0.15 the "
+    "thin house's top is 0.75 kW of heat, which holds no two cycles, and the probe "
+    "aborts; at 0.2 it is 1.0 kW and the probe steps",
+    _cp_begin(_SW_THIN, cop=0.15, kind="probe")[2] == _sw_sid.PHASE_ABORTED
+    and _cp_begin(_SW_THIN, cop=0.2, kind="probe")[0] is True,
+    f"{_cp_begin(_SW_THIN, cop=0.15, kind='probe')} {_cp_begin(_SW_THIN, cop=0.2, kind='probe')}",
+)
+R.check(
+    "the cheap-cycle count stops at a day: an all-day window with no horizon is 48",
+    _sw_sid.cheap_night_cycles(_sw_cfg(start_hour=0, end_hour=24), _SW_T0, None) == 48,
+)
+R.check(
+    "an experiment never armed holds no sweep levels, so a step driven on it reads none",
+    _sw_sid.SystemIdentification()._sweep == (),
+)
+_sw_p_wee, _ = _sw_run(prices=np.linspace(0.5, 2.0, 96), sweep=False, house=_CP_WEE, cycles=4)
+_sw_edge8, _sw_edge8_out = _sw_run(band=8.0)
+_sw_two_wee, _ = _sw_run(house=_CP_WEE, at=_SW_T0.replace(hour=2, minute=30) + timedelta(days=1), cycles=4)
+R.check(
+    "after the settle: a probe no two cycles of which fit aborts with its own reason "
+    "and leaves its clock unset (it never ran); a sweep on a band of exactly 8 K "
+    "runs; and with exactly two cheap cycles left a sweep the comfort bound refuses "
+    "says so, not that the night is short",
+    _sw_p_wee.phase == _sw_sid.PHASE_ABORTED
+    and _sw_p_wee.result.reason == "no probe step of two cycles fits within the comfort bound"
+    and _sw_p_wee.probe_run is None
+    and _sw_edge8_out == _sw_full_out and _sw_edge8.phase == _sw_sid.PHASE_DONE
+    and _sw_two_wee.result.reason == "no sweep fits within the comfort bound",
+    f"{_sw_p_wee.result.reason!r} {_sw_edge8_out} {_sw_two_wee.result.reason!r}",
+)
+_sw_afc_draw = _mr_dr.DrawRange()
+_sw_afc_draw.map.rows.append((_MR_MIN0, 5) + (None,) * 4 + (2.5,) + (None,) * 8 + ("sweep", "space"))
+_sw_afc_plant = ThermalParameters(min_electrical_power=1.0, max_electrical_power=4.0)
+_sw_afc, _sw_afc_sweep = (_sw_sid.SystemIdentification(_sw_cfg()) for _ in range(2))
+_sw_afc_armed = (
+    _sw_sid.arm_from_config(_sw_afc, _SW_T0, _CpOnCfg(_CP_PROBE_CFG), _sw_afc_plant, 482, _sw_afc_draw),
+    _sw_sid.arm_from_config(_sw_afc_sweep, _SW_T0, _CpOnCfg(_CP_PROBE_CFG), _sw_afc_plant, 482, _sw_afc_draw, True),
+)
+R.check(
+    "arm_from_config arms no sweep unless told the press was the sweep button's; "
+    "told so, the levels are the plant's band, each beside the sweep rows the store "
+    "holds for it",
+    _sw_afc_armed == (True, True) and _sw_afc.kind == "ceiling_probe" and _sw_afc._sweep == ()
+    and _sw_afc_sweep.kind == "power_sweep"
+    and _sw_afc_sweep._sweep == ((0, 1.0), (1, 2.5), (0, 1.75), (0, 4.0), (0, 3.25)),
+    f"{_sw_afc.kind} {_sw_afc_sweep._sweep}",
+)
+_sw_c_sweep._sysid.phase = _sw_sid.PHASE_STEP
+_sw_c_sweep._sysid.phase_started = _cp_cmod.dt_util.now() - timedelta(minutes=30)
+_sw_c_sweep._sysid._baseline_temp = _sw_c_sweep._current_state.room_temperature
+_sw_c_sweep._sysid._step_hours = 2.5
+_sw_sid.hold_reason = lambda *args: None
+_sw_price_real = _sw_c_sweep._get_current_price
+_sw_c_sweep._get_current_price = lambda: 1.0
+try:
+    _cp_sysid_cycle(_sw_c_sweep)
+finally:
+    _sw_sid.hold_reason = _sw_hold_real
+R.check(
+    "a sweep's step cycle through the coordinator adopts the experiment's action: its "
+    "mode, the sweep kind and the first level's power",
+    _sw_c_sweep._current_action.get("mode") == "system_identification"
+    and _sw_c_sweep._current_action.get("kind") == "power_sweep"
+    and _sw_c_sweep._current_action.get("power") == _sw_c_sweep._sysid._sweep[0][1],
+    f"{_sw_c_sweep._current_action}",
+)
+R.check(
+    "the sweep's stored energy is rounded to four decimals, a ceiling sample to three",
+    _mr_dr.SweepRun(0.0, 0.0, 0.123456).as_dict()["kwh"] == 0.1235
+    and (lambda d: d.observe_ceiling(3.14159, 1.0) or d.as_dict()["ceiling"])(_mr_dr.DrawRange()) == [[3.142, 1.0]],
+)
+_sw_e = _mr_dr.DrawRange()
+_mr_dr.note_pass(_sw_e, _sw_level_pass(0, 1.0, 37.0, drawn=3.6))
+_mr_dr.note_pass(_sw_e, _mr_dc_replace(_sw_level_pass(0, 1.0, 37.0, drawn=1.2), at=_MR_T0 + timedelta(seconds=30)))
+_sw_e_30s = _sw_e.map.sweep.kwh
+_mr_dr.note_pass(_sw_e, _mr_dc_replace(_sw_level_pass(0, 1.0, 37.0, drawn=7.2), at=_MR_T0 + timedelta(seconds=10)))
+_sw_e_behind = _sw_e.map.sweep.kwh
+_mr_dr.note_pass(_sw_e, _mr_dc_replace(_mr_pass(0, origin="plan"),
+                                       at=_MR_T0 + timedelta(seconds=30, minutes=_mr_dr.SWEEP_GAP_MIN)))
+_sw_e_gap = _sw_e.map.sweep.kwh
+_sw_e2 = _mr_dr.DrawRange()
+_mr_dr.note_pass(_sw_e2, _sw_level_pass(0, 1.0, 37.0, drawn=3.6))
+_mr_dr.note_pass(_sw_e2, _mr_dc_replace(_mr_pass(0, origin="plan"),
+                                        at=_MR_T0 + timedelta(seconds=1, minutes=_mr_dr.SWEEP_GAP_MIN)))
+R.check(
+    "the energy between passes: a listener's pass 30 seconds on holds the reading for "
+    "those 30 seconds; a pass stamped behind the last holds it for none; the pass "
+    "that closes a sweep exactly SWEEP_GAP_MIN later counts that whole gap, one a "
+    "second later counts none",
+    abs(_sw_e_30s - 3.6 * 30 / 3600.0) < 1e-12 and _sw_e_behind == _sw_e_30s
+    and abs(_sw_e_gap - (_sw_e_behind + 7.2 * _mr_dr.SWEEP_GAP_MIN / 60.0)) < 1e-12
+    and _sw_e2.map.sweep.kwh == 0.0,
+    f"{_sw_e_30s} {_sw_e_behind} {_sw_e_gap} {_sw_e2.map.sweep.kwh}",
+)
+_sw_w = _mr_dr.DrawRange()
+for _sw_m in range(30):  # one stop at minute 13: two runs of one level
+    _mr_dr.note_pass(_sw_w, _mr_dc_replace(
+        _sw_level_pass(_sw_m, 2.0, 41.0, drawn=0.1 if _sw_m == 13 else 2.0 if _sw_m < 13 else 2.6),
+        inlet_c=30.0 if _sw_m < 13 else 32.0))
+for _sw_m in range(30, 40):
+    _mr_dr.note_pass(_sw_w, _mr_dc_replace(_sw_level_pass(_sw_m, 1.23456, 39.0), band_low_kw=4.0))
+_sw_w.map.take_pass(None)
+_sw_w.map.commit_runs(True)
+_sw_w.map.rows.append((_MR_MIN0 + 50, 5) + (None,) * 13 + ("sweep", "space"))
+_sw_w_y = _mr_dr.sweep_yield(_sw_w)
+R.check(
+    "the yield's arithmetic: two runs of one level weigh by their steady minutes (10 "
+    "and 13: the drawn mean 2.339, the inlet mean 31.13); the fraction is to three "
+    "decimals (a third is 0.333) and none on a band with no width; the level is to "
+    "three decimals; a sweep row with an unread level belongs to no level",
+    [lv["steady_minutes"] for lv in _sw_w_y["levels"]] == [23, 7]
+    and _sw_w_y["levels"][0]["drawn_mean_kw"] == round((10 * 2.0 + 13 * 2.6) / 23, 3) == 2.339
+    and _sw_w_y["levels"][0]["inlet_mean_c"] == round((10 * 30.0 + 13 * 32.0) / 23, 3)
+    and _sw_w_y["levels"][0]["fraction"] == 0.333
+    and (_sw_w_y["levels"][1]["fraction"], _sw_w_y["levels"][1]["level_kw"]) == (None, 1.235)
+    and _mr_dr.sweep_rows_at(_sw_w, 2.0) == 2 and _mr_dr.sweep_rows_at(_sw_w, 1.2346) == 1,
+    f"{_sw_w_y}",
+)
+R.check(
+    "a stored ceiling row drawing exactly RUNNING_FLOOR_KW is dropped, as one under "
+    "it; hot water asked at any level is no idle reading",
+    [c[0] for c in _mr_dr.DrawRange.from_dict(
+        {"ceiling": [[_mr_dr.RUNNING_FLOOR_KW, 1.0], [0.26, 2.0], [0.1, 3.0]]}).ceiling] == [0.26]
+    and _mr_dr.is_idle_reading(0.5, _SW_GATE, blocked=False) is False,
+)
+_sw_loop = _fb_sim(minutes=30, unit="flow")
+R.check(
+    "the feedback loop still runs through desired on a water set-point (the state "
+    "it and the sweep's floor are read from)",
+    _sw_loop["held"].feedback is not None,
+)
+_sw_built = []
+_sw_c_first.config_entry.runtime_data = _sw_c_first
+_cp_aio.run(_sw_button.async_setup_entry(None, _sw_c_first.config_entry, _sw_built.extend))
+R.check(
+    "the platform adds the sweep button beside the system-identification one, under "
+    "its own key and translation key",
+    [type(b).__name__ for b in _sw_built].count("PowerResponseSweepButton") == 1
+    and len(_sw_built) == 7
+    and [(b._key, b._attr_translation_key) for b in _sw_built if type(b) is _sw_button.PowerResponseSweepButton]
+    == [("power_response_sweep", "learning_measure_power_response")],
+    f"{[type(b).__name__ for b in _sw_built]}",
+)
+
+
 R.section("fabric_learning: the fabric folds as functions of interval values")
 # The fixtures this span's checks read from tests/features.py, rebuilt here (a seam script shares no process with the frozen file).
 from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
diff --git a/tests/finite_boundary.py b/tests/finite_boundary.py
index fc02032295..61e6baa2eb 100644
--- a/tests/finite_boundary.py
+++ b/tests/finite_boundary.py
@@ -1948,7 +1948,7 @@ def _a6_enrich(coord, t0) -> None:
     draw.samples.extend([(1.25, 1.0), (1.75, 1.5), (2.5, 2.0)])
     draw.commands.extend([(35.5, 55.0), (40.5, 55.0), (45.5, 55.0)])
     draw.idle.extend([0.125, 0.375])
-    draw.ceiling.extend([(3.25, t0.timestamp() - 3600.0)])
+    draw.ceiling.extend([(3.25, t0.timestamp() - 3600.0, "probe")])
     coord._accuracy.draw = draw
     coord._measured_cop.record(3.17, True, 52.5, t0 - _dt.timedelta(hours=2))
     learner = coord._dhw_learner
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.probe_since.RETURN_DEL.0536eb1f.json b/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.probe_since.RETURN_DEL.0536eb1f.json
new file mode 100644
index 0000000000..8b50379dd8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.probe_since.RETURN_DEL.0536eb1f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:DrawRange.probe_since RETURN_DEL 0536eb1f",
+  "killed_by": "tests/features.py",
+  "old": "        return max((t for _, t, source in self.ceiling if source == SOURCE_PROBE), default=None)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/MapRows.commit_runs.RETURN_DEL.dbcc2d3d.json b/tests/mutation_ledger/killed_by/draw_range.py/MapRows.commit_runs.RETURN_DEL.dbcc2d3d.json
new file mode 100644
index 0000000000..4aba940051
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/MapRows.commit_runs.RETURN_DEL.dbcc2d3d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:MapRows.commit_runs RETURN_DEL dbcc2d3d",
+  "killed_by": "tests/features.py",
+  "old": "        return sweep",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.BOOLOP.b9f8383e.json b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.BOOLOP.b9f8383e.json
new file mode 100644
index 0000000000..2df500cfa3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.BOOLOP.b9f8383e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:SweepRun.take_pass BOOLOP b9f8383e",
+  "killed_by": "tests/features.py",
+  "old": "        if level is not None and all(seen[0] != level[0] for seen in self.levels):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if level is not None or all(seen[0] != level[0] for seen in self.levels):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CLAMP_DROP.25695ab8.json b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CLAMP_DROP.25695ab8.json
new file mode 100644
index 0000000000..4eb52daf4c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CLAMP_DROP.25695ab8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:SweepRun.take_pass CLAMP_DROP 25695ab8",
+  "killed_by": "tests/features.py",
+  "old": "        self.last_s, self.open_kw = max(at, self.last_s), rec.drawn_kw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`self.last_s, self.open_kw = (at), rec.drawn_kw`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CLAMP_DROP.49b5feba.json b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CLAMP_DROP.49b5feba.json
new file mode 100644
index 0000000000..a78dd2603f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CLAMP_DROP.49b5feba.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:SweepRun.take_pass CLAMP_DROP 49b5feba",
+  "killed_by": "tests/features.py",
+  "old": "            self.kwh += self.open_kw * max(at - self.last_s, 0.0) / 3600.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`self.kwh += self.open_kw * (at - self.last_s) / 3600.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CMP_BOUND.ba93ae18.json b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CMP_BOUND.ba93ae18.json
new file mode 100644
index 0000000000..3332bd0c8d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.CMP_BOUND.ba93ae18.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:SweepRun.take_pass CMP_BOUND ba93ae18",
+  "killed_by": "tests/features.py",
+  "old": "        if self.open_kw is not None and at - self.last_s <= SWEEP_GAP_MIN * 60.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if self.open_kw is not None and at - self.last_s < SWEEP_GAP_MIN * 60.0:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.GUARD_OFF.74462097.json b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.GUARD_OFF.300e442b.json
similarity index 52%
rename from tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.GUARD_OFF.74462097.json
rename to tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.GUARD_OFF.300e442b.json
index 85d5388239..19353f082a 100644
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.GUARD_OFF.74462097.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.GUARD_OFF.300e442b.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._begin_step_phase GUARD_OFF 74462097",
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:SweepRun.take_pass GUARD_OFF 300e442b",
   "killed_by": "tests/features.py",
-  "old": "        if self.kind == KIND_PROBE:",
+  "old": "        if rec.origin != ORIGIN_SWEEP:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
 }
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.GUARD_OFF.ba93ae18.json b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.GUARD_OFF.ba93ae18.json
new file mode 100644
index 0000000000..ac7a0af275
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/SweepRun.take_pass.GUARD_OFF.ba93ae18.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:SweepRun.take_pass GUARD_OFF ba93ae18",
+  "killed_by": "tests/features.py",
+  "old": "        if self.open_kw is not None and at - self.last_s <= SWEEP_GAP_MIN * 60.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_level_of.GUARD_OFF.1681b415.json b/tests/mutation_ledger/killed_by/draw_range.py/_level_of.GUARD_OFF.1681b415.json
new file mode 100644
index 0000000000..59016e09b1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_level_of.GUARD_OFF.1681b415.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_level_of GUARD_OFF 1681b415",
+  "killed_by": "tests/features.py",
+  "old": "    if rec.duty != \"space\" or rec.level_kw is None or rec.band_low_kw is None or rec.band_high_kw is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_level_of.RETURN_DEL.80cf4894.json b/tests/mutation_ledger/killed_by/draw_range.py/_level_of.RETURN_DEL.80cf4894.json
new file mode 100644
index 0000000000..7a02b8abde
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_level_of.RETURN_DEL.80cf4894.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_level_of RETURN_DEL 80cf4894",
+  "killed_by": "tests/features.py",
+  "old": "    return rec.level_kw, rec.band_low_kw, rec.band_high_kw, rec.written_c",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.a3fe33ab.json b/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.a3fe33ab.json
new file mode 100644
index 0000000000..741faba440
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.a3fe33ab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_stored_ceiling CMP_BOUND a3fe33ab",
+  "killed_by": "tests/features.py",
+  "old": "        source = entry[2] if len(entry) > 2 else SOURCE_PROBE",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`source = entry[2] if len(entry) >= 2 else SOURCE_PROBE`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.ef224f84.json b/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.e1f70d4f.json
similarity index 55%
rename from tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.ef224f84.json
rename to tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.e1f70d4f.json
index 106bdfb833..9a72b3c72a 100644
--- a/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.ef224f84.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.CMP_BOUND.e1f70d4f.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_stored_ceiling CMP_BOUND ef224f84",
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_stored_ceiling CMP_BOUND e1f70d4f",
   "killed_by": "tests/features.py",
-  "old": "        if np.isfinite(drawn) and np.isfinite(when) and drawn > RUNNING_FLOOR_KW:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if np.isfinite(drawn) and np.isfinite(when) and drawn >= RUNNING_FLOOR_KW:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "        if np.isfinite(drawn) and np.isfinite(when) and drawn > RUNNING_FLOOR_KW and source in (SOURCE_PROBE, SOURCE_SWEEP):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if np.isfinite(drawn) and np.isfinite(when) and drawn >= RUNNING_FLOOR_KW and source in (SOURCE_PROBE, SOURCE_SWEEP):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.GUARD_OFF.ef224f84.json b/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.GUARD_OFF.e1f70d4f.json
similarity index 70%
rename from tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.GUARD_OFF.ef224f84.json
rename to tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.GUARD_OFF.e1f70d4f.json
index b0843d4d29..0577f2bc38 100644
--- a/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.GUARD_OFF.ef224f84.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_stored_ceiling.GUARD_OFF.e1f70d4f.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_stored_ceiling GUARD_OFF ef224f84",
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_stored_ceiling GUARD_OFF e1f70d4f",
   "killed_by": "tests/features.py",
-  "old": "        if np.isfinite(drawn) and np.isfinite(when) and drawn > RUNNING_FLOOR_KW:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "old": "        if np.isfinite(drawn) and np.isfinite(when) and drawn > RUNNING_FLOOR_KW and source in (SOURCE_PROBE, SOURCE_SWEEP):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
 }
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.BOOLOP.3f1b525a.json b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.BOOLOP.3f1b525a.json
new file mode 100644
index 0000000000..f3a6595d41
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.BOOLOP.3f1b525a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_sweep_pass BOOLOP 3f1b525a",
+  "killed_by": "tests/features.py",
+  "old": "    if rec.origin == ORIGIN_SWEEP and (run is None or rec.at.timestamp() - run.last_s > SWEEP_GAP_MIN * 60.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if rec.origin == ORIGIN_SWEEP or (run is None or rec.at.timestamp() - run.last_s > SWEEP_GAP_MIN * 60.0):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.CMP_BOUND.3f1b525a.json b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.CMP_BOUND.3f1b525a.json
new file mode 100644
index 0000000000..3ccff10d2e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.CMP_BOUND.3f1b525a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_sweep_pass CMP_BOUND 3f1b525a",
+  "killed_by": "tests/features.py",
+  "old": "    if rec.origin == ORIGIN_SWEEP and (run is None or rec.at.timestamp() - run.last_s > SWEEP_GAP_MIN * 60.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if rec.origin == ORIGIN_SWEEP and (run is None or rec.at.timestamp() - run.last_s >= SWEEP_GAP_MIN * 60.0):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.GUARD_OFF.3f1b525a.json b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.GUARD_OFF.3f1b525a.json
new file mode 100644
index 0000000000..422174a00a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.GUARD_OFF.3f1b525a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_sweep_pass GUARD_OFF 3f1b525a",
+  "killed_by": "tests/features.py",
+  "old": "    if rec.origin == ORIGIN_SWEEP and (run is None or rec.at.timestamp() - run.last_s > SWEEP_GAP_MIN * 60.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.9fa5c399.json b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.GUARD_OFF.c38e848f.json
similarity index 50%
rename from tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.9fa5c399.json
rename to tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.GUARD_OFF.c38e848f.json
index dceebea0fe..d6ce2bf159 100644
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.9fa5c399.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_pass.GUARD_OFF.c38e848f.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable GUARD_OFF 9fa5c399",
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_sweep_pass GUARD_OFF c38e848f",
   "killed_by": "tests/features.py",
-  "old": "    if learner_samples < cfg.converged_samples:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "old": "    if run is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=10."
 }
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_sweep_row_at.RETURN_DEL.a5a658fa.json b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_row_at.RETURN_DEL.a5a658fa.json
new file mode 100644
index 0000000000..2295949406
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_sweep_row_at.RETURN_DEL.a5a658fa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_sweep_row_at RETURN_DEL a5a658fa",
+  "killed_by": "tests/features.py",
+  "old": "    return row[15] == ORIGIN_SWEEP and row[6] is not None and round(row[6], 3) == round(level_kw, 3)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.GUARD_OFF.d23aa688.json b/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.0a81fe2a.json
similarity index 53%
rename from tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.GUARD_OFF.d23aa688.json
rename to tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.0a81fe2a.json
index f0eb5ba381..7ae9595e05 100644
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.GUARD_OFF.d23aa688.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.0a81fe2a.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._begin_step_phase GUARD_OFF d23aa688",
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold GUARD_OFF 0a81fe2a",
   "killed_by": "tests/features.py",
-  "old": "            if hours is None:",
+  "old": "    if drawn_kw is None:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.8c264f30.json b/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.8c264f30.json
deleted file mode 100644
index d58eecf874..0000000000
--- a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.8c264f30.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold GUARD_OFF 8c264f30",
-  "killed_by": "tests/structure.py",
-  "old": "    if drawn_kw is not None and not (frozen or distorted or defrost) and command is not None and command.written_c <= command.gate_c + GATE_TOLERANCE_K and not planned_draw_runs(dhw, modulation_floor=0.0):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against d5cd003111277faa3f2abd7fbe6c9157d2e48ed7: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/sweep_yield.mean.RETURN_DEL.a475efbe.json b/tests/mutation_ledger/killed_by/draw_range.py/sweep_yield.mean.RETURN_DEL.a475efbe.json
new file mode 100644
index 0000000000..e9a729cbff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/sweep_yield.mean.RETURN_DEL.a475efbe.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:sweep_yield.mean RETURN_DEL a475efbe",
+  "killed_by": "tests/features.py",
+  "old": "            return round(sum(v * n for v, n in cells) / sum(n for _, n in cells), 3) if cells else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_served.RETURN_DEL.416d90ef.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_served.RETURN_DEL.416d90ef.json
deleted file mode 100644
index 199d2a6694..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_served.RETURN_DEL.416d90ef.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_served RETURN_DEL 416d90ef",
-  "killed_by": "tests/structure.py",
-  "old": "    return \"space\" if state_for(coord).frost_holding else _without_block(coord, _share(coord, inp, duty, now), now)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1. Re-keyed by R11-OWNER-FROST-HOLD: `_served` now serves a frost hold as space itself, so its return gained the `\"space\" if state_for(coord).frost_holding else` arm; the same RETURN_DEL re-run on the merged tree took tests/structure.py from rc=0 failed=0 to rc=1 failed=1 (dead_top_level_symbols)."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.4dd771a4.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.4dd771a4.json
deleted file mode 100644
index e46da62d08..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_space_target.RETURN_DEL.4dd771a4.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_space_target RETURN_DEL 4dd771a4",
-  "killed_by": "tests/structure.py",
-  "old": "        return _flow_target(inp, duty, now, boosted=boosted, settle=settle)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/pass_origin.GUARD_OFF.60aea822.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/pass_origin.GUARD_OFF.60aea822.json
deleted file mode 100644
index c7783c9bc3..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/pass_origin.GUARD_OFF.60aea822.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:pass_origin GUARD_OFF 60aea822",
-  "killed_by": "tests/features.py",
-  "old": "    if action.get(\"mode\") == \"system_identification\":",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.CLAMP_DROP.b1d752e0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.CLAMP_DROP.b1d752e0.json
deleted file mode 100644
index b326656505..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._begin_step_phase.CLAMP_DROP.b1d752e0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._begin_step_phase CLAMP_DROP b1d752e0",
-  "killed_by": "tests/features.py",
-  "old": "                max_power_kw * max(cop, 0.1), self.config,",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`max_power_kw * (cop), self.config,`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._end_step.GUARD_OFF.74462097.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._end_step.GUARD_OFF.74462097.json
deleted file mode 100644
index 447f4322b1..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._end_step.GUARD_OFF.74462097.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._end_step GUARD_OFF 74462097",
-  "killed_by": "tests/features.py",
-  "old": "        if self.kind == KIND_PROBE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._finish.GUARD_OFF.74462097.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._finish.GUARD_OFF.74462097.json
deleted file mode 100644
index 16d1e683f1..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._finish.GUARD_OFF.74462097.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._finish GUARD_OFF 74462097",
-  "killed_by": "tests/features.py",
-  "old": "        if self.kind == KIND_PROBE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.BOOLOP.0fa7d482.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.BOOLOP.0fa7d482.json
new file mode 100644
index 0000000000..02fefc3c9d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.BOOLOP.0fa7d482.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.arm BOOLOP 0fa7d482",
+  "killed_by": "tests/harness_headers.py",
+  "old": "        if plant is not None and kind != KIND_FIT:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if plant is not None or kind != KIND_FIT:`) took tests/harness_headers.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.BOOLOP.7aaadeee.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.BOOLOP.7aaadeee.json
deleted file mode 100644
index f78ad480a2..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.BOOLOP.7aaadeee.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.arm BOOLOP 7aaadeee",
-  "killed_by": "tests/features.py",
-  "old": "        if plant is not None and kind == KIND_PROBE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if plant is not None or kind == KIND_PROBE:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=36."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.GUARD_OFF.7aaadeee.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.GUARD_OFF.7aaadeee.json
deleted file mode 100644
index a3e9694763..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.arm.GUARD_OFF.7aaadeee.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.arm GUARD_OFF 7aaadeee",
-  "killed_by": "tests/features.py",
-  "old": "        if plant is not None and kind == KIND_PROBE:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.CMP_BOUND.e36b992b.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.CMP_BOUND.e36b992b.json
deleted file mode 100644
index 86e50ff5fc..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.CMP_BOUND.e36b992b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.conditions_met CMP_BOUND e36b992b",
-  "killed_by": "tests/features.py",
-  "old": "            price_horizon is None or not len(price_horizon) or np.ptp(price_horizon) <= 0.0",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`price_horizon is None or not len(price_horizon) or np.ptp(price_horizon) < 0.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.CMP_BOUND.fa6ac820.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.CMP_BOUND.fa6ac820.json
deleted file mode 100644
index a2e011e24c..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.CMP_BOUND.fa6ac820.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.conditions_met CMP_BOUND fa6ac820",
-  "killed_by": "tests/features.py",
-  "old": "            if price > cutoff:",
-  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if price >= cutoff:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.3e47f3cc.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.3e47f3cc.json
deleted file mode 100644
index 0284421222..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.3e47f3cc.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.conditions_met GUARD_OFF 3e47f3cc",
-  "killed_by": "tests/features.py",
-  "old": "        if price_horizon is not None and len(price_horizon):",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.c355b22d.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.c355b22d.json
deleted file mode 100644
index 93bea9d4db..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.c355b22d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.conditions_met GUARD_OFF c355b22d",
-  "killed_by": "tests/features.py",
-  "old": "        if not in_window:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.fa6ac820.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.fa6ac820.json
deleted file mode 100644
index 7057537f4a..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.GUARD_OFF.fa6ac820.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.conditions_met GUARD_OFF fa6ac820",
-  "killed_by": "tests/features.py",
-  "old": "            if price > cutoff:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.RETURN_DEL.f2ae865e.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.RETURN_DEL.f2ae865e.json
deleted file mode 100644
index 192ab4c172..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.conditions_met.RETURN_DEL.f2ae865e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.conditions_met RETURN_DEL f2ae865e",
-  "killed_by": "tests/typing_ruler.py",
-  "old": "        return True, \"ready\"",
-  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_hour_price_refusal.BOOLOP.df0f5456.json b/tests/mutation_ledger/killed_by/sysid.py/_hour_price_refusal.BOOLOP.df0f5456.json
new file mode 100644
index 0000000000..a3a7543dbc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_hour_price_refusal.BOOLOP.df0f5456.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_hour_price_refusal BOOLOP df0f5456",
+  "killed_by": "tests/harness_headers.py",
+  "old": "    return \"electricity is not cheap enough\" if cutoff is not None and price > cutoff else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return \"electricity is not cheap enough\" if cutoff is not None or price > cutoff else None`) took tests/harness_headers.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_hour_price_refusal.BOOLOP.edc942b1.json b/tests/mutation_ledger/killed_by/sysid.py/_hour_price_refusal.BOOLOP.edc942b1.json
new file mode 100644
index 0000000000..0f2f7c6577
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_hour_price_refusal.BOOLOP.edc942b1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_hour_price_refusal BOOLOP edc942b1",
+  "killed_by": "tests/harness_headers.py",
+  "old": "    if needs_spread and (cutoff is None or np.ptp(price_horizon) <= 0.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if needs_spread or (cutoff is None or np.ptp(price_horizon) <= 0.0):`) took tests/harness_headers.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_in_night.RETURN_DEL.7570054a.json b/tests/mutation_ledger/killed_by/sysid.py/_in_night.RETURN_DEL.7570054a.json
new file mode 100644
index 0000000000..dcec0efd44
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_in_night.RETURN_DEL.7570054a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_in_night RETURN_DEL 7570054a",
+  "killed_by": "tests/harness_headers.py",
+  "old": "    return hour >= cfg.start_hour or hour < cfg.end_hour",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/harness_headers.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_sweep_level.GUARD_OFF.32f9d0d0.json b/tests/mutation_ledger/killed_by/sysid.py/_sweep_level.GUARD_OFF.32f9d0d0.json
new file mode 100644
index 0000000000..042b70012b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_sweep_level.GUARD_OFF.32f9d0d0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_sweep_level GUARD_OFF 32f9d0d0",
+  "killed_by": "tests/harness_headers.py",
+  "old": "    if experiment.kind != KIND_SWEEP:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/harness_headers.py from rc=0 failed=0 to rc=1 failed=12."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.GUARD_OFF.b78ae1ee.json b/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.GUARD_OFF.b78ae1ee.json
deleted file mode 100644
index 951117deed..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/arm_refusal.GUARD_OFF.b78ae1ee.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:arm_refusal GUARD_OFF b78ae1ee",
-  "killed_by": "tests/features.py",
-  "old": "    if arm_from_config(ident, now, config, plant, learner_samples, draw):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.BOOLOP.160147fc.json b/tests/mutation_ledger/killed_by/sysid.py/armable.BOOLOP.160147fc.json
deleted file mode 100644
index c78d487e27..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.BOOLOP.160147fc.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable BOOLOP 160147fc",
-  "killed_by": "tests/features.py",
-  "old": "        (t for t in (probe.ceiling_since(), probe_run and probe_run.timestamp()) if t),",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`(t for t in (probe.ceiling_since(), probe_run or probe_run.timestamp()) if t),`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.BOOLOP.55d7d1a6.json b/tests/mutation_ledger/killed_by/sysid.py/armable.BOOLOP.55d7d1a6.json
deleted file mode 100644
index 8f3cbee382..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.BOOLOP.55d7d1a6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable BOOLOP 55d7d1a6",
-  "killed_by": "tests/features.py",
-  "old": "    if since is not None and (now.timestamp() - since) / 86400.0 < wait:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if since is not None or (now.timestamp() - since) / 86400.0 < wait:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.14a0382a.json b/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.14a0382a.json
deleted file mode 100644
index ed08781022..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.14a0382a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable CMP_BOUND 14a0382a",
-  "killed_by": "tests/features.py",
-  "old": "        if days is None or days >= cfg.min_days_between_runs:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if days is None or days > cfg.min_days_between_runs:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.55d7d1a6.json b/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.55d7d1a6.json
deleted file mode 100644
index d2f2a5dfc6..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.55d7d1a6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable CMP_BOUND 55d7d1a6",
-  "killed_by": "tests/features.py",
-  "old": "    if since is not None and (now.timestamp() - since) / 86400.0 < wait:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if since is not None and (now.timestamp() - since) / 86400.0 <= wait:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.9fa5c399.json b/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.9fa5c399.json
deleted file mode 100644
index 1503571f5a..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.CMP_BOUND.9fa5c399.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable CMP_BOUND 9fa5c399",
-  "killed_by": "tests/features.py",
-  "old": "    if learner_samples < cfg.converged_samples:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if learner_samples <= cfg.converged_samples:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.14a0382a.json b/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.14a0382a.json
deleted file mode 100644
index 7ea77255a5..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.14a0382a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable GUARD_OFF 14a0382a",
-  "killed_by": "tests/features.py",
-  "old": "        if days is None or days >= cfg.min_days_between_runs:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.55d7d1a6.json b/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.55d7d1a6.json
deleted file mode 100644
index 8cf4f87e54..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.GUARD_OFF.55d7d1a6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable GUARD_OFF 55d7d1a6",
-  "killed_by": "tests/features.py",
-  "old": "    if since is not None and (now.timestamp() - since) / 86400.0 < wait:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/armable.RETURN_DEL.af591f59.json b/tests/mutation_ledger/killed_by/sysid.py/armable.RETURN_DEL.af591f59.json
deleted file mode 100644
index 3a03a5c3b0..0000000000
--- a/tests/mutation_ledger/killed_by/sysid.py/armable.RETURN_DEL.af591f59.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/sysid.py:armable RETURN_DEL af591f59",
-  "killed_by": "tests/features.py",
-  "old": "        return None, f\"{why}; the ceiling probe ran {days:.1f} days ago, waiting for the {wait:.0f} day minimum\"",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/survivor_triage/draw_range.py/fold.CMP_BOUND.8c264f30.json b/tests/mutation_ledger/survivor_triage/draw_range.py/fold.CMP_BOUND.8c264f30.json
deleted file mode 100644
index 9ef48a1684..0000000000
--- a/tests/mutation_ledger/survivor_triage/draw_range.py/fold.CMP_BOUND.8c264f30.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold CMP_BOUND 8c264f30",
-  "old": "    if drawn_kw is not None and not (frozen or distorted or defrost) and command is not None and command.written_c <= command.gate_c + GATE_TOLERANCE_K and not planned_draw_runs(dhw, modulation_floor=0.0):",
-  "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --pin-killed` against 52011c69ae04f8a725c82040669b7c158290f834: CMP_BOUND (`if drawn_kw is not None and not (frozen or distorted or defrost) and command is not None and command.written_c < command.gate_c + GATE_TOLERANCE_K and not planned_draw_runs(dhw, modulation_floor=0.0):`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
-  "verdict": "gap"
-}
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 1b96fb36cf..e44617842b 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 17091,
+ "class_excess_loc": 17075,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -12,13 +12,13 @@
  "import_cycle_modules": 0,
  "in_function_copies": 11,
  "max_cc": 44,
- "max_class_loc": 7658,
+ "max_class_loc": 7644,
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21468,
+ "module_excess_loc": 21853,
  "name_kept_members": 38,
- "recorded_at": "b34a7a2386fce8a0d095fdcbfb2768c8f36d2356",
+ "recorded_at": "14c2dbc9fb0451a71100fbf8ee16cf9c4015fdf4",
  "seam_cut_total": 413,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
