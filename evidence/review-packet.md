# Review packet #3978
head: 27ecd8d1e73518ba72062569b859ebb45068cf15
base: d507c2ac6ab3f5588e6c87d43283ced73c1374e2

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=142503826655 success
arch-score / arch-score id=142503703323 success
arm id=142503233145 skipped
budget-raise-gate / budget-raise-gate id=142503703447 success
cancel-superseded id=142503245052 success
codeql id=142503706139 skipped
codeql / Analyze (actions) id=142503684394 success
codeql / Analyze (javascript-typescript) id=142503684026 success
codeql / Analyze (python) id=142503684058 success
gate id=142504826526 failure
governance id=142503706539 skipped
governance / env-matrix id=142503684093 success
governance / instrument-self-tests id=142503683994 success
governance / policy-docs id=142503683927 success
governance / record id=142503687231 skipped
governance / wave-script id=142503683991 success
hassfest id=142503706854 skipped
hassfest / hassfest id=142503683866 success
kernel-points id=142503707035 skipped
pr-contract id=142504828450 skipped
prelude id=142503244961 success
sweep-self id=142505374703 skipped
tests id=142503705720 skipped
tests / arch-instrument id=142504307790 success
tests / briefs id=142503684170 success
tests / browser id=142504307759 success
tests / claims-autofix id=142510270060 skipped
tests / closure-scope id=142503684061 success
tests / closures id=142504307979 in_progress
tests / coverage id=142504307830 in_progress
tests / fast (3.14, 1/4) id=142504307872 success
tests / fast (3.14, 2/4) id=142504307983 success
tests / fast (3.14, 3/4) id=142504307900 success
tests / fast (3.14, 4/4) id=142504307865 success
tests / mutation id=142503684158 success
tests / mutation-autofix id=142504287665 skipped
tests / mutation-pins id=142504286518 skipped
tests / nightly-ha id=142504310263 skipped
tests / nightly-status id=142503684293 success
tests / replay id=142504310574 skipped
tests / typing id=142504307802 success
validate id=142503706846 skipped
validate / validate-hacs id=142503683849 success

## Refusals
none

## Advisories
required-wait: required context `gate` reads concluded failure at 27ecd8d1e73518ba72062569b859ebb45068cf15 in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
NOTE body item 32848890: dismissed:the six stay in this group's own roster `findings` (R11-D3-PINS-sysid in `dev/programme/rosters/wave-r11-groups.json` on handoff/audit-r11-roster 576124696c), whose brief already derives them after R11-SEAM-learners lands, so no other stage receives them
NOTE body item 863f6722: dismissed:the anchor rule is the ledger's deliberate refusal to pin a survivor with its killed twin, and one site costs one unpinned count
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
unverified python3 -I $EXPORT/dev/audit/rounds/round11/PLAN/d3_fnstate.py $EXPORT/dev/audit/rounds/round11/PLAN/D3-FOLD.json da9dee363da26fbce2711517275e13be426ffbda --group R11-D3-PINS-sysid --ids
             the path `$EXPORT/dev/audit/rounds/round11/PLAN/d3_fnstate.py` is a template or an expansion, not a literal
  unverified git archive e8aefbb452
             `git archive` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         bash dev/audit/rounds/round11/D3/pins-sysid/run.sh
             `dev/audit/rounds/round11/D3/pins-sysid/run.sh` is in the tree at this head
  ok         D=$(mktemp -d); python3 tests/closure.py select --diff da9dee363da26fbce2711517275e13be426ffbda --workdir "$D"
             `tests/closure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head
  ok         tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head

FIGURES: 7 resolved, 2 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/sysid.py/@module.CONST.745545cd.json b/tests/mutation_ledger/killed_by/sysid.py/@module.CONST.745545cd.json
new file mode 100644
index 0000000000..c4139c6e52
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/@module.CONST.745545cd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:<module> CONST 745545cd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "FAST_MODE_SETTLE_TAUS = 3.0",
+  "reason": "Recorded by `mutation_table.py --anchor`: CONST (`FAST_MODE_SETTLE_TAUS = 6.0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.1dc96d9b.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.1dc96d9b.json
new file mode 100644
index 0000000000..15450e1f4c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.1dc96d9b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._size_step_power GUARD_OFF 1dc96d9b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    if fits(q, bound):",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.CLAMP_DROP.016f09c9.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.CLAMP_DROP.016f09c9.json
new file mode 100644
index 0000000000..7c06486ccd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.CLAMP_DROP.016f09c9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._slab_outcome CLAMP_DROP 016f09c9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        gains_kw = float(np.clip(gains_kw, 0.0, 2.0))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`gains_kw = float((gains_kw))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.GUARD_OFF.0e512205.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.GUARD_OFF.0e512205.json
new file mode 100644
index 0000000000..7bbc98aa9f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.GUARD_OFF.0e512205.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._slab_outcome GUARD_OFF 0e512205",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if refusal is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.628390f0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.628390f0.json
new file mode 100644
index 0000000000..d182515bcc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.628390f0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._unadoptable CMP_BOUND 628390f0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if hw <= UA_ADOPTION_HALFWIDTH_BAR:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if hw < UA_ADOPTION_HALFWIDTH_BAR:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.9330e956.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.9330e956.json
new file mode 100644
index 0000000000..7bf1f88299
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.9330e956.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._unadoptable CMP_BOUND 9330e956",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            or self._baseline_temp is None or not 1e-3 < dt <= 2.0",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`or self._baseline_temp is None or not 1e-3 < dt < 2.0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.7c0715b8.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.7c0715b8.json
new file mode 100644
index 0000000000..e8417e096e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.7c0715b8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CLAMP_DROP 7c0715b8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        prior_sd = 0.5 / max(self.config.thermal_mass_prior, 0.1)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`prior_sd = 0.5 / (self.config.thermal_mass_prior)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.bea40588.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.bea40588.json
new file mode 100644
index 0000000000..5183548452
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.bea40588.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CLAMP_DROP bea40588",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        k_hat = max(float(pass1[0]), 0.0)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`k_hat = (float(pass1[0]))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.e8d1b88d.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.e8d1b88d.json
new file mode 100644
index 0000000000..f63cbd8f33
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.e8d1b88d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CLAMP_DROP e8d1b88d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            gains_kw = float(np.clip(gains_kw, 0.0, 2.0))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`gains_kw = float((gains_kw))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.1c5445b4.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.1c5445b4.json
new file mode 100644
index 0000000000..18a44faf53
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.1c5445b4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 1c5445b4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (0.1 < tau <= 200.0) or not (0.01 <= ua <= 5.0):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.20f2f43d.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.20f2f43d.json
new file mode 100644
index 0000000000..4f8b9eb3e1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.20f2f43d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 20f2f43d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if rank < 2:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if rank <= 2:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.3e0642e4.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.3e0642e4.json
new file mode 100644
index 0000000000..6c1922ae1c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.3e0642e4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 3e0642e4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(rows) < 5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(rows) <= 5:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.7025e9c1.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.7025e9c1.json
new file mode 100644
index 0000000000..77396dd379
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.7025e9c1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 7025e9c1",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if abs(den) > 1e-6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if abs(den) >= 1e-6:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.8acc76b0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.8acc76b0.json
new file mode 100644
index 0000000000..2674813249
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.8acc76b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 8acc76b0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(usable) < 6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(usable) <= 6:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.9b28838f.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.9b28838f.json
new file mode 100644
index 0000000000..41e948d56b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.9b28838f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 9b28838f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            and abs(drift_c_per_h) < self.config.sensor_drift_prior_c_per_h",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`and abs(drift_c_per_h) <= self.config.sensor_drift_prior_c_per_h`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.d2773033.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.d2773033.json
new file mode 100644
index 0000000000..fe3c71ea9f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.d2773033.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND d2773033",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if dt_h <= 1e-3 or dt_h > 2.0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if dt_h < 1e-3 or dt_h > 2.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.dbfdf84b.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.dbfdf84b.json
new file mode 100644
index 0000000000..37d755b971
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.dbfdf84b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND dbfdf84b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if not (-0.5 <= gains_kw <= 2.0):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (-0.5 < gains_kw <= 2.0):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e0931a59.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e0931a59.json
new file mode 100644
index 0000000000..259f1b724d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e0931a59.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND e0931a59",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if drift_c_per_h is not None and a.shape[1] >= 4:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if drift_c_per_h is not None and a.shape[1] > 4:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e99b2bc2.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e99b2bc2.json
new file mode 100644
index 0000000000..f5b02fd177
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e99b2bc2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND e99b2bc2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(d2_all) >= 3:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(d2_all) > 3:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.20f2f43d.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.20f2f43d.json
new file mode 100644
index 0000000000..5a33fb06de
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.20f2f43d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF 20f2f43d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if rank < 2:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.3e0642e4.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.3e0642e4.json
new file mode 100644
index 0000000000..7188f4bf8a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.3e0642e4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF 3e0642e4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(rows) < 5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.8ea824b2.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.8ea824b2.json
new file mode 100644
index 0000000000..0b1412a5df
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.8ea824b2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF 8ea824b2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if h_prev <= 1e-6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.9304334f.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.9304334f.json
new file mode 100644
index 0000000000..c70931a285
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.9304334f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF 9304334f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if drift_c_per_h is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.6ca2df8a.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.6ca2df8a.json
new file mode 100644
index 0000000000..4a04e0957e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.6ca2df8a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CLAMP_DROP 6ca2df8a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    np.log(max(ua0, 1e-3)),",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`np.log((ua0)),`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.73b72613.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.73b72613.json
new file mode 100644
index 0000000000..96f30081a0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.73b72613.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CLAMP_DROP 73b72613",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    np.log(max(cr0 * mult, 1e-2)),",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`np.log((cr0 * mult)),`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.21c9402c.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.21c9402c.json
new file mode 100644
index 0000000000..3075e8e222
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.21c9402c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CMP_BOUND 21c9402c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if cost < best_cost:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if cost <= best_cost:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.8acc76b0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.8acc76b0.json
new file mode 100644
index 0000000000..2532097d3b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.8acc76b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CMP_BOUND 8acc76b0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(usable) < 6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(usable) <= 6:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.d0694ab6.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.d0694ab6.json
new file mode 100644
index 0000000000..cb39c7ac06
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.d0694ab6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CMP_BOUND d0694ab6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if bool(np.any((dts <= 1e-3) | (dts > 2.0))):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if bool(np.any((dts < 1e-3) | (dts > 2.0))):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.GUARD_OFF.8acc76b0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.GUARD_OFF.8acc76b0.json
new file mode 100644
index 0000000000..a913de8e2f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.GUARD_OFF.8acc76b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab GUARD_OFF 8acc76b0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(usable) < 6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.BOOLOP.32465940.json b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.BOOLOP.32465940.json
new file mode 100644
index 0000000000..633024561f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.BOOLOP.32465940.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_lm_solve BOOLOP 32465940",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if np.isfinite(next_cost) and next_cost < cost:",
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`if np.isfinite(next_cost) or next_cost < cost:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CLAMP_DROP.32da5ad4.json b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CLAMP_DROP.32da5ad4.json
new file mode 100644
index 0000000000..22bf90ff93
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CLAMP_DROP.32da5ad4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_lm_solve CLAMP_DROP 32da5ad4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    np.clip(candidate[clip[0]], clip[1], clip[2])",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`(candidate[clip[0]])`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.cd9b1eb9.json b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.cd9b1eb9.json
new file mode 100644
index 0000000000..d5c5a616cf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.cd9b1eb9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_lm_solve CMP_BOUND cd9b1eb9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if x.size >= 3:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if x.size > 3:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.501fd0e7.json b/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.501fd0e7.json
new file mode 100644
index 0000000000..8388e3ed0f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.501fd0e7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_one_state_ua_halfwidth CMP_BOUND 501fd0e7",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if solution.shape[0] >= 4:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if solution.shape[0] > 4:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.501fd0e7.json b/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.501fd0e7.json
new file mode 100644
index 0000000000..dd02042c75
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.501fd0e7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_one_state_ua_halfwidth GUARD_OFF 501fd0e7",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if solution.shape[0] >= 4:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.ae78329c.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.ae78329c.json
new file mode 100644
index 0000000000..df3c143e9e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.ae78329c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_refusal CMP_BOUND ae78329c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (0.1 < tau <= 200.0) or not (0.01 <= ua <= 5.0):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.GUARD_OFF.ae78329c.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.GUARD_OFF.ae78329c.json
new file mode 100644
index 0000000000..ed7eff9de9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.GUARD_OFF.ae78329c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_refusal GUARD_OFF ae78329c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_series.CMP_BOUND.9cd2a896.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_series.CMP_BOUND.9cd2a896.json
new file mode 100644
index 0000000000..cf644b7c5b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_slab_series.CMP_BOUND.9cd2a896.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_series CMP_BOUND 9cd2a896",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if len(dts) < 5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(dts) <= 5:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_valve_regulates.CMP_BOUND.5aed2efd.json b/tests/mutation_ledger/killed_by/sysid.py/_valve_regulates.CMP_BOUND.5aed2efd.json
new file mode 100644
index 0000000000..77c702624c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_valve_regulates.CMP_BOUND.5aed2efd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_valve_regulates CMP_BOUND 5aed2efd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return _held_state(model, observed, outdoor).buffer_tank_temperature >= flow - 0.01",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`return _held_state(model, observed, outdoor).buffer_tank_temperature > flow - 0.01`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/adoption_decision.CMP_BOUND.1b70e91e.json b/tests/mutation_ledger/killed_by/sysid.py/adoption_decision.CMP_BOUND.1b70e91e.json
new file mode 100644
index 0000000000..05c1be348c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/adoption_decision.CMP_BOUND.1b70e91e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:adoption_decision CMP_BOUND 1b70e91e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not base_u > 1e-6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not base_u >= 1e-6:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_identifiability.CMP_BOUND.72abb7dd.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_identifiability.CMP_BOUND.72abb7dd.json
new file mode 100644
index 0000000000..30ca1aa6de
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_identifiability.CMP_BOUND.72abb7dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_identifiability CMP_BOUND 72abb7dd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (c_r > 1e-9 and c_s > 1e-9 and k_s >= 1e-9):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CLAMP_DROP.b592c18f.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CLAMP_DROP.b592c18f.json
new file mode 100644
index 0000000000..7ae0399952
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CLAMP_DROP.b592c18f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_one_state_identifiability CLAMP_DROP b592c18f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    settle_band = min(config.settle_hours, config.step_hours, config.relax_hours)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`settle_band = (config.settle_hours)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.bf407db9.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.bf407db9.json
new file mode 100644
index 0000000000..4b4483b8a5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.bf407db9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_one_state_identifiability CMP_BOUND bf407db9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if FAST_MODE_SETTLE_TAUS * tau_fast <= settle_band:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if FAST_MODE_SETTLE_TAUS * tau_fast < settle_band:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.f4619cef.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.f4619cef.json
new file mode 100644
index 0000000000..b5ce213865
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.f4619cef.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_one_state_identifiability CMP_BOUND f4619cef",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band >= 1e-9:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_tau_fast.CMP_BOUND.72abb7dd.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_tau_fast.CMP_BOUND.72abb7dd.json
new file mode 100644
index 0000000000..988f15c4e6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_tau_fast.CMP_BOUND.72abb7dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_tau_fast CMP_BOUND 72abb7dd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (c_r > 1e-9 and c_s > 1e-9 and k_s >= 1e-9):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/config/scopes.json b/dev/audit/config/scopes.json
index d0ffc4d717..fa76912b98 100644
--- a/dev/audit/config/scopes.json
+++ b/dev/audit/config/scopes.json
@@ -438,7 +438,7 @@
    "s8": [
     {
      "files": [
-      "tests/{a,b,c,d,fi,fr,g}*",
+      "tests/{a,b,c,d,fi,fr}*",
       "tests/features_*",
       "tools/policy/**"
      ],
@@ -466,7 +466,8 @@
      "files": [
       ".claude/hooks/*.sh",
       ".claude/workflows/*.js",
-      "dev/audit/harnesses/**"
+      "dev/audit/harnesses/**",
+      "tests/g*"
      ],
      "steps": [
       "M1",
diff --git a/dev/audit/rounds/round11/D3/pins-sysid/guard_pins.json b/dev/audit/rounds/round11/D3/pins-sysid/guard_pins.json
new file mode 100644
index 0000000000..08de2c65c5
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-sysid/guard_pins.json
@@ -0,0 +1,374 @@
+[
+ {
+  "name": "4a189db92053760e",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if refusal is not None:\n            return refusal\n",
+  "new": "        if False:\n            return refusal\n"
+ },
+ {
+  "name": "b4f7503c6959449d",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if solution.shape[0] >= 4:\n        cov_s = np.linalg.inv(gram)\n",
+  "new": "    if solution.shape[0] > 4:\n        cov_s = np.linalg.inv(gram)\n"
+ },
+ {
+  "name": "f6016f6adb9683a8",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if solution.shape[0] >= 4:\n        cov_s = np.linalg.inv(gram)\n",
+  "new": "    if False:\n        cov_s = np.linalg.inv(gram)\n"
+ },
+ {
+  "name": "80cb9a8152f72e57",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            return refusal\n        gains_kw = float(np.clip(gains_kw, 0.0, 2.0))\n",
+  "new": "            return refusal\n        gains_kw = float((gains_kw))\n"
+ },
+ {
+  "name": "0d5a6ef5041b90f9",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "                    if fits(q, bound):\n",
+  "new": "                    if False:\n"
+ },
+ {
+  "name": "88732fcb7c604858",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "FAST_MODE_SETTLE_TAUS = 3.0\n",
+  "new": "FAST_MODE_SETTLE_TAUS = 6.0\n"
+ },
+ {
+  "name": "559484953b5cdd5d",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n        return 0.0\n",
+  "new": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s >= 1e-9):\n        return 0.0\n"
+ },
+ {
+  "name": "cb38833c854f6257",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n        return 0.0\n",
+  "new": "    if not (c_r >= 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n        return 0.0\n"
+ },
+ {
+  "name": "fa6fdd76e6fa619d",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n        return 0.0\n",
+  "new": "    if not (c_r > 1e-9 and c_s >= 1e-9 and k_s > 1e-9):\n        return 0.0\n"
+ },
+ {
+  "name": "c1ce480d20083d83",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "    tau = (room_cap + slab_mass) / ua\n    if False:\n"
+ },
+ {
+  "name": "6f546669421ba07b",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    settle_band = min(config.settle_hours, config.step_hours, config.relax_hours)\n",
+  "new": "    settle_band = (config.settle_hours)\n"
+ },
+ {
+  "name": "d8e588be2e0aba89",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 < tau <= 200.0) or not (0.01 <= ua <= 5.0):\n"
+ },
+ {
+  "name": "e7edbe5bae5e180a",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau <= 200.0) or not (0.01 < ua <= 5.0):\n"
+ },
+ {
+  "name": "a1ba3ad7c4c53dd5",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if len(dts) < 5:\n",
+  "new": "    if len(dts) <= 5:\n"
+ },
+ {
+  "name": "56294c2224449394",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    return _held_state(model, observed, outdoor).buffer_tank_temperature >= flow - 0.01\n",
+  "new": "    return _held_state(model, observed, outdoor).buffer_tank_temperature > flow - 0.01\n"
+ },
+ {
+  "name": "6c7eefdfaf64ea5a",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not base_u > 1e-6:\n",
+  "new": "    if not base_u >= 1e-6:\n"
+ },
+ {
+  "name": "a6c42cff101ffc65",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    k_s = float(params.slab_heat_transfer)\n    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n",
+  "new": "    k_s = float(params.slab_heat_transfer)\n    if not (c_r > 1e-9 and c_s > 1e-9 and k_s >= 1e-9):\n"
+ },
+ {
+  "name": "7c25d8795fa2d46c",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:\n",
+  "new": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band >= 1e-9:\n"
+ },
+ {
+  "name": "907d16324ff11dda",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:\n",
+  "new": "    if not (c_r >= 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:\n"
+ },
+ {
+  "name": "990cdd83373504ad",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:\n",
+  "new": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s >= 1e-9) or not settle_band > 1e-9:\n"
+ },
+ {
+  "name": "d0f2d18b2b49232c",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:\n",
+  "new": "    if not (c_r > 1e-9 and c_s >= 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:\n"
+ },
+ {
+  "name": "4467ecd198f47483",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    if FAST_MODE_SETTLE_TAUS * tau_fast <= settle_band:\n",
+  "new": "    if FAST_MODE_SETTLE_TAUS * tau_fast < settle_band:\n"
+ },
+ {
+  "name": "822c0c6477ed703e",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            or self._baseline_temp is None or not 1e-3 < dt <= 2.0\n",
+  "new": "            or self._baseline_temp is None or not 1e-3 <= dt <= 2.0\n"
+ },
+ {
+  "name": "adc459d2db521041",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            or self._baseline_temp is None or not 1e-3 < dt <= 2.0\n",
+  "new": "            or self._baseline_temp is None or not 1e-3 < dt < 2.0\n"
+ },
+ {
+  "name": "a23ed12204379870",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if hw <= UA_ADOPTION_HALFWIDTH_BAR:\n",
+  "new": "        if hw < UA_ADOPTION_HALFWIDTH_BAR:\n"
+ },
+ {
+  "name": "95090bc58c6535b2",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        \"\"\"\n        usable = self._usable_samples()\n        if len(usable) < 6:\n",
+  "new": "        \"\"\"\n        usable = self._usable_samples()\n        if len(usable) <= 6:\n"
+ },
+ {
+  "name": "505422349a01c3ff",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if dt_h <= 1e-3 or dt_h > 2.0:\n",
+  "new": "            if dt_h < 1e-3 or dt_h > 2.0:\n"
+ },
+ {
+  "name": "7dbbb95252ced538",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if dt_h <= 1e-3 or dt_h > 2.0:\n",
+  "new": "            if dt_h <= 1e-3 or dt_h >= 2.0:\n"
+ },
+ {
+  "name": "aa6d264aa0411bcd",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if len(rows) < 5:\n",
+  "new": "        if len(rows) <= 5:\n"
+ },
+ {
+  "name": "b8d5ec03e8eba5c7",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if len(rows) < 5:\n",
+  "new": "        if False:\n"
+ },
+ {
+  "name": "756f3bebd6a42efc",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        prior_sd = 0.5 / max(self.config.thermal_mass_prior, 0.1)\n",
+  "new": "        prior_sd = 0.5 / (self.config.thermal_mass_prior)\n"
+ },
+ {
+  "name": "84372c0eb1502d14",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        k_hat = max(float(pass1[0]), 0.0)\n",
+  "new": "        k_hat = (float(pass1[0]))\n"
+ },
+ {
+  "name": "20f72103eda78713",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "                if h_prev <= 1e-6:\n",
+  "new": "                if False:\n"
+ },
+ {
+  "name": "4eeb366191982f92",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if len(d2_all) >= 3:\n",
+  "new": "        if len(d2_all) > 3:\n"
+ },
+ {
+  "name": "44bb0ce0b258242c",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if sigma2 > 0.0 and sigma2 > x1_spread2 / 9.0:\n",
+  "new": "        if sigma2 > 0.0 and sigma2 >= x1_spread2 / 9.0:\n"
+ },
+ {
+  "name": "10665a84dc064489",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if rank < 2:\n",
+  "new": "            if False:\n"
+ },
+ {
+  "name": "d7421c10ed63c281",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if rank < 2:\n",
+  "new": "            if rank <= 2:\n"
+ },
+ {
+  "name": "501a5e7cda702183",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if drift_c_per_h is not None:\n",
+  "new": "            if False:\n"
+ },
+ {
+  "name": "20cde1046cbd5681",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if not (-0.5 <= gains_kw <= 2.0):\n",
+  "new": "            if not (-0.5 <= gains_kw < 2.0):\n"
+ },
+ {
+  "name": "6cfdb101dc87a6ea",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if not (-0.5 <= gains_kw <= 2.0):\n",
+  "new": "            if not (-0.5 < gains_kw <= 2.0):\n"
+ },
+ {
+  "name": "d203230963349f60",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            gains_kw = float(np.clip(gains_kw, 0.0, 2.0))\n",
+  "new": "            gains_kw = float((gains_kw))\n"
+ },
+ {
+  "name": "5654f855fcc27724",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if drift_c_per_h is not None and a.shape[1] >= 4:\n",
+  "new": "        if drift_c_per_h is not None and a.shape[1] > 4:\n"
+ },
+ {
+  "name": "4593852cf3862b3c",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "        if not (0.1 < tau <= 200.0) or not (0.01 <= ua <= 5.0):\n"
+ },
+ {
+  "name": "784e362919d88a92",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "        if not (0.1 <= tau <= 200.0) or not (0.01 <= ua < 5.0):\n"
+ },
+ {
+  "name": "a5b06d898bf0ba03",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            and abs(drift_c_per_h) < self.config.sensor_drift_prior_c_per_h\n",
+  "new": "            and abs(drift_c_per_h) <= self.config.sensor_drift_prior_c_per_h\n"
+ },
+ {
+  "name": "c51115b0104a8bf5",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "                if abs(den) > 1e-6:\n",
+  "new": "                if abs(den) >= 1e-6:\n"
+ },
+ {
+  "name": "5104733df3085998",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if x.size >= 3:\n",
+  "new": "            if x.size > 3:\n"
+ },
+ {
+  "name": "440c0a6d5ee72d19",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            return self.identify()\n        usable = self._usable_samples()\n        if len(usable) < 6:\n            return SysIdResult(completed=False, reason=\"not enough samples\")\n",
+  "new": "            return self.identify()\n        usable = self._usable_samples()\n        if len(usable) <= 6:\n            return SysIdResult(completed=False, reason=\"not enough samples\")\n"
+ },
+ {
+  "name": "809e8d14f04e1127",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            return self.identify()\n        usable = self._usable_samples()\n        if len(usable) < 6:\n            return SysIdResult(completed=False, reason=\"not enough samples\")\n",
+  "new": "            return self.identify()\n        usable = self._usable_samples()\n        if False:\n            return SysIdResult(completed=False, reason=\"not enough samples\")\n"
+ },
+ {
+  "name": "0137ee1f014fb759",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if bool(np.any((dts <= 1e-3) | (dts > 2.0))):\n",
+  "new": "        if bool(np.any((dts < 1e-3) | (dts > 2.0))):\n"
+ },
+ {
+  "name": "24aa39e8c4c6d26a",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if bool(np.any((dts <= 1e-3) | (dts > 2.0))):\n",
+  "new": "        if bool(np.any((dts <= 1e-3) | (dts >= 2.0))):\n"
+ },
+ {
+  "name": "ae8f84354933d191",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "                    np.log(max(ua0, 1e-3)),\n",
+  "new": "                    np.log((ua0)),\n"
+ },
+ {
+  "name": "9460d3802a8903d6",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "                    np.log(max(cr0 * mult, 1e-2)),\n",
+  "new": "                    np.log((cr0 * mult)),\n"
+ },
+ {
+  "name": "de6bbadf1499bae9",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if cost < best_cost:\n",
+  "new": "            if cost <= best_cost:\n"
+ },
+ {
+  "name": "373207a8e12c37c5",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "                    np.clip(candidate[clip[0]], clip[1], clip[2])\n",
+  "new": "                    (candidate[clip[0]])\n"
+ },
+ {
+  "name": "291748b42a54c1f6",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "            if np.isfinite(next_cost) and next_cost < cost:\n",
+  "new": "            if np.isfinite(next_cost) or next_cost < cost:\n"
+ },
+ {
+  "name": "sibling-d8e588be-tau-upper",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau < 200.0) or not (0.01 <= ua <= 5.0):\n"
+ },
+ {
+  "name": "sibling-e7edbe5b-ua-upper",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "    tau = (room_cap + slab_mass) / ua\n    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua < 5.0):\n"
+ },
+ {
+  "name": "sibling-a6c42cff-c_r",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    k_s = float(params.slab_heat_transfer)\n    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n",
+  "new": "    k_s = float(params.slab_heat_transfer)\n    if not (c_r >= 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n"
+ },
+ {
+  "name": "sibling-a6c42cff-c_s",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "    k_s = float(params.slab_heat_transfer)\n    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):\n",
+  "new": "    k_s = float(params.slab_heat_transfer)\n    if not (c_r > 1e-9 and c_s >= 1e-9 and k_s > 1e-9):\n"
+ },
+ {
+  "name": "sibling-4593852c-tau-upper",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "        if not (0.1 <= tau < 200.0) or not (0.01 <= ua <= 5.0):\n"
+ },
+ {
+  "name": "sibling-784e3629-ua-lower",
+  "file": "custom_components/heatpump_optimizer/sysid.py",
+  "old": "        if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):\n",
+  "new": "        if not (0.1 <= tau <= 200.0) or not (0.01 < ua <= 5.0):\n"
+ }
+]
diff --git a/dev/audit/rounds/round11/D3/pins-sysid/run.sh b/dev/audit/rounds/round11/D3/pins-sysid/run.sh
new file mode 100755
index 0000000000..4f50169df1
--- /dev/null
+++ b/dev/audit/rounds/round11/D3/pins-sysid/run.sh
@@ -0,0 +1,11 @@
+#!/bin/bash
+# R11-D3-PINS-sysid mutation proof: the spec beside this file through the tracked mutant driver.
+# Run from the repository root:  bash dev/audit/rounds/round11/D3/pins-sysid/run.sh
+# Every spec entry is one wave finding's one-line patch (D3 wave judge, a826f55f8c), re-located at
+# main by its text inside the finding's enclosing function, its `old` widened by neighbouring lines
+# until it occurs once; mutant_run.py runs its NULL mutant first. A KILLED line is a pin failing under
+# the patch; the NULL line SURVIVED is tests/guard_pins.py passing on the unedited tree.
+set -u
+here=dev/audit/rounds/round11/D3/pins-sysid
+python3 tools/audit/seat/mutant_run.py --spec "$here/guard_pins.json" \
+  --cmd "env PYTHONPATH=tests/hastub python3 tests/guard_pins.py"
diff --git a/dev/programme/delivery/3978.md b/dev/programme/delivery/3978.md
new file mode 100644
index 0000000000..5eea357d3a
--- /dev/null
+++ b/dev/programme/delivery/3978.md
@@ -0,0 +1 @@
+- [#3978](https://github.com/tvofi/heatpump_optimizer/pull/3978) — **open**, test: R11 D3 pins for the sysid seam (R11-D3-PINS-sysid)
diff --git a/tests/closures.json b/tests/closures.json
index 1d2df05083..8619b0b209 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -5984,6 +5984,7 @@
    "dev/audit/rounds/round11/D3/judge-retake/gate/retake.py",
    "dev/audit/rounds/round11/D3/pins-plant/run.sh",
    "dev/audit/rounds/round11/D3/pins-solver/run.sh",
+   "dev/audit/rounds/round11/D3/pins-sysid/run.sh",
    "dev/audit/rounds/round11/D3/s1/box_report.py",
    "dev/audit/rounds/round11/D3/s1/build_report.py",
    "dev/audit/rounds/round11/D3/s1/build_report_rem.py",
@@ -6833,7 +6834,7 @@
   },
   "tests/doc_claims.py": {
    "rc": 0,
-   "seconds": 56.1
+   "seconds": 59.9
   },
   "tests/dst_checks.py": {
    "rc": 0,
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index 9dec46e5f1..b5a3a2e656 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -15,6 +15,8 @@ from types import SimpleNamespace
 from unittest import mock
 
 import asyncio
+import contextlib
+import dataclasses
 import logging
 import math
 import sys
@@ -41,6 +43,8 @@ from heatpump_optimizer import arbiter_record, topology
 from heatpump_optimizer import grid_fee as grid_fee_mod
 from heatpump_optimizer import price_model as price_model_mod
 from heatpump_optimizer import tariff as tariff_mod
+from heatpump_optimizer import sysid as sysid_mod
+from heatpump_optimizer.mixing_valve import THROTTLING_MODES as _sidA2_THROTTLING
 from heatpump_optimizer.wood_fuel import wood_slots_to_kw
 from homeassistant.util import dt as dt_util
 
@@ -1750,6 +1754,931 @@ def _hold_hour_pins() -> dict[str, bool]:
     }
 
 
+# --- R11-D3-PINS-sysid, part A1
+# Survivor pins for sysid.py, part A1 (D3 wave, boxes D3-g32/g37/g39). Tests only.
+
+
+# The #1308 first-order plant of tests/features.py:_drift_drive (the one-state fit path).
+_sidA1_UA, _sidA1_C, _sidA1_G, _sidA1_TOUT, _sidA1_BASE, _sidA1_COP = 0.20, 10.0, 0.30, 2.0, 20.5, 3.0
+_sidA1_NOW = datetime(2026, 4, 10, 23, 0, tzinfo=timezone.utc)
+_sidA1_ROOMS = np.full(20, 20.0)
+
+
+def _sidA1_first_order(seed, sigma_c=0.02, cadence_min=30):
+    """The production arm/step protocol on a first-order plant; returns sid.result."""
+    rng = np.random.default_rng(seed)
+    sid = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig(
+        settle_hours=1.0, step_hours=2.0, relax_hours=2.0, max_excursion_c=0.8,
+        gains_prior_kw=_sidA1_G, thermal_mass_prior=_sidA1_C))
+    if not sid.arm(now=_sidA1_NOW, plant=None):
+        return None
+    cad = timedelta(minutes=cadence_min)
+    k = _sidA1_UA / _sidA1_C
+    temp_true = measured = _sidA1_BASE
+    now = _sidA1_NOW
+    while now < _sidA1_NOW + timedelta(hours=6) and sid.active:
+        override = sid.step(now=now, room_temp=measured, outdoor_temp=_sidA1_TOUT, price=0.2,
+                            price_horizon=np.full(96, 0.4), learner_samples=0, max_power_kw=5.0,
+                            cop=_sidA1_COP, plan_power_kw=0.0)
+        q = override * _sidA1_COP if override else 0.0
+        t_ss = _sidA1_TOUT + (q + _sidA1_G) / _sidA1_UA
+        temp_true = t_ss + (temp_true - t_ss) * np.exp(-k * cadence_min / 60.0)
+        measured = temp_true + (rng.normal(0.0, sigma_c) if sigma_c else 0.0)
+        now += cad
+    return sid.result
+
+
+def _sidA1_slab_outcome(ua, room_cap, gains):
+    """_slab_outcome on a converged point (log UA, log C_r, G), slab pair (8, 0.5)."""
+    s = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig())
+    x = np.array([np.log(ua), np.log(room_cap), gains])
+    path_error = lambda v: np.linspace(-0.01, 0.01, _sidA1_ROOMS.size) * (1.0 + v[0] ** 2) + 1e-3 * v[2]  # noqa: E731
+    return s._slab_outcome(x, _sidA1_ROOMS, path_error, 8.0, 0.5, lambda a, b: path_error)
+
+
+def _sidA1_one_state_halfwidth():
+    # b4f7503c / f6016f6a: seed-1000 completed one-state fit (four-column main path) publishes
+    # ua_profile_halfwidth 0.3196; under either mutant the fallback covariance gives 0.1420
+    # (move 0.18, 55 %); tolerance 1e-3 relative.
+    r = _sidA1_first_order(1000)
+    if r is None or not r.completed or r.ua_profile_halfwidth is None:
+        return False
+    return abs(r.ua_profile_halfwidth - 0.31963411254337787) <= 1e-3 * 0.31963411254337787
+
+
+def _sidA1_slab_refusal_returned():
+    # 4a189db9: an implausible converged slab fit is refused by name, never published completed.
+    a = _sidA1_slab_outcome(0.2, 4.0, 2.5)
+    b = _sidA1_slab_outcome(0.005, 4.0, 0.4)
+    return (a.completed is False and a.reason == "fitted gains outside plausible bounds"
+            and a.internal_gains_kw is None
+            and b.completed is False and b.reason == "fitted parameters outside plausible bounds"
+            and b.heat_loss_kw_per_c is None)
+
+
+def _sidA1_slab_gains_clipped():
+    # 80cb9a81: a fitted intercept of -0.3 kW (inside the refusal band) is published clipped to 0.0.
+    r = _sidA1_slab_outcome(0.2, 4.0, -0.3)
+    return r.completed is True and r.reason == "ok" and r.internal_gains_kw == 0.0
+
+
+def _sidA1_sizer_bisects():
+    # 0d5a6ef5: the D2-s4-02 cell (UA 0.20, C 8, G 0.3; 6 kW, COP 3, 21 -> 2 C) sizes 4.353515625 kW
+    # by bisection; with the branch off the grid restart gives 4.3125 (move 0.041); tolerance 1e-6 kW.
+    s = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig())
+    q = s._size_step_power(6.0, 3.0, 21.0, 2.0, sysid_mod.HousePlant(ua=0.20, capacity=8.0, gains=0.3))
+    return q is not None and abs(float(q) - 4.353515625) <= 1e-6
+
+
+def _sidA1_fast_mode_admitted():
+    # 88732fcb: tau_fast 0.25 h (c_r = c_s = 1, k_s = 2) against the default 1 h shortest phase is
+    # admitted to the one-state fit; at 6 taus it would be refused as too slow.
+    return sysid_mod.slab_mode_one_state_identifiability(1.0, 1.0, 2.0, sysid_mod.SysIdConfig()) == (True, "ok")
+
+
+def _sidA1_tau_fast_k_s_bound():
+    # 55948495: k_s exactly at the 1e-9 floor is degenerate -> 0.0 (mutant: 1.2e9 h).
+    return sysid_mod.slab_mode_tau_fast(2.0, 3.0, 1e-9) == 0.0
+
+
+def _sidA1_tau_fast_c_r_bound():
+    # cb38833c: c_r exactly at the 1e-9 floor is degenerate -> 0.0 (mutant: 2e-9 h).
+    return sysid_mod.slab_mode_tau_fast(1e-9, 3.0, 0.5) == 0.0
+
+
+def _sidA1_tau_fast_c_s_bound():
+    # fa6fdd76: c_s exactly at the 1e-9 floor is degenerate -> 0.0 (mutant: 2e-9 h).
+    return sysid_mod.slab_mode_tau_fast(3.0, 1e-9, 0.5) == 0.0
+
+
+def _sidA1_pins() -> dict[str, bool]:
+    return {
+        "4a189db9 slab fit refusal is returned (D3-wave-4a189db92053760e)": _money_safe(_sidA1_slab_refusal_returned),
+        "b4f7503c one-state UA half-width main path (D3-wave-b4f7503c6959449d)": _money_safe(_sidA1_one_state_halfwidth),
+        "f6016f6a one-state UA half-width covariance branch (D3-wave-f6016f6adb9683a8)": _money_safe(_sidA1_one_state_halfwidth),
+        "80cb9a81 slab fit gains clipped to 0 (D3-wave-80cb9a8152f72e57)": _money_safe(_sidA1_slab_gains_clipped),
+        "0d5a6ef5 sizer bisection step (D3-wave-0d5a6ef5041b90f9)": _money_safe(_sidA1_sizer_bisects),
+        "88732fcb fast slab mode admitted at 3 taus (D3-wave-88732fcb7c604858)": _money_safe(_sidA1_fast_mode_admitted),
+        "55948495 tau_fast k_s floor (D3-wave-559484953b5cdd5d)": _money_safe(_sidA1_tau_fast_k_s_bound),
+        "cb38833c tau_fast c_r floor (D3-wave-cb38833c854f6257)": _money_safe(_sidA1_tau_fast_c_r_bound),
+        "fa6fdd76 tau_fast c_s floor (D3-wave-fa6fdd76e6fa619d)": _money_safe(_sidA1_tau_fast_c_s_bound),
+    }
+
+
+# --- R11-D3-PINS-sysid, part A2
+# Survivor pins, part A2: sysid.py _slab_refusal, _slab_series, _valve_regulates,
+# adoption_decision, slab_mode_identifiability, slab_mode_one_state_identifiability.
+
+
+_sidA2_GAINS = 0.3
+_sidA2_ONE_STATE_UNSET = "slab constants not configured; the one-state fit cannot be interpreted on this plant"
+_sidA2_TWO_STATE_UNSET = "slab constants not configured; the two-state slab fit cannot be seeded on this plant"
+_sidA2_NO_BASE_U = "no configured heat-loss coefficient to scale"
+_sidA2_OUT_OF_BAND = "fitted parameters outside plausible bounds"
+
+
+def _sidA2_refusal(ua, room_cap, slab_mass=0.0):
+    return sysid_mod._slab_refusal(ua, room_cap, _sidA2_GAINS, slab_mass)
+
+
+def _sidA2_one_state(c_r, c_s, k_s, settle, step, relax):
+    cfg = sysid_mod.SysIdConfig(settle_hours=settle, step_hours=step, relax_hours=relax)
+    return sysid_mod.slab_mode_one_state_identifiability(c_r, c_s, k_s, cfg)
+
+
+# --- c1ce480d (medium): the tau/UA plausibility band refuses out-of-band fits
+def _sidA2_c1ce480d():
+    # tau = 250/0.5 = 500 h, tau = 0.05 h, ua = 6 kW/K: each refused by the band alone.
+    for ua, rc in ((0.5, 250.0), (1.0, 0.05), (6.0, 60.0)):
+        r = _sidA2_refusal(ua, rc)
+        if r is None or r.completed or r.reason != _sidA2_OUT_OF_BAND:
+            return False
+    return _sidA2_refusal(0.5, 5.0) is None  # in band: accepted
+
+
+# --- 6f546669 (medium): the settle band is the SHORTEST phase, not settle_hours
+def _sidA2_6f546669():
+    # c_r=c_s=k_s=1 -> tau_fast 0.5 h, needs 1.5 h; shortest phase 1 h -> refused.
+    for s, st, r in ((3.0, 1.0, 2.0), (2.0, 2.0, 1.0)):
+        ok, why = _sidA2_one_state(1.0, 1.0, 1.0, s, st, r)
+        if ok or not why.startswith("slab mode too slow"):
+            return False
+    return True
+
+
+# --- d8e588be: tau == 0.1 h exactly is inside the band
+def _sidA2_d8e588be():
+    return _sidA2_refusal(1.0, 0.1) is None and _sidA2_refusal(2.0, 0.1, 0.1) is None
+
+
+# --- e7edbe5b: ua == 0.01 kW/K exactly is inside the band (tau 10 h)
+def _sidA2_e7edbe5b():
+    return _sidA2_refusal(0.01, 0.1) is None
+
+
+# --- a1ba3ad7: exactly five intervals (six rows) is enough for the series
+def _sidA2_a1ba3ad7():
+    t0 = datetime(2026, 1, 10, 23, 0, tzinfo=timezone.utc)
+    rows = [
+        sysid_mod.SysIdSample(
+            when=t0 + timedelta(minutes=30 * i), room_temp=21.0 + 0.05 * i,
+            outdoor_temp=0.0, power_kw=3.0, phase="step",
+        )
+        for i in range(6)
+    ]
+    series = sysid_mod._slab_series(rows)
+    return series is not None and len(series[3]) == 5
+
+
+# --- 56294c22: a held tank at flow - 0.01 exactly counts as regulating
+def _sidA2_56294c22():
+    mode = sorted(_sidA2_THROTTLING)[0]
+    plant = dataclasses.replace(ThermalParameters(), mixing_valve_mode=mode, mixing_valve_target=21.0)
+    outdoor = 0.0
+    flow = ThermalModel(plant).flow_target_for_indoor(plant.mixing_valve_target, outdoor)
+    real = sysid_mod._held_state
+    # the tie needs the tank to the bit, so the held state is supplied
+    sysid_mod._held_state = lambda model, o, out: SimpleNamespace(buffer_tank_temperature=flow - 0.01)
+    try:
+        return sysid_mod._valve_regulates(plant, 20.5, outdoor) is True
+    finally:
+        sysid_mod._held_state = real
+
+
+def _sidA2_adopt(**kw):
+    res = sysid_mod.SysIdResult(
+        completed=True, ua_profile_halfwidth=0.01, heat_loss_kw_per_c=0.5, reason="ok"
+    )
+    return sysid_mod.adoption_decision(res, dataclasses.replace(ThermalParameters(), **kw))
+
+
+# --- 6c7eefdf: a base UA of exactly 1e-6 is "no configured coefficient"
+def _sidA2_6c7eefdf():
+    for kw in (
+        dict(heat_loss_coefficient=1e-6),
+        dict(two_zone_enabled=True, upper_floor_heat_loss=5e-7, lower_floor_heat_loss=5e-7),
+    ):
+        d = _sidA2_adopt(**kw)
+        if d.admit or d.reason != _sidA2_NO_BASE_U:
+            return False
+    return _sidA2_adopt(heat_loss_coefficient=2e-6).admit  # null: just above admits
+
+
+# --- a6c42cff: slab_mode_identifiability refuses k_s == 1e-9 exactly
+def _sidA2_a6c42cff():
+    p = dataclasses.replace(
+        ThermalParameters(), room_thermal_mass=10.0, slab_thermal_mass=20.0, slab_heat_transfer=1e-9
+    )
+    if float(p.slab_heat_transfer) != 1e-9:
+        return False  # input not reached; constructor moved it
+    return sysid_mod.slab_mode_identifiability(p) == (False, _sidA2_TWO_STATE_UNSET)
+
+
+# --- 7c25d879: all phases 1e-9 h exactly -> band refused as unset
+def _sidA2_7c25d879():
+    return _sidA2_one_state(1e-3, 1e-3, 1e7, 1e-9, 1e-9, 1e-9) == (False, _sidA2_ONE_STATE_UNSET)
+
+
+# --- 907d1632: c_r == 1e-9 exactly refused as unset (default config)
+def _sidA2_907d1632():
+    cfg = sysid_mod.SysIdConfig()
+    return sysid_mod.slab_mode_one_state_identifiability(1e-9, 0.2, 1.0, cfg) == (False, _sidA2_ONE_STATE_UNSET)
+
+
+# --- d0f2d18b: c_s == 1e-9 exactly refused as unset (default config)
+def _sidA2_d0f2d18b():
+    cfg = sysid_mod.SysIdConfig()
+    return sysid_mod.slab_mode_one_state_identifiability(0.2, 1e-9, 1.0, cfg) == (False, _sidA2_ONE_STATE_UNSET)
+
+
+# --- 990cdd83: k_s == 1e-9 exactly refused as unset (default config)
+def _sidA2_990cdd83():
+    cfg = sysid_mod.SysIdConfig()
+    return sysid_mod.slab_mode_one_state_identifiability(2e-9, 2e-9, 1e-9, cfg) == (False, _sidA2_ONE_STATE_UNSET)
+
+
+# --- 4467ecd1: 3 tau_fast == shortest phase exactly (3.0 h) admits
+def _sidA2_4467ecd1():
+    # c_r=c_s=2, k_s=1 -> tau_fast 1.0 h; 3 tau_fast = 3.0 h, settle 3.0 h.
+    return _sidA2_one_state(2.0, 2.0, 1.0, 3.0, 4.0, 4.0) == (True, "ok")
+
+
+# --- d8e588be's and e7edbe5b's line, upper edges: tau == 200 h and ua == 5.0 kW/K
+# exactly are inside the band (the line's other two CMP_BOUND sites, one anchor)
+def _sidA2_upper_edges():
+    return _sidA2_refusal(1.0, 200.0) is None and _sidA2_refusal(5.0, 50.0) is None
+
+
+# --- a6c42cff's line, c_r and c_s: a room or slab mass of exactly 1e-9 is refused
+# as unset. ThermalParameters floors both at construction, so the value is
+# written to the attribute afterwards, which the class does not stop.
+def _sidA2_two_state_mass_floor(name):
+    p = dataclasses.replace(
+        ThermalParameters(), room_thermal_mass=10.0, slab_thermal_mass=20.0, slab_heat_transfer=1.0
+    )
+    if sysid_mod.slab_mode_identifiability(p) != (True, "ok"):
+        return False  # null: the same plant with both masses set is identifiable
+    setattr(p, name, 1e-9)
+    return sysid_mod.slab_mode_identifiability(p) == (False, _sidA2_TWO_STATE_UNSET)
+
+
+_sidA2_TABLE = (
+    ("c1ce480d _slab_refusal tau/UA band refuses (D3-wave-c1ce480d20083d83)", _sidA2_c1ce480d),
+    ("6f546669 one-state band is shortest phase (D3-wave-6f546669421ba07b)", _sidA2_6f546669),
+    ("d8e588be _slab_refusal tau 0.1 inclusive (D3-wave-d8e588be2e0aba89)", _sidA2_d8e588be),
+    ("e7edbe5b _slab_refusal ua 0.01 inclusive (D3-wave-e7edbe5bae5e180a)", _sidA2_e7edbe5b),
+    ("a1ba3ad7 _slab_series five intervals suffice (D3-wave-a1ba3ad7c4c53dd5)", _sidA2_a1ba3ad7),
+    ("56294c22 _valve_regulates tank tie regulates (D3-wave-56294c2224449394)", _sidA2_56294c22),
+    ("6c7eefdf adoption base UA 1e-6 refused (D3-wave-6c7eefdfaf64ea5a)", _sidA2_6c7eefdf),
+    ("a6c42cff two-state k_s 1e-9 refused (D3-wave-a6c42cff101ffc65)", _sidA2_a6c42cff),
+    ("7c25d879 one-state band 1e-9 refused (D3-wave-7c25d8795fa2d46c)", _sidA2_7c25d879),
+    ("907d1632 one-state c_r 1e-9 refused (D3-wave-907d16324ff11dda)", _sidA2_907d1632),
+    ("990cdd83 one-state k_s 1e-9 refused (D3-wave-990cdd83373504ad)", _sidA2_990cdd83),
+    ("d0f2d18b one-state c_s 1e-9 refused (D3-wave-d0f2d18b2b49232c)", _sidA2_d0f2d18b),
+    ("4467ecd1 one-state settle tie admits (D3-wave-4467ecd198f47483)", _sidA2_4467ecd1),
+    ("d8e588be/e7edbe5b line: _slab_refusal tau 200 and ua 5.0 inclusive", _sidA2_upper_edges),
+    ("a6c42cff line: two-state c_r 1e-9 refused", lambda: _sidA2_two_state_mass_floor("room_thermal_mass")),
+    ("a6c42cff line: two-state c_s 1e-9 refused", lambda: _sidA2_two_state_mass_floor("slab_thermal_mass")),
+)
+
+
+def _sidA2_pins() -> dict[str, bool]:
+    return {name: _money_safe(fn) for name, fn in _sidA2_TABLE}
+
+
+# --- R11-D3-PINS-sysid, part B
+# Survivor pins, part B: SystemIdentification._unadoptable and SystemIdentification.identify.
+#
+# Each pin drives the production method with its probe's discriminating input and asserts the
+# outcome the probe measured at the baseline (da9dee363d). Discrete outcomes throughout.
+
+
+_sidB_T0 = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)
+
+
+# ---- _unadoptable helpers ------------------------------------------------------------------------
+def _sidB_unadopt(dt_h, hw=None):
+    """_unadoptable on two settle samples dt_h apart (the dst_checks recipe); hw stubs the declared
+    night's halfwidth when given, and the call count of that collaborator is returned too."""
+    s = sysid_mod
+    sid = s.SystemIdentification(s.SysIdConfig())
+    sid.samples = [
+        s.SysIdSample(_sidB_T0, 20.0, -2.0, 0.0, s.PHASE_SETTLING),
+        s.SysIdSample(_sidB_T0 + timedelta(seconds=round(dt_h * 3600.0, 6)), 20.0, -2.0, 0.0,
+                      s.PHASE_SETTLING),
+    ]
+    sid._slab_pair, sid._slab_prior, sid._baseline_temp = (8.0, 0.5), (0.2, 6.0), 20.0
+    seen = []
+    real = s._declared_night_halfwidth
+
+    def hook(*a):
+        v = real(*a) if hw is None else hw
+        seen.append(v)
+        return v
+
+    s._declared_night_halfwidth = hook
+    try:
+        why = sid._unadoptable(1.0, -2.0)
+    finally:
+        s._declared_night_halfwidth = real
+    return why, len(seen)
+
+
+# ---- identify helpers ----------------------------------------------------------------------------
+def _sidB_series(gaps_h, ua=0.12, c=6.0, g=0.5):
+    """tests/features.py:_sid_samples' plant (UA 0.12, C 6.0, G 0.5, step 3 kW then relax, outdoor 0,
+    room 20.7, Euler at <= 10-min substeps), sampled at the given interval lengths (hours)."""
+    s = sysid_mod
+    n = len(gaps_h) + 1
+    n_step = 12 if n >= 30 else max(2, (2 * n) // 5)
+    when, temp, out = datetime(2026, 2, 10, 0, 0, tzinfo=timezone.utc), 20.7, []
+    for i in range(n):
+        phase, power = (s.PHASE_STEP, 3.0) if i < n_step else (s.PHASE_RELAX, 0.0)
+        out.append(s.SysIdSample(when, temp, 0.0, power, phase))
+        if i < n - 1:
+            dt = gaps_h[i]
+            k = max(1, int(np.ceil(dt * 6 - 1e-9)))
+            for _ in range(k):
+                temp += (dt / k) * (power + g - ua * temp) / c
+            when = when + timedelta(seconds=round(dt * 3600.0, 6))
+    return out
+
+
+def _sidB_samples(temps, outs, powers, phases, hours):
+    s = sysid_mod
+    return [s.SysIdSample(when=_sidB_T0 + timedelta(hours=h), room_temp=float(t), outdoor_temp=float(o),
+                          power_kw=float(p), phase=ph)
+            for t, o, p, ph, h in zip(temps, outs, powers, phases, hours)]
+
+
+def _sidB_plant(ua=0.2, cap=5.0, gains=0.3, q=(3.7, 6.0, 0.0), hours=(1.0, 2.0, 2.0), dt_h=0.25,
+                noise=0.0, seed=0):
+    """An exact first-order house sampled every dt_h through settle, step and relax (starting at the
+    settle equilibrium), with optional white sensor noise (degC) from a seeded generator."""
+    s = sysid_mod
+    rng = np.random.default_rng(seed)
+    phases = []
+    for ph, n in zip((s.PHASE_SETTLING, s.PHASE_STEP, s.PHASE_RELAX), hours):
+        phases += [ph] * int(round(n / dt_h))
+    phases.append(s.PHASE_RELAX)
+    qs = {s.PHASE_SETTLING: q[0], s.PHASE_STEP: q[1], s.PHASE_RELAX: q[2]}
+    temps, t = [], (q[0] + gains) / ua
+    for ph in phases:
+        temps.append(t)
+        t_inf = (qs[ph] + gains) / ua
+        t = t_inf + (t - t_inf) * math.exp(-ua / cap * dt_h)
+    hrs = [i * dt_h for i in range(len(phases))]
+    meas = [tt + noise * rng.standard_normal() for tt in temps]
+    return _sidB_samples(meas, [0.0] * len(phases), [qs[p] for p in phases], phases, hrs)
+
+
+
+
+def _sidB_alt(n):
+    s = sysid_mod
+    return ([s.PHASE_SETTLING, s.PHASE_STEP, s.PHASE_RELAX] * 8)[:n]
+
+
+def _sidB_exact_series(k, p, qs, outs, t0=20.0):
+    """T[i+1] = T[i] - k (T[i] - Tout[i]) + p q[i] at dt = 1 h, phases alternating so no in-phase
+    triple exists (no noise estimate)."""
+    temps = [t0]
+    for q, o in zip(qs, outs):
+        temps.append(temps[-1] - k * (temps[-1] - o) + p * q)
+    n = len(temps)
+    return _sidB_samples(temps, list(outs) + [0.0], list(qs) + [0.0], _sidB_alt(n), list(range(n)))
+
+
+def _sidB_collinear_series(c=2.0, k=0.25, outs=(24.0, 28.0, 26.0, 32.0, 30.0, 27.0, 34.0, 29.0, 31.0),
+                           t0=20.0):
+    """power = c * (Tout - T) on every row: the delta and power columns are exactly collinear."""
+    temps, qs = [t0], []
+    for o in outs:
+        x = o - temps[-1]
+        qs.append(c * x)
+        temps.append(temps[-1] + k * x)
+    n = len(temps)
+    return _sidB_samples(temps, list(outs) + [0.0], qs + [0.0], _sidB_alt(n), list(range(n)))
+
+
+def _sidB_sigma_tie_series():
+    """Three in-phase triples built so sigma2 == x1_spread2 / 9 exactly in float64 (0.03125 each)."""
+    s = sysid_mod
+    S, T, R = s.PHASE_SETTLING, s.PHASE_STEP, s.PHASE_RELAX
+    u = 0.125
+    temps = [20.0, 20.0 + u, 20.0, 21.0, 21.0 + 2 * u, 21.0, 22.0, 22.0 + 2 * u, 22.0, 21.5]
+    phases = [S, S, S, T, T, T, R, R, R, S]
+    devs = [1, -1, 0.25, -0.25, 0.25, -0.25, 0, 0, 0]
+    outs = [t + 20 + d for t, d in zip(temps[:9], devs)] + [0.0]
+    return _sidB_samples(temps, outs, [2, 2, 2, 5, 5, 5, 0, 0, 0, 2], phases, list(range(10)))
+
+
+def _sidB_fit(samples, config=None):
+    sid = sysid_mod.SystemIdentification(config)
+    sid.samples = list(samples)
+    return sid.identify()
+
+
+# ---- the pins ------------------------------------------------------------------------------------
+def _sidB_822c0c64():
+    # Settle interval exactly 1e-3 h is outside the open lower edge: the declared-night halfwidth is
+    # never consulted and nothing is refused, even with a halfwidth (1.0) far past the bar.
+    why, consulted = _sidB_unadopt(1e-3, hw=1.0)
+    return why is None and consulted == 0
+
+
+def _sidB_adc459d2():
+    # Settle interval exactly 2.0 h is inside the closed upper edge: the real declared-night halfwidth
+    # (log 0.1116 > bar 0.0953 on this plant) is consulted and the night refused.
+    why, consulted = _sidB_unadopt(2.0)
+    return consulted == 1 and why is not None and "adoption bar" in why
+
+
+def _sidB_a23ed122():
+    # A declared-night halfwidth exactly at the adoption bar is adoptable (None).
+    why, consulted = _sidB_unadopt(0.25, hw=sysid_mod.UA_ADOPTION_HALFWIDTH_BAR)
+    return consulted == 1 and why is None
+
+
+def _sidB_95090bc5():
+    # Exactly six usable samples (five 15-min intervals) reach the fit and complete.
+    r = _sidB_fit(_sidB_series([0.25] * 5))
+    return r.completed and r.reason == "ok"
+
+
+def _sidB_50542234():
+    # One interval exactly 1e-3 h long is dropped, leaving four: refused for too few intervals.
+    r = _sidB_fit(_sidB_series([0.25, 0.25, 1e-3, 0.25, 0.25]))
+    return (not r.completed) and r.reason == "not enough usable intervals"
+
+
+def _sidB_7dbbb952():
+    # One interval exactly 2.0 h long is kept, so five intervals remain and the fit completes.
+    r = _sidB_fit(_sidB_series([0.25, 0.25, 2.0, 0.25, 0.25]))
+    return r.completed and r.reason == "ok"
+
+
+def _sidB_aa6d264a():
+    # Seven samples, one 1e-3 h interval dropped: exactly five usable intervals reach the fit.
+    r = _sidB_fit(_sidB_series([0.25, 1e-3, 0.25, 0.25, 0.25, 0.25]))
+    return r.completed and r.reason == "ok"
+
+
+def _sidB_b8d5ec03():
+    # Seven samples whose 3 h gap and 3.5 h gap leave four intervals: refused before any fit.
+    s = sysid_mod
+    S, T, R = s.PHASE_SETTLING, s.PHASE_STEP, s.PHASE_RELAX
+    smp = _sidB_samples([20, 20.2, 20.3, 20.1, 20.4, 19.9, 20.0], [0] * 7, [3, 3, 6, 6, 0, 0, 0],
+                        [S, S, T, T, R, R, R], [0, 0.5, 1, 4, 4.5, 8, 8.5])
+    r = _sidB_fit(smp)
+    return (not r.completed) and r.reason == "not enough usable intervals"
+
+
+def _sidB_756f3beb():
+    # thermal_mass_prior 0.05 is floored at 0.1 in the gains-prior width: on this noisy night the
+    # prior then lets the gains run, and the fit is refused on them.
+    r = _sidB_fit(_sidB_plant(noise=0.03, seed=4), sysid_mod.SysIdConfig(thermal_mass_prior=0.05))
+    return (not r.completed) and r.reason == "fitted gains outside plausible bounds"
+
+
+def _sidB_84372c0e():
+    # A noisy 30-min night (0.2 degC, seed 57) whose first-pass slope is negative: with k_hat clamped
+    # at 0 the in-phase second differences alone put sigma2 ~1.15x past spread/9 -> refused on noise.
+    r = _sidB_fit(_sidB_plant(noise=0.2, dt_h=0.5, seed=57))
+    return (not r.completed) and r.reason == "sensor noise dominates the excursion"
+
+
+def _sidB_20f72103():
+    # A duplicate relax sample at zero interval, 0.5 degC warmer: its zero-interval triple is skipped
+    # in the noise estimate, sigma2 stays ~0.5x spread/9, and the fit completes.
+    smp = _sidB_plant()
+    x = smp[15]
+    smp.insert(16, sysid_mod.SysIdSample(when=x.when, room_temp=x.room_temp + 0.5,
+                                       outdoor_temp=x.outdoor_temp, power_kw=x.power_kw, phase=x.phase))
+    r = _sidB_fit(smp)
+    return r.completed and r.reason == "ok"
+
+
+def _sidB_4eeb3661():
+    # Exactly three in-phase triples (0.75 h per phase at 15 min, 0.2 degC noise, seed 0) feed the
+    # noise estimate; sigma2 ~2.1x spread/9 -> refused on noise.
+    r = _sidB_fit(_sidB_plant(hours=(0.75, 0.75, 0.75), noise=0.2, seed=0)[:9])
+    return (not r.completed) and r.reason == "sensor noise dominates the excursion"
+
+
+def _sidB_44bb0ce0():
+    # sigma2 exactly equal to spread/9 is not refused on noise; the fit goes on to refuse on signs.
+    r = _sidB_fit(_sidB_sigma_tie_series())
+    return (not r.completed) and r.reason == "fit gave implausible signs"
+
+
+def _sidB_10665a84():
+    # Power exactly proportional to the delta column: the two-column fallback is rank 1 -> refused.
+    r = _sidB_fit(_sidB_collinear_series())
+    return (not r.completed) and r.reason == "step gave insufficient excitation"
+
+
+def _sidB_d7421c10():
+    # Constant power: the three-column solve cannot separate the intercept, the two-column fallback
+    # has full rank 2 and completes (UA 2.0, C 4.0 on this exact series).
+    r = _sidB_fit(_sidB_exact_series(0.5, 0.25, [4.0] * 9,
+                                     [0.0, 4.0, -2.0, 8.0, 2.0, -4.0, 6.0, 0.0, 10.0]))
+    return r.completed and r.reason == "ok"
+
+
+_sidB_PINS = [
+    ("822c0c6477ed703e", "_unadoptable skips dt == 1e-3 h", _sidB_822c0c64),
+    ("adc459d2db521041", "_unadoptable consults dt == 2.0 h", _sidB_adc459d2),
+    ("a23ed12204379870", "_unadoptable adopts hw at bar", _sidB_a23ed122),
+    ("95090bc58c6535b2", "identify fits six samples", _sidB_95090bc5),
+    ("505422349a01c3ff", "identify drops 1e-3 h interval", _sidB_50542234),
+    ("7dbbb95252ced538", "identify keeps 2.0 h interval", _sidB_7dbbb952),
+    ("aa6d264aa0411bcd", "identify fits five intervals", _sidB_aa6d264a),
+    ("b8d5ec03e8eba5c7", "identify refuses four intervals", _sidB_b8d5ec03),
+    ("756f3bebd6a42efc", "identify floors thermal_mass_prior", _sidB_756f3beb),
+    ("84372c0eb1502d14", "identify clamps k_hat at zero", _sidB_84372c0e),
+    ("20f72103eda78713", "identify skips zero-interval triple", _sidB_20f72103),
+    ("4eeb366191982f92", "identify uses three-triple noise", _sidB_4eeb3661),
+    ("44bb0ce0b258242c", "identify admits sigma2 tie", _sidB_44bb0ce0),
+    ("10665a84dc064489", "identify refuses rank-1 fallback", _sidB_10665a84),
+    ("d7421c10ed63c281", "identify completes rank-2 fallback", _sidB_d7421c10),
+]
+
+
+def _sidB_pins() -> dict[str, bool]:
+    return {f"{k[:8]} {what} (D3-wave-{k})": _money_safe(fn) for k, what, fn in _sidB_PINS}
+
+
+# --- R11-D3-PINS-sysid, part C
+# Survivor pins, part C: SystemIdentification.identify() outcome guards (D3 wave, box D3-g35).
+#
+# Every pin drives ``SystemIdentification.identify()`` on a synthetic, exact
+# first-order step test (C dT/dt = Q + G - UA (T - T_out), sampled every
+# 10 minutes; the sensor reads T + drift * t). The `_sidC_forced` pins are
+# equality-boundary mutants (``<=`` against ``<`` at a literal bound). No fitted
+# float lands on such a bound with margin. So the ONE normal-equation solve in
+# identify() is replaced by a test double returning a chosen coefficient vector
+# of dyadic floats. Every value the guard then reads (gains, tau, UA, drift) is
+# an exact float product of those coefficients, so the bound is met exactly on
+# any BLAS build. Everything downstream of the solve is production code: the
+# clip, the bounds, the confidence and the settle cross-check.
+
+
+_sidC_T0 = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)
+
+
+def _sidC_plant(ua=0.2, cap=3.0, gains=0.3, q=4.0, t_out=0.0, settle_n=6, step_n=12,
+                relax_n=12, cadence_min=10.0, drift=0.0, last_settle_room=None):
+    """Exact first-order plant, steady at the settle input, sampled at a cadence.
+
+    Settle and relax carry power 0, the step ``q``. The sensor reads T + drift * t."""
+    k = ua / cap
+    temp = t_out + gains / ua
+    dt = cadence_min / 60.0
+    out = []
+    t = 0.0
+    for phase, n, power in ((sysid_mod.PHASE_SETTLING, settle_n, 0.0),
+                            (sysid_mod.PHASE_STEP, step_n, q),
+                            (sysid_mod.PHASE_RELAX, relax_n, 0.0)):
+        for _ in range(n):
+            out.append(sysid_mod.SysIdSample(
+                when=_sidC_T0 + timedelta(hours=t), room_temp=float(temp + drift * t),
+                outdoor_temp=float(t_out), power_kw=float(power), phase=phase))
+            t_ss = t_out + (power + gains) / ua
+            temp = t_ss + (temp - t_ss) * math.exp(-k * dt)
+            t += dt
+    if last_settle_room is not None:
+        idx = max(i for i, s in enumerate(out) if s.phase == sysid_mod.PHASE_SETTLING)
+        out[idx].room_temp = float(last_settle_room)
+    return out
+
+
+def _sidC_identify(samples, **cfg):
+    sid = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig(**cfg))
+    sid.samples = list(samples)
+    return sid.identify()
+
+
+class _sidC_Scaled(np.ndarray):
+    """What the forced solve returns: identify() divides it by its column scale
+    to undo the equilibration, and that division yields the chosen vector exactly."""
+
+    def __truediv__(self, other):
+        return np.array(self._sidC_target, dtype=float)
+
+
+@contextlib.contextmanager
+def _sidC_forced_solve(target):
+    """The first np.linalg.solve call (identify()'s normal-equation solve) returns
+    ``target`` once unscaled; later calls reach numpy unchanged."""
+    real = np.linalg.solve
+    calls = [0]
+
+    def fake(a, b, *args, **kwargs):
+        calls[0] += 1
+        if calls[0] == 1:
+            arr = np.zeros(len(target)).view(_sidC_Scaled)
+            arr._sidC_target = list(target)
+            return arr
+        return real(a, b, *args, **kwargs)
+
+    np.linalg.solve = fake
+    try:
+        yield calls
+    finally:
+        np.linalg.solve = real
+
+
+def _sidC_forced(target, samples=None, **cfg):
+    """identify() over clean plant data with the solve forced to ``target`` =
+    [UA/C, 1/C, intercept, drift column]. The default window has a two-sample
+    settle, so the settle cross-check (it needs three) is not what decides."""
+    if samples is None:
+        samples = _sidC_plant(settle_n=2)
+    with _sidC_forced_solve(target) as calls:
+        res = _sidC_identify(samples, **cfg)
+    if calls[0] < 1:
+        raise AssertionError("identify() never reached its normal-equation solve")
+    return res
+
+
+# --- 501a5e7cda702183: the drift term is subtracted from the intercept --------
+def _sidC_drift_out_of_gains() -> bool:
+    # A sensor drifting +0.01 C/h on a 0.3 kW house: the gains come back clean
+    # (baseline 0.30000005, completed); without the subtraction the intercept
+    # keeps the drift, and the settle cross-check refuses the window.
+    r = _sidC_identify(_sidC_plant(drift=0.01))
+    return (r.completed and r.reason == "ok" and r.internal_gains_kw is not None
+            and abs(r.internal_gains_kw - 0.3) < 1e-3)
+
+
+# --- 20cde1046cbd5681: gains of exactly 2.0 kW are admitted ---------------------
+def _sidC_gains_upper_edge() -> bool:
+    # UA/C 1/8, 1/C 1/4 (C = 4), intercept 1/2 -> gains exactly 2.0 kW, drift 0.
+    r = _sidC_forced([0.125, 0.25, 0.5, 0.0])
+    return r.completed and r.reason == "ok" and r.internal_gains_kw == 2.0
+
+
+# --- 6cfdb101dc87a6ea: gains of exactly -0.5 kW are admitted (and clip to 0) ----
+def _sidC_gains_lower_edge() -> bool:
+    # intercept -1/8, C = 4 -> gains exactly -0.5 kW: inside the band, clips to 0.0.
+    r = _sidC_forced([0.125, 0.25, -0.125, 0.0])
+    return r.completed and r.reason == "ok" and r.internal_gains_kw == 0.0
+
+
+# --- d203230963349f60: a small negative gains fit is published as 0 -------------
+def _sidC_gains_clip() -> bool:
+    # A house whose free heat is -0.3 kW (a real fit, no double): inside the
+    # band, so admitted, and published clipped to 0.0 (mutant: -0.29999998).
+    r = _sidC_identify(_sidC_plant(gains=-0.3))
+    return r.completed and r.reason == "ok" and r.internal_gains_kw == 0.0
+
+
+# --- 5654f855fcc27724: the excursion credited is the drift-corrected one --------
+def _sidC_excursion_drift_corrected() -> bool:
+    # A 0.1 kW step (room moves ~0.06 C) read by a sensor drifting 0.015 C/h
+    # (~0.07 C over the window): the drift-corrected excursion is no larger than
+    # the drift's own span, so the window earns confidence exactly 0.0. Crediting
+    # the uncorrected (drift-inflated) excursion instead gives 0.133.
+    r = _sidC_identify(_sidC_plant(drift=0.015, q=0.1))
+    return r.completed and r.reason == "ok" and r.confidence == 0.0
+
+
+# --- 4593852cf3862b3c: tau of exactly 0.1 h is admitted -------------------------
+def _sidC_tau_lower_edge() -> bool:
+    # UA/C 10 -> tau = 1/10 (the same double as the literal 0.1); C = 1/4, UA 2.5.
+    r = _sidC_forced([10.0, 4.0, 2.0, 0.0])
+    return (r.completed and r.reason == "ok" and r.time_constant_hours == 0.1
+            and r.heat_loss_kw_per_c == 2.5)
+
+
+# --- 784e362919d88a92: UA of exactly 5.0 kW/C is admitted -----------------------
+def _sidC_ua_upper_edge() -> bool:
+    # UA/C 5/4, 1/C 1/4 -> C = 4, UA exactly 5.0, tau 0.8.
+    r = _sidC_forced([1.25, 0.25, 0.125, 0.0])
+    return r.completed and r.reason == "ok" and r.heat_loss_kw_per_c == 5.0
+
+
+# --- a5b06d898bf0ba03: a drift equal to its prior skips the settle cross-check --
+def _sidC_drift_at_prior_skips_crosscheck() -> bool:
+    # Drift column 1/256 over UA/C 1/8 -> fitted drift exactly 1/32 C/h, and the
+    # prior set to 1/32: not below it, so the settle cross-check does not run.
+    # The full six-sample settle is there: run, it disagrees (UA 0.5 fitted
+    # against the settle's ~0.16) and refuses.
+    r = _sidC_forced([0.125, 0.25, 0.1, 0.00390625], samples=_sidC_plant(),
+                     sensor_drift_prior_c_per_h=0.03125)
+    return (r.completed and r.reason == "ok" and r.sensor_drift_c_per_h == 0.03125)
+
+
+# --- c51115b0104a8bf5: a settle dT of exactly 1e-6 C skips the cross-check ------
+def _sidC_settle_dt_guard() -> bool:
+    # The last settle reading is 1e-6 C above a 0 C outdoor, so den = 1e-6
+    # exactly, a difference of two given floats. The baseline skips the
+    # cross-check and completes: fit drift 0.0147 < prior 0.02, noise 0.022
+    # against a 0.140 refusal threshold (margins, not ulps). Dividing by den
+    # refuses the window.
+    r = _sidC_identify(_sidC_plant(last_settle_room=1e-6))
+    return r.completed and r.reason == "ok"
+
+
+# --- 4593852c's and 784e3629's line, the other edges: tau of exactly 200 h and
+# UA of exactly 0.01 kW/C are admitted (the line's other CMP_BOUND sites, one anchor)
+def _sidC_tau_upper_edge() -> bool:
+    # UA/C 1/200, 1/C 1/4 -> C = 4, UA 0.02, tau exactly 200.0.
+    r = _sidC_forced([0.005, 0.25, 0.125, 0.0])
+    return r.completed and r.reason == "ok" and r.time_constant_hours == 200.0
+
+
+def _sidC_ua_lower_edge() -> bool:
+    # UA/C 1/100, 1/C 1 -> C = 1, UA exactly 0.01, tau 100.
+    r = _sidC_forced([0.01, 1.0, 0.125, 0.0])
+    return r.completed and r.reason == "ok" and r.heat_loss_kw_per_c == 0.01
+
+
+_sidC_PINS = (
+    ("501a5e7c drift subtracted from gains (D3-wave-501a5e7cda702183)", _sidC_drift_out_of_gains),
+    ("20cde104 gains 2.0 kW edge admitted (D3-wave-20cde1046cbd5681)", _sidC_gains_upper_edge),
+    ("6cfdb101 gains -0.5 kW edge admitted (D3-wave-6cfdb101dc87a6ea)", _sidC_gains_lower_edge),
+    ("d2032309 negative gains clip to zero (D3-wave-d203230963349f60)", _sidC_gains_clip),
+    ("5654f855 excursion drift-corrected (D3-wave-5654f855fcc27724)", _sidC_excursion_drift_corrected),
+    ("4593852c tau 0.1 h edge admitted (D3-wave-4593852cf3862b3c)", _sidC_tau_lower_edge),
+    ("784e3629 UA 5.0 edge admitted (D3-wave-784e362919d88a92)", _sidC_ua_upper_edge),
+    ("4593852c/784e3629 line: tau 200 h edge admitted", _sidC_tau_upper_edge),
+    ("4593852c/784e3629 line: UA 0.01 edge admitted", _sidC_ua_lower_edge),
+    ("a5b06d89 drift at prior skips settle check (D3-wave-a5b06d898bf0ba03)", _sidC_drift_at_prior_skips_crosscheck),
+    ("c51115b0 settle dT 1e-6 skips settle check (D3-wave-c51115b0104a8bf5)", _sidC_settle_dt_guard),
+)
+
+
+def _sidC_pins() -> dict[str, bool]:
+    return {name: _money_safe(fn) for name, fn in _sidC_PINS}
+
+
+# --- R11-D3-PINS-sysid, part D
+# Part D survivor pins for sysid.py: _lm_solve and SystemIdentification.identify_slab.
+
+
+_sidD_NOW = datetime(2026, 1, 15, 23, 30, tzinfo=timezone.utc)
+
+
+def _sidD_sid(prior=None, n_settle=2, n_step=8, n_relax=12, dt=0.5, dts=None,
+              g=0.3, bad_row=None):
+    """An armed SystemIdentification on the shipped declared slab plant, its samples rolled
+    through the module's own two-state rollout (the D3-g36 probes' slab_sid)."""
+    p = ThermalParameters()
+    p.two_zone_enabled = False
+    ms, ks = float(p.slab_thermal_mass), float(p.slab_heat_transfer)
+    ua0, cr0 = float(p.heat_loss_coefficient), float(p.room_thermal_mass)
+    sid = sysid_mod.SystemIdentification(sysid_mod.SysIdConfig())
+    sid.arm(_sidD_NOW)
+    sid._slab_pair = (ms, ks)
+    sid._slab_prior = prior if prior is not None else (ua0, cr0)
+    sid._two_zone_plant = None
+    n = n_settle + n_step + n_relax
+    powers = np.array([0.5] * n_settle + [4.0] * n_step + [0.0] * n_relax, float)
+    dt_arr = np.full(n - 1, dt) if dts is None else np.asarray(dts, float)
+    outd = np.zeros(n)
+    rooms = np.asarray(sysid_mod._simulate_slab_path(ua0, cr0, g, ms, ks, 20.0, outd[:-1],
+                                                 powers[:-1], dt_arr, None), float)
+    phases = ([sysid_mod.PHASE_SETTLING] * n_settle + [sysid_mod.PHASE_STEP] * n_step
+              + [sysid_mod.PHASE_RELAX] * n_relax)
+    when, out = _sidD_NOW, []
+    for i in range(n):
+        out.append(sysid_mod.SysIdSample(when, float(rooms[i]), 0.0, float(powers[i]), phases[i]))
+        if i < n - 1:
+            when += timedelta(hours=float(dt_arr[i]))
+    if bad_row is not None:
+        out[3].room_temp = bad_row
+    sid.samples = out
+    return sid
+
+
+def _sidD_cfg():
+    return ThermalParameters()
+
+
+def _sidD_full_solve_band():
+    # 3-parameter full solve whose unconstrained optimum is log UA = log(1e3): the iterate
+    # must stay projected onto the UA band's top, log(1e2). Calls _lm_solve directly (a
+    # full identify_slab fit runs unbounded under the mutant).
+    target = np.array([np.log(1e3), 0.0, 0.0])
+    x, _ = sysid_mod._lm_solve(lambda v: v - target, np.zeros(3))
+    return abs(float(x[0]) - sysid_mod.SLAB_LOG_UA_HI) < 1e-9
+
+
+def _sidD_single_clip():
+    # profiled 2-parameter solve with clip=(1, -5, 10) and optimum 20 at index 1: held at 10.
+    t = np.array([0.0, 20.0])
+    x, _ = sysid_mod._lm_solve(lambda v: v - t, np.zeros(2), clip=(1, -5.0, 10.0))
+    return abs(float(x[1]) - 10.0) < 1e-9
+
+
+def _sidD_no_uphill_step():
+    # residual atan(x) from x0=2: the first Gauss-Newton step overshoots to |x|~3.5 and raises
+    # the cost; one iteration may only return a point no worse than the start.
+    x0 = np.array([2.0])
+    start = float(np.arctan(x0) @ np.arctan(x0))
+    _, cost = sysid_mod._lm_solve(lambda v: np.arctan(v), x0, max_iter=1, clip=None)
+    return cost <= start
+
+
+def _sidD_six_samples_fit():
+    # 6 usable samples (1 settle, 2 step, 3 relax) is enough: the fit completes.
+    return _sidD_sid(n_settle=1, n_step=2, n_relax=3).identify_slab().completed is True
+
+
+def _sidD_five_samples_reason():
+    r = _sidD_sid(n_settle=1, n_step=2, n_relax=2).identify_slab()
+    return (not r.completed) and r.reason == "not enough samples"
+
+
+def _sidD_short_interval_is_gap():
+    # one 3.6 s interval (dt = 1e-3 h) on a 22-sample night is a cadence gap: refused.
+    d = np.full(21, 0.5)
+    d[5] = 1e-3
+    r = _sidD_sid(dts=d).identify_slab()
+    return (not r.completed) and r.reason.startswith("slab mode too slow")
+
+
+def _sidD_two_hour_interval_ok():
+    # one interval of exactly 2.0 h is not a cadence gap: the fit completes.
+    d = np.full(21, 0.5)
+    d[5] = 2.0
+    return _sidD_sid(dts=d).identify_slab().completed is True
+
+
+class _sidD_Stop(Exception):
+    pass
+
+
+def _sidD_zero_ua_prior():
+    # an arm-time UA prior of 0.0 still hands the solver three seeds whose residual is finite
+    # (the mutant's log(0) seed raises ValueError in the rollout). The solver is replaced by a
+    # recorder that evaluates the seed and stops: a full fit from the log(1e-3) seed runs
+    # unbounded under the sibling band-projection mutant 5104733d.
+    p = _sidD_cfg()
+    sid = _sidD_sid(prior=(0.0, float(p.room_thermal_mass)))
+    seen = []
+
+    def record(residual, x0, *a, **k):
+        v = residual(np.asarray(x0, float))
+        seen.append(bool(np.all(np.isfinite(x0))) and math.isfinite(float(v @ v)))
+        if len(seen) == 3:
+            raise _sidD_Stop()
+        return np.asarray(x0, float), float(v @ v)
+
+    real = sysid_mod._lm_solve
+    sysid_mod._lm_solve = record
+    try:
+        sid.identify_slab()
+    except _sidD_Stop:
+        pass
+    finally:
+        sysid_mod._lm_solve = real
+    return seen == [True, True, True]
+
+
+def _sidD_tiny_cr_prior():
+    # C_r prior 0.003 kWh/K puts every seed under the 1e-2 floor; published total capacity is
+    # slab 5.0 + 0.01 = 5.01 (mutant 5.001: a 1.8e-3 relative move; tolerance 1e-6 relative).
+    p = _sidD_cfg()
+    r = _sidD_sid(prior=(float(p.heat_loss_coefficient), 0.003)).identify_slab()
+    return r.completed and abs(r.thermal_mass_kwh_per_c - 5.01) / 5.01 < 1e-6
+
+
+def _sidD_overflow_row_reason():
+    # one room reading of 1e160 makes every multi-start cost non-finite: refused "fit failed"
+    # (the mutant keeps a non-finite tie and refuses on plausible bounds instead).
+    with np.errstate(all="ignore"):
+        r = _sidD_sid(bad_row=1e160).identify_slab()
+    return (not r.completed) and r.reason == "fit failed"
+
+
+def _sidD_safe(fn):
+    try:
+        with warnings.catch_warnings():
+            warnings.simplefilter("ignore")
+            return bool(fn())
+    except Exception:
+        return False
+
+
+def _sidD_pins() -> dict[str, bool]:
+    table = [
+        ("5104733d full-solve UA band projection (D3-wave-5104733df3085998)", _sidD_full_solve_band),
+        ("440c0a6d slab fit admits 6 samples (D3-wave-440c0a6d5ee72d19)", _sidD_six_samples_fit),
+        ("809e8d14 slab 5-sample refusal reason (D3-wave-809e8d14f04e1127)", _sidD_five_samples_reason),
+        ("0137ee1f slab 3.6 s interval is a gap (D3-wave-0137ee1f014fb759)", _sidD_short_interval_is_gap),
+        ("24aa39e8 slab 2.0 h interval admitted (D3-wave-24aa39e8c4c6d26a)", _sidD_two_hour_interval_ok),
+        ("ae8f8435 slab zero UA prior fits (D3-wave-ae8f84354933d191)", _sidD_zero_ua_prior),
+        ("9460d380 slab C_r seed floor capacity (D3-wave-9460d3802a8903d6)", _sidD_tiny_cr_prior),
+        ("de6bbadf slab non-finite night fit failed (D3-wave-de6bbadf1499bae9)", _sidD_overflow_row_reason),
+        ("373207a8 _lm_solve single-parameter clip (D3-wave-373207a8e12c37c5)", _sidD_single_clip),
+        ("291748b4 _lm_solve rejects uphill step (D3-wave-291748b42a54c1f6)", _sidD_no_uphill_step),
+    ]
+    return {name: _sidD_safe(fn) for name, fn in table}
+
+
 # >>> R11-D3-PINS-solver D
 def _solver_safe(fn):
     try:
@@ -2929,6 +3858,9 @@ def main() -> int:
         R.check(f"R11-D3-PINS-money {name}", ok)
     for name, ok in _hold_hour_pins().items():
         R.check(f"R11-SEAM-inputs-freshness hold_current_hour: {name}", ok)
+    for part in (_sidA1_pins, _sidA2_pins, _sidB_pins, _sidC_pins, _sidD_pins):
+        for name, ok in part().items():
+            R.check(f"R11-D3-PINS-sysid {name}", ok)
     for name, ok in _solver_pins_D().items():
         R.check(f"R11-D3-PINS-solver {name}", ok)
     for name, ok in _solver_pins_B().items():
diff --git a/tests/mutation_ledger/killed_by/sysid.py/@module.CONST.745545cd.json b/tests/mutation_ledger/killed_by/sysid.py/@module.CONST.745545cd.json
new file mode 100644
index 0000000000..c4139c6e52
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/@module.CONST.745545cd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:<module> CONST 745545cd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "FAST_MODE_SETTLE_TAUS = 3.0",
+  "reason": "Recorded by `mutation_table.py --anchor`: CONST (`FAST_MODE_SETTLE_TAUS = 6.0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.1dc96d9b.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.1dc96d9b.json
new file mode 100644
index 0000000000..15450e1f4c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._size_step_power.GUARD_OFF.1dc96d9b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._size_step_power GUARD_OFF 1dc96d9b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    if fits(q, bound):",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.CLAMP_DROP.016f09c9.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.CLAMP_DROP.016f09c9.json
new file mode 100644
index 0000000000..7c06486ccd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.CLAMP_DROP.016f09c9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._slab_outcome CLAMP_DROP 016f09c9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        gains_kw = float(np.clip(gains_kw, 0.0, 2.0))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`gains_kw = float((gains_kw))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.GUARD_OFF.0e512205.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.GUARD_OFF.0e512205.json
new file mode 100644
index 0000000000..7bbc98aa9f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._slab_outcome.GUARD_OFF.0e512205.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._slab_outcome GUARD_OFF 0e512205",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if refusal is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.628390f0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.628390f0.json
new file mode 100644
index 0000000000..d182515bcc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.628390f0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._unadoptable CMP_BOUND 628390f0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if hw <= UA_ADOPTION_HALFWIDTH_BAR:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if hw < UA_ADOPTION_HALFWIDTH_BAR:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.9330e956.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.9330e956.json
new file mode 100644
index 0000000000..7bf1f88299
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification._unadoptable.CMP_BOUND.9330e956.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._unadoptable CMP_BOUND 9330e956",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            or self._baseline_temp is None or not 1e-3 < dt <= 2.0",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`or self._baseline_temp is None or not 1e-3 < dt < 2.0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.7c0715b8.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.7c0715b8.json
new file mode 100644
index 0000000000..e8417e096e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.7c0715b8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CLAMP_DROP 7c0715b8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        prior_sd = 0.5 / max(self.config.thermal_mass_prior, 0.1)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`prior_sd = 0.5 / (self.config.thermal_mass_prior)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.bea40588.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.bea40588.json
new file mode 100644
index 0000000000..5183548452
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.bea40588.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CLAMP_DROP bea40588",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        k_hat = max(float(pass1[0]), 0.0)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`k_hat = (float(pass1[0]))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.e8d1b88d.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.e8d1b88d.json
new file mode 100644
index 0000000000..f63cbd8f33
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CLAMP_DROP.e8d1b88d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CLAMP_DROP e8d1b88d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            gains_kw = float(np.clip(gains_kw, 0.0, 2.0))",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`gains_kw = float((gains_kw))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.1c5445b4.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.1c5445b4.json
new file mode 100644
index 0000000000..18a44faf53
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.1c5445b4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 1c5445b4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (0.1 < tau <= 200.0) or not (0.01 <= ua <= 5.0):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.20f2f43d.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.20f2f43d.json
new file mode 100644
index 0000000000..4f8b9eb3e1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.20f2f43d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 20f2f43d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if rank < 2:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if rank <= 2:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.3e0642e4.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.3e0642e4.json
new file mode 100644
index 0000000000..6c1922ae1c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.3e0642e4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 3e0642e4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(rows) < 5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(rows) <= 5:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.7025e9c1.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.7025e9c1.json
new file mode 100644
index 0000000000..77396dd379
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.7025e9c1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 7025e9c1",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if abs(den) > 1e-6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if abs(den) >= 1e-6:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.8acc76b0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.8acc76b0.json
new file mode 100644
index 0000000000..2674813249
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.8acc76b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 8acc76b0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(usable) < 6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(usable) <= 6:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.9b28838f.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.9b28838f.json
new file mode 100644
index 0000000000..41e948d56b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.9b28838f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 9b28838f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            and abs(drift_c_per_h) < self.config.sensor_drift_prior_c_per_h",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`and abs(drift_c_per_h) <= self.config.sensor_drift_prior_c_per_h`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.d2773033.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.d2773033.json
new file mode 100644
index 0000000000..fe3c71ea9f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.d2773033.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND d2773033",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if dt_h <= 1e-3 or dt_h > 2.0:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if dt_h < 1e-3 or dt_h > 2.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.dbfdf84b.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.dbfdf84b.json
new file mode 100644
index 0000000000..37d755b971
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.dbfdf84b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND dbfdf84b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if not (-0.5 <= gains_kw <= 2.0):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (-0.5 < gains_kw <= 2.0):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e0931a59.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e0931a59.json
new file mode 100644
index 0000000000..259f1b724d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e0931a59.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND e0931a59",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if drift_c_per_h is not None and a.shape[1] >= 4:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if drift_c_per_h is not None and a.shape[1] > 4:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e99b2bc2.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e99b2bc2.json
new file mode 100644
index 0000000000..f5b02fd177
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.CMP_BOUND.e99b2bc2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND e99b2bc2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(d2_all) >= 3:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(d2_all) > 3:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.20f2f43d.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.20f2f43d.json
new file mode 100644
index 0000000000..5a33fb06de
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.20f2f43d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF 20f2f43d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if rank < 2:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.3e0642e4.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.3e0642e4.json
new file mode 100644
index 0000000000..7188f4bf8a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.3e0642e4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF 3e0642e4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(rows) < 5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.8ea824b2.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.8ea824b2.json
new file mode 100644
index 0000000000..0b1412a5df
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.8ea824b2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF 8ea824b2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if h_prev <= 1e-6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.9304334f.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.9304334f.json
new file mode 100644
index 0000000000..c70931a285
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify.GUARD_OFF.9304334f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify GUARD_OFF 9304334f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if drift_c_per_h is not None:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.6ca2df8a.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.6ca2df8a.json
new file mode 100644
index 0000000000..4a04e0957e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.6ca2df8a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CLAMP_DROP 6ca2df8a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    np.log(max(ua0, 1e-3)),",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`np.log((ua0)),`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.73b72613.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.73b72613.json
new file mode 100644
index 0000000000..96f30081a0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CLAMP_DROP.73b72613.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CLAMP_DROP 73b72613",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    np.log(max(cr0 * mult, 1e-2)),",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`np.log((cr0 * mult)),`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.21c9402c.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.21c9402c.json
new file mode 100644
index 0000000000..3075e8e222
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.21c9402c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CMP_BOUND 21c9402c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if cost < best_cost:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if cost <= best_cost:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.8acc76b0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.8acc76b0.json
new file mode 100644
index 0000000000..2532097d3b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.8acc76b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CMP_BOUND 8acc76b0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(usable) < 6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(usable) <= 6:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.d0694ab6.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.d0694ab6.json
new file mode 100644
index 0000000000..cb39c7ac06
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.CMP_BOUND.d0694ab6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab CMP_BOUND d0694ab6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if bool(np.any((dts <= 1e-3) | (dts > 2.0))):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if bool(np.any((dts < 1e-3) | (dts > 2.0))):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.GUARD_OFF.8acc76b0.json b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.GUARD_OFF.8acc76b0.json
new file mode 100644
index 0000000000..a913de8e2f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/SystemIdentification.identify_slab.GUARD_OFF.8acc76b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify_slab GUARD_OFF 8acc76b0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if len(usable) < 6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.BOOLOP.32465940.json b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.BOOLOP.32465940.json
new file mode 100644
index 0000000000..633024561f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.BOOLOP.32465940.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_lm_solve BOOLOP 32465940",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if np.isfinite(next_cost) and next_cost < cost:",
+  "reason": "Recorded by `mutation_table.py --anchor`: BOOLOP (`if np.isfinite(next_cost) or next_cost < cost:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CLAMP_DROP.32da5ad4.json b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CLAMP_DROP.32da5ad4.json
new file mode 100644
index 0000000000..22bf90ff93
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CLAMP_DROP.32da5ad4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_lm_solve CLAMP_DROP 32da5ad4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    np.clip(candidate[clip[0]], clip[1], clip[2])",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`(candidate[clip[0]])`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.cd9b1eb9.json b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.cd9b1eb9.json
new file mode 100644
index 0000000000..d5c5a616cf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_lm_solve.CMP_BOUND.cd9b1eb9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_lm_solve CMP_BOUND cd9b1eb9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if x.size >= 3:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if x.size > 3:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.501fd0e7.json b/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.501fd0e7.json
new file mode 100644
index 0000000000..8388e3ed0f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.CMP_BOUND.501fd0e7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_one_state_ua_halfwidth CMP_BOUND 501fd0e7",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if solution.shape[0] >= 4:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if solution.shape[0] > 4:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.501fd0e7.json b/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.501fd0e7.json
new file mode 100644
index 0000000000..dd02042c75
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_one_state_ua_halfwidth.GUARD_OFF.501fd0e7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_one_state_ua_halfwidth GUARD_OFF 501fd0e7",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if solution.shape[0] >= 4:",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.ae78329c.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.ae78329c.json
new file mode 100644
index 0000000000..df3c143e9e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.CMP_BOUND.ae78329c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_refusal CMP_BOUND ae78329c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (0.1 < tau <= 200.0) or not (0.01 <= ua <= 5.0):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.GUARD_OFF.ae78329c.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.GUARD_OFF.ae78329c.json
new file mode 100644
index 0000000000..ed7eff9de9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_slab_refusal.GUARD_OFF.ae78329c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_refusal GUARD_OFF ae78329c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (0.1 <= tau <= 200.0) or not (0.01 <= ua <= 5.0):",
+  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_slab_series.CMP_BOUND.9cd2a896.json b/tests/mutation_ledger/killed_by/sysid.py/_slab_series.CMP_BOUND.9cd2a896.json
new file mode 100644
index 0000000000..cf644b7c5b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_slab_series.CMP_BOUND.9cd2a896.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_slab_series CMP_BOUND 9cd2a896",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if len(dts) < 5:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if len(dts) <= 5:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/_valve_regulates.CMP_BOUND.5aed2efd.json b/tests/mutation_ledger/killed_by/sysid.py/_valve_regulates.CMP_BOUND.5aed2efd.json
new file mode 100644
index 0000000000..77c702624c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/_valve_regulates.CMP_BOUND.5aed2efd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:_valve_regulates CMP_BOUND 5aed2efd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return _held_state(model, observed, outdoor).buffer_tank_temperature >= flow - 0.01",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`return _held_state(model, observed, outdoor).buffer_tank_temperature > flow - 0.01`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/adoption_decision.CMP_BOUND.1b70e91e.json b/tests/mutation_ledger/killed_by/sysid.py/adoption_decision.CMP_BOUND.1b70e91e.json
new file mode 100644
index 0000000000..05c1be348c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/adoption_decision.CMP_BOUND.1b70e91e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:adoption_decision CMP_BOUND 1b70e91e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not base_u > 1e-6:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not base_u >= 1e-6:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_identifiability.CMP_BOUND.72abb7dd.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_identifiability.CMP_BOUND.72abb7dd.json
new file mode 100644
index 0000000000..30ca1aa6de
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_identifiability.CMP_BOUND.72abb7dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_identifiability CMP_BOUND 72abb7dd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (c_r > 1e-9 and c_s > 1e-9 and k_s >= 1e-9):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CLAMP_DROP.b592c18f.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CLAMP_DROP.b592c18f.json
new file mode 100644
index 0000000000..7ae0399952
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CLAMP_DROP.b592c18f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_one_state_identifiability CLAMP_DROP b592c18f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    settle_band = min(config.settle_hours, config.step_hours, config.relax_hours)",
+  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`settle_band = (config.settle_hours)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.bf407db9.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.bf407db9.json
new file mode 100644
index 0000000000..4b4483b8a5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.bf407db9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_one_state_identifiability CMP_BOUND bf407db9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if FAST_MODE_SETTLE_TAUS * tau_fast <= settle_band:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if FAST_MODE_SETTLE_TAUS * tau_fast < settle_band:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.f4619cef.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.f4619cef.json
new file mode 100644
index 0000000000..b5ce213865
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_one_state_identifiability.CMP_BOUND.f4619cef.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_one_state_identifiability CMP_BOUND f4619cef",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band > 1e-9:",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9) or not settle_band >= 1e-9:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sysid.py/slab_mode_tau_fast.CMP_BOUND.72abb7dd.json b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_tau_fast.CMP_BOUND.72abb7dd.json
new file mode 100644
index 0000000000..988f15c4e6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sysid.py/slab_mode_tau_fast.CMP_BOUND.72abb7dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sysid.py:slab_mode_tau_fast CMP_BOUND 72abb7dd",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not (c_r > 1e-9 and c_s > 1e-9 and k_s > 1e-9):",
+  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if not (c_r > 1e-9 and c_s > 1e-9 and k_s >= 1e-9):`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
