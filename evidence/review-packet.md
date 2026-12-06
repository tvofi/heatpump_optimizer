# Review packet #4125
head: 715bda27f17bb882734afdf6248a9a7a1118fb15
base: f6ac703681eb68fc7d03ea01a0b4e97d13dccf40

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: green
CodeQL id=145910617527 success
arch-score / arch-score id=145957645669 success
budget-raise-gate / budget-raise-gate id=145957613516 success
cancel-superseded id=145957612978 success
codeql id=145957613598 skipped
codeql / Analyze (actions) id=145928513331 success
codeql / Analyze (javascript-typescript) id=145928513369 success
codeql / Analyze (python) id=145928513316 success
gate id=145957613284 success
governance id=145957645870 skipped
governance / env-matrix id=145928513365 success
governance / instrument-self-tests id=145928513272 success
governance / policy-docs id=145928513291 success
governance / record id=145928514367 skipped
governance / wave-script id=145928513413 success
hassfest id=145957635231 skipped
hassfest / hassfest id=145928513201 success
kernel-points id=145957613309 skipped
pr-contract id=145957637034 skipped
pr-contract / pr-contract id=145957614279 success
prelude id=145957640167 success
sweep-self id=145957888135 skipped
tests id=145957641645 skipped
tests / arch-instrument id=145934178241 success
tests / briefs id=145928513283 success
tests / browser id=145934178220 success
tests / ci-ratchet id=145954962675 skipped
tests / claims-autofix id=145944397377 skipped
tests / closure-scope id=145928513344 success
tests / closures id=145934178226 success
tests / closures-autofix id=145949039056 skipped
tests / coverage id=145934178258 success
tests / coverage-ratchet id=145954961253 success
tests / fast (3.14, 1/3) id=145934178227 success
tests / fast (3.14, 2/3) id=145934178265 success
tests / fast (3.14, 3/3) id=145934178246 success
tests / graders-head-copy id=145954961259 success
tests / lane-proofs id=145954961221 success
tests / mutation id=145928513325 success
tests / mutation-autofix id=145934168628 skipped
tests / mutation-pins id=145934168045 skipped
tests / nightly-ha id=145934179877 skipped
tests / nightly-status id=145928513302 success
tests / replay id=145934179783 skipped
tests / typing id=145934178204 success
validate id=145957651019 skipped
validate / validate-hacs id=145928513197 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4125's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/mutation_table.py --list <KIND> | grep 'UNPINNED custom_components/heatpump_optimizer/drift.py' | grep -c .
             `tests/mutation_table.py` is in the tree at this head
  ok         python3 tests/mutation_table.py --normalize
             `tests/mutation_table.py` is in the tree at this head
  unverified git status --short
             `git status` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  unverified git diff 3f27f27d60...HEAD -- tests/features.py
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 tests/closure.py select --diff 3f27f27d60
             `tests/closure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head

FIGURES: 9 resolved, 2 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/drift.py/Cusum.release_if_starved.GUARD_OFF.018f1e9d.json b/tests/mutation_ledger/killed_by/drift.py/Cusum.release_if_starved.GUARD_OFF.018f1e9d.json
new file mode 100644
index 0000000000..dcf148d250
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/drift.py/Cusum.release_if_starved.GUARD_OFF.018f1e9d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/drift.py:Cusum.release_if_starved GUARD_OFF 018f1e9d",
+  "killed_by": "tests/features_model.py",
+  "old": "        if not self.tripped:",
+  "reason": "Measured by `tools/audit/seat/mutant_run.py --spec` against 08b333b852: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1, failing 'an untripped detector is never 'released as stale', however long unfed'; the spec's NULL mutant survived, and the same mutant survived tests/features_model.py at base 3f27f27d60, before the check landed."
+}
diff --git a/tests/mutation_ledger/killed_by/drift.py/Cusum.release_if_starved.RETURN_DEL.7d8da489~2.json b/tests/mutation_ledger/killed_by/drift.py/Cusum.release_if_starved.RETURN_DEL.7d8da489~2.json
new file mode 100644
index 0000000000..64fadd2bf3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/drift.py/Cusum.release_if_starved.RETURN_DEL.7d8da489~2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/drift.py:Cusum.release_if_starved RETURN_DEL 7d8da489#2",
+  "killed_by": "tests/features_model.py",
+  "old": "            return False",
+  "reason": "Measured by `tools/audit/seat/mutant_run.py --spec` against 08b333b852: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1, failing 'an unknown feed history is never released on first sight, even at a zero-hour window'; the spec's NULL mutant survived, and the same mutant survived tests/features_model.py at base 3f27f27d60, before the check landed."
+}
diff --git a/tests/mutation_ledger/killed_by/drift.py/Cusum.update.CMP_BOUND.6f85c405.json b/tests/mutation_ledger/killed_by/drift.py/Cusum.update.CMP_BOUND.6f85c405.json
new file mode 100644
index 0000000000..60138d0d8c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/drift.py/Cusum.update.CMP_BOUND.6f85c405.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/drift.py:Cusum.update CMP_BOUND 6f85c405",
+  "killed_by": "tests/features_model.py",
+  "old": "        if self.tripped and self.stat <= release_at:",
+  "reason": "Measured by `tools/audit/seat/mutant_run.py --spec` against 08b333b852: CMP_BOUND (`<=` -> `<`) took tests/features_model.py from rc=0 failed=0 to rc=1, failing 'a statistic decaying exactly onto the release level releases it'; the spec's NULL mutant survived, and the same mutant survived tests/features_model.py at base 3f27f27d60, before the check landed."
+}
diff --git a/tests/mutation_ledger/killed_by/drift.py/Cusum.update.CMP_BOUND.b55cebf2.json b/tests/mutation_ledger/killed_by/drift.py/Cusum.update.CMP_BOUND.b55cebf2.json
new file mode 100644
index 0000000000..21c65bfd86
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/drift.py/Cusum.update.CMP_BOUND.b55cebf2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/drift.py:Cusum.update CMP_BOUND b55cebf2",
+  "killed_by": "tests/features_model.py",
+  "old": "        if not self.tripped and self.stat >= self.threshold:",
+  "reason": "Measured by `tools/audit/seat/mutant_run.py --spec` against 08b333b852: CMP_BOUND (`>=` -> `>`) took tests/features_model.py from rc=0 failed=0 to rc=1, failing 'a statistic landing exactly on the threshold trips the detector'; the spec's NULL mutant survived, and the same mutant survived tests/features_model.py at base 3f27f27d60, before the check landed."
+}
diff --git a/tests/mutation_ledger/killed_by/drift.py/Cusum.update.RETURN_DEL.96c9f042.json b/tests/mutation_ledger/killed_by/drift.py/Cusum.update.RETURN_DEL.96c9f042.json
new file mode 100644
index 0000000000..3e148c271f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/drift.py/Cusum.update.RETURN_DEL.96c9f042.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/drift.py:Cusum.update RETURN_DEL 96c9f042",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        return False",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/drift.py/stored_instant.GUARD_OFF.5a78fc0c.json b/tests/mutation_ledger/killed_by/drift.py/stored_instant.GUARD_OFF.5a78fc0c.json
new file mode 100644
index 0000000000..ae4285e364
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/drift.py/stored_instant.GUARD_OFF.5a78fc0c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/drift.py:stored_instant GUARD_OFF 5a78fc0c",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    elif isinstance(raw, str) and raw.strip():",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`elif False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=6."
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4125.md b/dev/programme/delivery/4125.md
new file mode 100644
index 0000000000..25a8b8a11f
--- /dev/null
+++ b/dev/programme/delivery/4125.md
@@ -0,0 +1 @@
+- [#4125](https://github.com/tvofi/heatpump_optimizer/pull/4125) — **open**, R11-MUTPIN-drift: pin the unpinned mutation sites in drift.py (R11-MUTPIN-drift)
diff --git a/tests/features_model.py b/tests/features_model.py
index 6f975084b2..423afb8b1d 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -20,7 +20,7 @@ import io
 import sys
 import tokenize
 from dataclasses import astuple, replace
-from datetime import timedelta
+from datetime import UTC, datetime, timedelta
 from pathlib import Path
 from types import SimpleNamespace
 from unittest import mock
@@ -42,6 +42,7 @@ from heatpump_optimizer.dhw_learning import DhwProfileLearner as _TrLearner
 from heatpump_optimizer import sensor as _cm_sensor
 from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
 from heatpump_optimizer.coordinator import _publish_params as _cm_publish, _watch_lift as _cm_watch_lift
+from heatpump_optimizer.drift import Cusum
 from homeassistant.helpers import storage as _cm_storage
 from homeassistant.util import dt as _tr_dt
 from heatpump_optimizer.thermal_model import ThermalModel as _CmTM, ThermalParameters as _CmTP, ThermalState
@@ -393,6 +394,38 @@ R.check("a baseline key reads as its bucket and curve, writes back as itself, an
         and (_cm_law.lift_curve(None), _cm_law.lift_curve(_cm_model().params.cop_map)) == ("lift", "maplift"),
         f"{[_cm_law.baseline_bucket(k) for k in _CM_KEYS]} {_cm_unknown}")
 
+R.section("the CUSUM latch edges and its starvation release (R11-MUTPIN-drift)")
+
+_CU_T = datetime(2026, 1, 15, 7, 0, tzinfo=UTC)
+# Both latch edges are inclusive. Dyadic inputs make each total exact:
+# 1.75 - 0.25 lands ON the 1.5 trip line, then 1.5 - 0.875 - 0.25 lands ON
+# the default release line 1.5 / 4 = 0.375.
+_cu_edge = Cusum(threshold=1.5, drift=0.25, side=-1)
+_cu_trip = _cu_edge.update(_CU_T, -1.75)
+R.check("a statistic landing exactly on the threshold trips the detector",
+        _cu_trip and _cu_edge.tripped and _cu_edge.stat == 1.5,
+        f"stat {_cu_edge.stat!r}; the trip line is `stat >= threshold`")
+_cu_rel = _cu_edge.update(_CU_T + timedelta(minutes=30), 0.875)
+R.check("a statistic decaying exactly onto the release level releases it",
+        _cu_rel and not _cu_edge.tripped and _cu_edge.stat == 0.375,
+        f"stat {_cu_edge.stat!r}; the release line is `stat <= threshold / 4`")
+
+_cu_quiet = Cusum(threshold=1.2, drift=0.08, side=-1)
+_cu_quiet.update(_CU_T, -0.4)
+_cu_quiet_evidence = list(_cu_quiet.evidence)
+R.check("an untripped detector is never 'released as stale', however long unfed",
+        not _cu_quiet.release_if_starved(_CU_T + timedelta(hours=10), 6.0)
+        and not _cu_quiet.tripped and _cu_quiet.stat > 0.0
+        and _cu_quiet.evidence == _cu_quiet_evidence,
+        "starvation releases a latch; a quiet detector keeps its statistic")
+
+_cu_blind = Cusum(threshold=1.2, drift=0.08, side=-1)
+_cu_blind.load({"stat": 2.0, "tripped": True})  # a pre-cap payload, no last_fed
+R.check("an unknown feed history is never released on first sight, even at a zero-hour window",
+        not _cu_blind.release_if_starved(_CU_T, 0.0)
+        and _cu_blind.tripped and _cu_blind.last_fed == _CU_T,
+        "the clock starts now; releasing needs an observed gap")
+
 R.section("every tank loses standing heat to the room it stands in (R11-D12-tank-ambient)")
 
 # One option, ``tank_room_temperature``, names the air around every storage
diff --git a/tests/mutation_ledger/killed_by/drift.py/Cusum.release_if_starved.GUARD_OFF.018f1e9d.json b/tests/mutation_ledger/killed_by/drift.py/Cusum.release_if_starved.GUARD_OFF.018f1e9d.json
new file mode 100644
index 0000000000..dcf148d250
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/drift.py/Cusum.release_if_starved.GUARD_OFF.018f1e9d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/drift.py:Cusum.release_if_starved GUARD_OFF 018f1e9d",
+  "killed_by": "tests/features_model.py",
+  "old": "        if not self.tripped:",
+  "reason": "Measured by `tools/audit/seat/mutant_run.py --spec` against 08b333b852: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1, failing 'an untripped detector is never 'released as stale', however long unfed'; the spec's NULL mutant survived, and the same mutant survived tests/features_model.py at base 3f27f27d60, before the check landed."
+}
diff --git a/tests/mutation_ledger/killed_by/drift.py/Cusum.release_if_starved.RETURN_DEL.7d8da489~2.json b/tests/mutation_ledger/killed_by/drift.py/Cusum.release_if_starved.RETURN_DEL.7d8da489~2.json
new file mode 100644
index 0000000000..64fadd2bf3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/drift.py/Cusum.release_if_starved.RETURN_DEL.7d8da489~2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/drift.py:Cusum.release_if_starved RETURN_DEL 7d8da489#2",
+  "killed_by": "tests/features_model.py",
+  "old": "            return False",
+  "reason": "Measured by `tools/audit/seat/mutant_run.py --spec` against 08b333b852: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1, failing 'an unknown feed history is never released on first sight, even at a zero-hour window'; the spec's NULL mutant survived, and the same mutant survived tests/features_model.py at base 3f27f27d60, before the check landed."
+}
diff --git a/tests/mutation_ledger/killed_by/drift.py/Cusum.update.CMP_BOUND.6f85c405.json b/tests/mutation_ledger/killed_by/drift.py/Cusum.update.CMP_BOUND.6f85c405.json
new file mode 100644
index 0000000000..60138d0d8c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/drift.py/Cusum.update.CMP_BOUND.6f85c405.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/drift.py:Cusum.update CMP_BOUND 6f85c405",
+  "killed_by": "tests/features_model.py",
+  "old": "        if self.tripped and self.stat <= release_at:",
+  "reason": "Measured by `tools/audit/seat/mutant_run.py --spec` against 08b333b852: CMP_BOUND (`<=` -> `<`) took tests/features_model.py from rc=0 failed=0 to rc=1, failing 'a statistic decaying exactly onto the release level releases it'; the spec's NULL mutant survived, and the same mutant survived tests/features_model.py at base 3f27f27d60, before the check landed."
+}
diff --git a/tests/mutation_ledger/killed_by/drift.py/Cusum.update.CMP_BOUND.b55cebf2.json b/tests/mutation_ledger/killed_by/drift.py/Cusum.update.CMP_BOUND.b55cebf2.json
new file mode 100644
index 0000000000..21c65bfd86
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/drift.py/Cusum.update.CMP_BOUND.b55cebf2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/drift.py:Cusum.update CMP_BOUND b55cebf2",
+  "killed_by": "tests/features_model.py",
+  "old": "        if not self.tripped and self.stat >= self.threshold:",
+  "reason": "Measured by `tools/audit/seat/mutant_run.py --spec` against 08b333b852: CMP_BOUND (`>=` -> `>`) took tests/features_model.py from rc=0 failed=0 to rc=1, failing 'a statistic landing exactly on the threshold trips the detector'; the spec's NULL mutant survived, and the same mutant survived tests/features_model.py at base 3f27f27d60, before the check landed."
+}
diff --git a/tests/mutation_ledger/killed_by/drift.py/Cusum.update.RETURN_DEL.96c9f042.json b/tests/mutation_ledger/killed_by/drift.py/Cusum.update.RETURN_DEL.96c9f042.json
new file mode 100644
index 0000000000..3e148c271f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/drift.py/Cusum.update.RETURN_DEL.96c9f042.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/drift.py:Cusum.update RETURN_DEL 96c9f042",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        return False",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/drift.py/stored_instant.GUARD_OFF.5a78fc0c.json b/tests/mutation_ledger/killed_by/drift.py/stored_instant.GUARD_OFF.5a78fc0c.json
new file mode 100644
index 0000000000..ae4285e364
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/drift.py/stored_instant.GUARD_OFF.5a78fc0c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/drift.py:stored_instant GUARD_OFF 5a78fc0c",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    elif isinstance(raw, str) and raw.strip():",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`elif False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=6."
+}

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
