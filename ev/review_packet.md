# Review packet #4224
head: 22aa8f592e078a37e0239d2b0ab40b19a8cd288a
base: 9fcab2c0e8157314b64b189c7b084859d300a86b

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=149822483052 success
arch-score / arch-score id=149818329190 success
budget-raise-gate / budget-raise-gate id=149818329127 success
cancel-superseded id=149817400943 success
codeql / Analyze (actions) id=149818329262 success
codeql / Analyze (javascript-typescript) id=149818329268 success
codeql / Analyze (python) id=149818329280 success
governance / env-matrix id=149818329226 success
governance / instrument-self-tests id=149818329220 in_progress
governance / policy-docs id=149818329207 success
governance / record id=149818330761 skipped
governance / wave-script id=149818329170 success
hassfest / hassfest id=149818329181 success
kernel-points id=149818330909 skipped
prelude id=149817400503 success
tests / arch-instrument id=149824183120 in_progress
tests / briefs id=149818329227 success
tests / browser id=149824183199 success
tests / closure-scope id=149818329166 success
tests / closures id=149824183231 in_progress
tests / coverage id=149824183139 in_progress
tests / fast (3.14, 1/4) id=149824183271 in_progress
tests / fast (3.14, 2/4) id=149824183156 in_progress
tests / fast (3.14, 3/4) id=149824183203 success
tests / fast (3.14, 4/4) id=149824183243 success
tests / mutation id=149818329216 in_progress
tests / nightly-ha id=149824185100 skipped
tests / nightly-status id=149818329156 failure
tests / replay id=149824183148 in_progress
tests / typing id=149824183138 success
validate / validate-hacs id=149818329125 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4224's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 149818329220: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
NOTE body item 17f962ff: dismissed:no combi hot-water leg is priced as a candidate, so a learned combi minimum has no reader
NOTE body item c023c0c2: dismissed:a reader-wide behaviour the reader's docstring records, not reached only by this change
NOTE body item dcda829e: dismissed:a new production module imported by a widely read one is re-recorded once, as gate-scoping.md states
NOTE body item d10125a4: dismissed:the refusal is the tool's stated behaviour; recorded so a later seat holds HEAD still for the run
NOTE body item c8647030: dismissed:the fire prompt is the seat's binding setup text and the author name changes no code
CARRY-AUDIT: 5 finding item(s): 5 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I dev/audit/harnesses/dhw_short_charge.py series dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json
             `dev/audit/harnesses/dhw_short_charge.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 dev/audit/harnesses/dhw_approach_learned.py learned
             `dev/audit/harnesses/dhw_approach_learned.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 dev/audit/harnesses/dhw_approach_learned.py learned --tick
             `dev/audit/harnesses/dhw_approach_learned.py` is in the tree at this head
  ok         tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/comment_ratchet.py
             `tests/comment_ratchet.py` is in the tree at this head

FIGURES: 6 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/@module.CONST.00f087f3.json b/tests/mutation_ledger/killed_by/dhw_approach.py/@module.CONST.00f087f3.json
new file mode 100644
index 0000000000..214e8d3907
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/@module.CONST.00f087f3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:<module> CONST 00f087f3",
+  "killed_by": "tests/features_plan.py",
+  "old": "WINDOW = 10",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`WINDOW = 20`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/@module.CONST.653fa73e.json b/tests/mutation_ledger/killed_by/dhw_approach.py/@module.CONST.653fa73e.json
new file mode 100644
index 0000000000..7f6d596ac7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/@module.CONST.653fa73e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:<module> CONST 653fa73e",
+  "killed_by": "tests/features_plan.py",
+  "old": "GATE_KEPT = 3",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`GATE_KEPT = 6`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/@module.CONST.be084ea1.json b/tests/mutation_ledger/killed_by/dhw_approach.py/@module.CONST.be084ea1.json
new file mode 100644
index 0000000000..e0817fb57a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/@module.CONST.be084ea1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:<module> CONST be084ea1",
+  "killed_by": "tests/features_plan.py",
+  "old": "_MINUTES_MAX = 1440.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`_MINUTES_MAX = 2880.0`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.book_leg.BOOLOP.7578a385.json b/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.book_leg.BOOLOP.7578a385.json
new file mode 100644
index 0000000000..c0261f9cc0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.book_leg.BOOLOP.7578a385.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:Approach.book_leg BOOLOP 7578a385",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if not passed and minutes < served:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not passed or minutes < served:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=9."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.book_leg.CMP_BOUND.50e561b2.json b/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.book_leg.CMP_BOUND.50e561b2.json
new file mode 100644
index 0000000000..481bcfa277
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.book_leg.CMP_BOUND.50e561b2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:Approach.book_leg CMP_BOUND 50e561b2",
+  "killed_by": "tests/features_plan.py",
+  "old": "        self.raised = self.raised or self.minutes > 0.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`self.raised = self.raised or self.minutes >= 0.0`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.book_leg.CMP_BOUND.7578a385.json b/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.book_leg.CMP_BOUND.7578a385.json
new file mode 100644
index 0000000000..74c3add17c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.book_leg.CMP_BOUND.7578a385.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:Approach.book_leg CMP_BOUND 7578a385",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if not passed and minutes < served:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not passed and minutes <= served:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.book_leg.GUARD_OFF.7578a385.json b/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.book_leg.GUARD_OFF.7578a385.json
new file mode 100644
index 0000000000..f563c06544
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.book_leg.GUARD_OFF.7578a385.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:Approach.book_leg GUARD_OFF 7578a385",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if not passed and minutes < served:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.from_stored.CMP_BOUND.d42bc35d.json b/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.from_stored.CMP_BOUND.d42bc35d.json
new file mode 100644
index 0000000000..22d95e3566
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.from_stored.CMP_BOUND.d42bc35d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:Approach.from_stored CMP_BOUND d42bc35d",
+  "killed_by": "tests/features_plan.py",
+  "old": "                and isinstance(raw[\"samples\"], list) and len(raw[\"samples\"]) <= WINDOW",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`and isinstance(raw[\"samples\"], list) and len(raw[\"samples\"]) < WINDOW`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.from_stored.RETURN_DEL.64c800ae.json b/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.from_stored.RETURN_DEL.64c800ae.json
new file mode 100644
index 0000000000..988ad1f63b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/Approach.from_stored.RETURN_DEL.64c800ae.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:Approach.from_stored RETURN_DEL 64c800ae",
+  "killed_by": "tests/features_plan.py",
+  "old": "        return cls(tuple(Sample(float(m), p, f) for m, p, f in raw[\"samples\"]), raw[\"raised\"], raw[\"short\"])",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/_sample.CMP_BOUND.52d2bc9d.json b/tests/mutation_ledger/killed_by/dhw_approach.py/_sample.CMP_BOUND.52d2bc9d.json
new file mode 100644
index 0000000000..47e0a8591f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/_sample.CMP_BOUND.52d2bc9d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:_sample CMP_BOUND 52d2bc9d",
+  "killed_by": "tests/features_plan.py",
+  "old": "            and not isinstance(row[0], bool) and math.isfinite(row[0]) and 0.0 < row[0] <= _MINUTES_MAX",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`and not isinstance(row[0], bool) and math.isfinite(row[0]) and 0.0 <= row[0] <= _MINUTES_MAX`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/_tally.CMP_BOUND.20b05b7e.json b/tests/mutation_ledger/killed_by/dhw_approach.py/_tally.CMP_BOUND.20b05b7e.json
new file mode 100644
index 0000000000..b2447e6bd0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/_tally.CMP_BOUND.20b05b7e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:_tally CMP_BOUND 20b05b7e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= _TALLY_MAX",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return isinstance(value, int) and not isinstance(value, bool) and 0 < value <= _TALLY_MAX`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/estimate.CLAMP_DROP.2d712871.json b/tests/mutation_ledger/killed_by/dhw_approach.py/estimate.CLAMP_DROP.2d712871.json
new file mode 100644
index 0000000000..783d0bb24f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/estimate.CLAMP_DROP.2d712871.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:estimate CLAMP_DROP 2d712871",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return float(min(km_median(samples), LEG_MIN_MAX_MINUTES))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return float((km_median(samples)))`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/estimate.CMP_BOUND.e6bf087c.json b/tests/mutation_ledger/killed_by/dhw_approach.py/estimate.CMP_BOUND.e6bf087c.json
new file mode 100644
index 0000000000..41c19d4b47
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/estimate.CMP_BOUND.e6bf087c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:estimate CMP_BOUND e6bf087c",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if len(samples) < GATE_KEPT or not (raised or any(s.passed for s in samples)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if len(samples) <= GATE_KEPT or not (raised or any(s.passed for s in samples)):`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/estimate.GUARD_OFF.e6bf087c.json b/tests/mutation_ledger/killed_by/dhw_approach.py/estimate.GUARD_OFF.e6bf087c.json
new file mode 100644
index 0000000000..9424026540
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/estimate.GUARD_OFF.e6bf087c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:estimate GUARD_OFF e6bf087c",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if len(samples) < GATE_KEPT or not (raised or any(s.passed for s in samples)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/estimate.RETURN_DEL.2d712871.json b/tests/mutation_ledger/killed_by/dhw_approach.py/estimate.RETURN_DEL.2d712871.json
new file mode 100644
index 0000000000..0d39d83a1d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/estimate.RETURN_DEL.2d712871.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:estimate RETURN_DEL 2d712871",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return float(min(km_median(samples), LEG_MIN_MAX_MINUTES))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.BOOLOP.4c3e5576.json b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.BOOLOP.4c3e5576.json
new file mode 100644
index 0000000000..3ffc32da11
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.BOOLOP.4c3e5576.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:km_median BOOLOP 4c3e5576",
+  "killed_by": "tests/features_plan.py",
+  "old": "        events = sum(1 for s in samples if s.passed and s.minutes == t)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`events = sum(1 for s in samples if s.passed or s.minutes == t)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.BOOLOP.8e0b7f53.json b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.BOOLOP.8e0b7f53.json
new file mode 100644
index 0000000000..8b9a754217
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.BOOLOP.8e0b7f53.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:km_median BOOLOP 8e0b7f53",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if survival == half and i + 1 < len(times):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if survival == half or i + 1 < len(times):`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.CMP_BOUND.2a1a62cf.json b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.CMP_BOUND.2a1a62cf.json
new file mode 100644
index 0000000000..c653615362
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.CMP_BOUND.2a1a62cf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:km_median CMP_BOUND 2a1a62cf",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if survival < half:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if survival <= half:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.CMP_BOUND.8e0b7f53.json b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.CMP_BOUND.8e0b7f53.json
new file mode 100644
index 0000000000..d2e979da9b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.CMP_BOUND.8e0b7f53.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:km_median CMP_BOUND 8e0b7f53",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if survival == half and i + 1 < len(times):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if survival == half and i + 1 <= len(times):`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.CMP_BOUND.e5bf071e.json b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.CMP_BOUND.e5bf071e.json
new file mode 100644
index 0000000000..1bc20c8ced
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.CMP_BOUND.e5bf071e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:km_median CMP_BOUND e5bf071e",
+  "killed_by": "tests/features_plan.py",
+  "old": "        survival *= 1 - Fraction(events, sum(1 for s in samples if s.minutes >= t))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`survival *= 1 - Fraction(events, sum(1 for s in samples if s.minutes > t))`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.GUARD_OFF.2a1a62cf.json b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.GUARD_OFF.2a1a62cf.json
new file mode 100644
index 0000000000..1fcb71ee8d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.GUARD_OFF.2a1a62cf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:km_median GUARD_OFF 2a1a62cf",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if survival < half:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.GUARD_OFF.8e0b7f53.json b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.GUARD_OFF.8e0b7f53.json
new file mode 100644
index 0000000000..d791657024
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.GUARD_OFF.8e0b7f53.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:km_median GUARD_OFF 8e0b7f53",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if survival == half and i + 1 < len(times):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.RETURN_DEL.532589d0.json b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.RETURN_DEL.532589d0.json
new file mode 100644
index 0000000000..f500a1ec94
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/km_median.RETURN_DEL.532589d0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:km_median RETURN_DEL 532589d0",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return max((s.minutes for s in samples), default=0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.CLAMP_DROP.d6ccfff5.json b/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.CLAMP_DROP.d6ccfff5.json
new file mode 100644
index 0000000000..2a9e92179d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.CLAMP_DROP.d6ccfff5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:passed_minutes CLAMP_DROP d6ccfff5",
+  "killed_by": "tests/features_plan.py",
+  "old": "    minutes = (max(supply_at, tank_at) - ep.at).total_seconds() / 60.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`minutes = ((supply_at) - ep.at).total_seconds() / 60.0`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.CMP_BOUND.41ff5ef1.json b/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.CMP_BOUND.41ff5ef1.json
new file mode 100644
index 0000000000..8082c10d83
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.CMP_BOUND.41ff5ef1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:passed_minutes CMP_BOUND 41ff5ef1",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if supply_c is None or tank_c is None or supply_c <= tank_c:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if supply_c is None or tank_c is None or supply_c < tank_c:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.CMP_BOUND.530f445f.json b/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.CMP_BOUND.530f445f.json
new file mode 100644
index 0000000000..da9c95bc16
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.CMP_BOUND.530f445f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:passed_minutes CMP_BOUND 530f445f",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return minutes if minutes > 0.0 else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return minutes if minutes >= 0.0 else None`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.GUARD_OFF.41ff5ef1.json b/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.GUARD_OFF.41ff5ef1.json
new file mode 100644
index 0000000000..595f77c93b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.GUARD_OFF.41ff5ef1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:passed_minutes GUARD_OFF 41ff5ef1",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if supply_c is None or tank_c is None or supply_c <= tank_c:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.GUARD_OFF.50843624.json b/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.GUARD_OFF.50843624.json
new file mode 100644
index 0000000000..e004659338
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.GUARD_OFF.50843624.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:passed_minutes GUARD_OFF 50843624",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if supply_at is None or tank_at is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.RETURN_DEL.530f445f.json b/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.RETURN_DEL.530f445f.json
new file mode 100644
index 0000000000..ec0c349674
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/passed_minutes.RETURN_DEL.530f445f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:passed_minutes RETURN_DEL 530f445f",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return minutes if minutes > 0.0 else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/source_stamp.CMP_BOUND.635917c8.json b/tests/mutation_ledger/killed_by/dhw_approach.py/source_stamp.CMP_BOUND.635917c8.json
new file mode 100644
index 0000000000..0cd1c59602
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/source_stamp.CMP_BOUND.635917c8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:source_stamp CMP_BOUND 635917c8",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if age_minutes is None or not math.isfinite(age_minutes) or age_minutes < 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if age_minutes is None or not math.isfinite(age_minutes) or age_minutes <= 0.0:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/source_stamp.GUARD_OFF.0e98c6dd.json b/tests/mutation_ledger/killed_by/dhw_approach.py/source_stamp.GUARD_OFF.0e98c6dd.json
new file mode 100644
index 0000000000..71d2bba1c6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/source_stamp.GUARD_OFF.0e98c6dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:source_stamp GUARD_OFF 0e98c6dd",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not polls:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/source_stamp.GUARD_OFF.635917c8.json b/tests/mutation_ledger/killed_by/dhw_approach.py/source_stamp.GUARD_OFF.635917c8.json
new file mode 100644
index 0000000000..e455d1dbd0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/source_stamp.GUARD_OFF.635917c8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:source_stamp GUARD_OFF 635917c8",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if age_minutes is None or not math.isfinite(age_minutes) or age_minutes < 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_approach.py/source_stamp.RETURN_DEL.0e34b125.json b/tests/mutation_ledger/killed_by/dhw_approach.py/source_stamp.RETURN_DEL.0e34b125.json
new file mode 100644
index 0000000000..1ac1c22acd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_approach.py/source_stamp.RETURN_DEL.0e34b125.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_approach.py:source_stamp RETURN_DEL 0e34b125",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return when - timedelta(minutes=age_minutes)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/entry_rule.CLAMP_DROP.ba9ea1f1.json b/tests/mutation_ledger/killed_by/duty_legs.py/entry_rule.CLAMP_DROP.ba9ea1f1.json
new file mode 100644
index 0000000000..ffb5ce0a6c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/entry_rule.CLAMP_DROP.ba9ea1f1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:entry_rule CLAMP_DROP ba9ea1f1",
+  "killed_by": "tests/features_plan.py",
+  "old": "                          dhw_min=leg_minimum(max(dhw_min, approach)) if dhw_min > 0.0 else 0.0, before=before,",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`dhw_min=leg_minimum((dhw_min)) if dhw_min > 0.0 else 0.0, before=before,`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/entry_rule.CMP_BOUND.ba9ea1f1.json b/tests/mutation_ledger/killed_by/duty_legs.py/entry_rule.CMP_BOUND.ba9ea1f1.json
new file mode 100644
index 0000000000..3417a7eb60
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/entry_rule.CMP_BOUND.ba9ea1f1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:entry_rule CMP_BOUND ba9ea1f1",
+  "killed_by": "tests/features_plan.py",
+  "old": "                          dhw_min=leg_minimum(max(dhw_min, approach)) if dhw_min > 0.0 else 0.0, before=before,",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`dhw_min=leg_minimum(max(dhw_min, approach)) if dhw_min >= 0.0 else 0.0, before=before,`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.from_record.RETURN_DEL.2c023f13.json b/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.from_record.RETURN_DEL.2c023f13.json
new file mode 100644
index 0000000000..8fd26d321e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.from_record.RETURN_DEL.2c023f13.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:DutySwitchLearner.from_record RETURN_DEL 2c023f13",
+  "killed_by": "tests/features_plan.py",
+  "old": "            return cls({name: Direction.from_row(rows[name]) for name in DIRECTIONS}, approach=approach)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.from_record.RETURN_DEL.ccad0325.json b/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.from_record.RETURN_DEL.ccad0325.json
deleted file mode 100644
index 1a054727c9..0000000000
--- a/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.from_record.RETURN_DEL.ccad0325.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:DutySwitchLearner.from_record RETURN_DEL ccad0325",
-  "killed_by": "tests/features.py",
-  "old": "            return cls({name: Direction.from_row(rows[name]) for name in DIRECTIONS})",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.published.GUARD_OFF.62cf7e75.json b/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.published.GUARD_OFF.62cf7e75.json
new file mode 100644
index 0000000000..8f96cfcfa3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.published.GUARD_OFF.62cf7e75.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:DutySwitchLearner.published GUARD_OFF 62cf7e75",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if not self.approach.empty:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.stored_record.GUARD_OFF.62cf7e75.json b/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.stored_record.GUARD_OFF.62cf7e75.json
new file mode 100644
index 0000000000..fbf08812c3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.stored_record.GUARD_OFF.62cf7e75.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:DutySwitchLearner.stored_record GUARD_OFF 62cf7e75",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if not self.approach.empty:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.stored_record.RETURN_DEL.60cc1b2a.json b/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.stored_record.RETURN_DEL.60cc1b2a.json
new file mode 100644
index 0000000000..e10e871450
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/DutySwitchLearner.stored_record.RETURN_DEL.60cc1b2a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:DutySwitchLearner.stored_record RETURN_DEL 60cc1b2a",
+  "killed_by": "tests/features_plan.py",
+  "old": "        return record",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/SwitchContext.approach_void.RETURN_DEL.66d1c4ae.json b/tests/mutation_ledger/killed_by/duty_switch.py/SwitchContext.approach_void.RETURN_DEL.66d1c4ae.json
new file mode 100644
index 0000000000..f1a47dba1d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/SwitchContext.approach_void.RETURN_DEL.66d1c4ae.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:SwitchContext.approach_void RETURN_DEL 66d1c4ae",
+  "killed_by": "tests/features_plan.py",
+  "old": "        return self.combi or self.void_cause() not in (None, \"feedback_loop\")",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_approach_pass.GUARD_OFF.64377c4e.json b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_pass.GUARD_OFF.64377c4e.json
new file mode 100644
index 0000000000..0762376aa2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_pass.GUARD_OFF.64377c4e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_approach_pass GUARD_OFF 64377c4e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if minutes is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_approach_pass.GUARD_OFF.91ff7ba0.json b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_pass.GUARD_OFF.91ff7ba0.json
new file mode 100644
index 0000000000..133be0fab5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_pass.GUARD_OFF.91ff7ba0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_approach_pass GUARD_OFF 91ff7ba0",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if ep is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_approach_pass.GUARD_OFF.e74cb772.json b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_pass.GUARD_OFF.e74cb772.json
new file mode 100644
index 0000000000..0cee191003
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_pass.GUARD_OFF.e74cb772.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_approach_pass GUARD_OFF e74cb772",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if ctx.approach_void():",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.BOOLOP.b7047921.json b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.BOOLOP.b7047921.json
new file mode 100644
index 0000000000..c1c4f5d2be
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.BOOLOP.b7047921.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_approach_write BOOLOP b7047921",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if ep is not None and new != pump_mode.MODE_DHW:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if ep is not None or new != pump_mode.MODE_DHW:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.CMP_BOUND.1d1320bb.json b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.CMP_BOUND.1d1320bb.json
new file mode 100644
index 0000000000..d8cd9fe022
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.CMP_BOUND.1d1320bb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_approach_write CMP_BOUND 1d1320bb",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if (entering and rec.served_dhw_min > 0.0 and not ctx.approach_void() and ctx.supply_c is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if (entering and rec.served_dhw_min >= 0.0 and not ctx.approach_void() and ctx.supply_c is not None`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.CMP_BOUND.8e8eba3a.json b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.CMP_BOUND.8e8eba3a.json
new file mode 100644
index 0000000000..0123f3fc2c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.CMP_BOUND.8e8eba3a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_approach_write CMP_BOUND 8e8eba3a",
+  "killed_by": "tests/features_plan.py",
+  "old": "            and ctx.tank_c is not None and ctx.supply_c < ctx.tank_c):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`and ctx.tank_c is not None and ctx.supply_c <= ctx.tank_c):`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.CMP_BOUND.ee541bc5.json b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.CMP_BOUND.ee541bc5.json
new file mode 100644
index 0000000000..e286fc8280
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.CMP_BOUND.ee541bc5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_approach_write CMP_BOUND ee541bc5",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if minutes >= 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if minutes > 0.0:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.GUARD_OFF.b7047921.json b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.GUARD_OFF.b7047921.json
new file mode 100644
index 0000000000..48cd6842f9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.GUARD_OFF.b7047921.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_approach_write GUARD_OFF b7047921",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if ep is not None and new != pump_mode.MODE_DHW:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.GUARD_OFF.ee541bc5.json b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.GUARD_OFF.ee541bc5.json
new file mode 100644
index 0000000000..2e0ecb4a30
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_approach_write.GUARD_OFF.ee541bc5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_approach_write GUARD_OFF ee541bc5",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if minutes >= 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_polls.BOOLOP.fb942347.json b/tests/mutation_ledger/killed_by/duty_switch.py/_polls.BOOLOP.fb942347.json
new file mode 100644
index 0000000000..36eaddbe7f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_polls.BOOLOP.fb942347.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_polls BOOLOP fb942347",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return entity_id is not None and source_polls(reader.hass, entity_id, reader.hass.states.get(entity_id))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return entity_id is not None or source_polls(reader.hass, entity_id, reader.hass.states.get(entity_id))`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_polls.RETURN_DEL.fb942347.json b/tests/mutation_ledger/killed_by/duty_switch.py/_polls.RETURN_DEL.fb942347.json
new file mode 100644
index 0000000000..26505b19b9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_polls.RETURN_DEL.fb942347.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_polls RETURN_DEL fb942347",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return entity_id is not None and source_polls(reader.hass, entity_id, reader.hass.states.get(entity_id))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.99a5538e.json b/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.6b0b194f.json
similarity index 80%
rename from tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.99a5538e.json
rename to tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.6b0b194f.json
index c994f92111..1f482dad8f 100644
--- a/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.99a5538e.json
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.6b0b194f.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:leg_rule RETURN_DEL 99a5538e",
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:leg_rule RETURN_DEL 6b0b194f",
   "killed_by": "tests/features_plan.py",
-  "old": "    return duty_legs.entry_rule(split, cfg, rec.solve_before, rec.solve_stopped)",
+  "old": "    return duty_legs.entry_rule(split, cfg, rec.solve_before, rec.solve_stopped, rec.approach_min)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/note_mode_write.BOOLOP.94dc1c42.json b/tests/mutation_ledger/killed_by/duty_switch.py/note_mode_write.BOOLOP.94dc1c42.json
new file mode 100644
index 0000000000..ecf9a86e49
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/note_mode_write.BOOLOP.94dc1c42.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:note_mode_write BOOLOP 94dc1c42",
+  "killed_by": "tests/features_plan.py",
+  "old": "    entering = new == pump_mode.MODE_DHW and (rec.leg is None or rec.leg[0] != new)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`entering = new == pump_mode.MODE_DHW or (rec.leg is None or rec.leg[0] != new)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}


## Review scope: delta (later round over the reviewed head 0954f0664a49f5f31d1e17ea992c5b6515b2bf5f)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at 0954f0664a49f5f31d1e17ea992c5b6515b2bf5f
Fix review: merge 0954f0664a49f5f31d1e17ea992c5b6515b2bf5f

bus-nonce: 82e8580078144338cc959631f93c1620
pending-ci: gate

## Evidence

- Round 3 over this PR (round 1 for this seat). This is a delta review over the reviewed head 34d04081de0b7742f500926df6c9cb9ed73ddbd6 (fix-review.md step 12). `review_carry.py 34d04081d 0954f0664` prints FRESH-REVIEW, for one non-merge commit: d9b55741de, `structure budgets: record module_excess_loc 21552 -> 21547` (ev/review_carry.txt). The rest of the delta is d310af0f53, a bot `ci: merge main` onto 187d6b2cd1. `git show --remerge-diff d310af0f53` prints only the LEDGER-MERGE driver lines, with no hand resolution.
- Previous verdict's findings: none. It was `merge` with `pending-ci: gate`, and nothing was owed.
- The PR's own diff is unchanged. The three-dot diff is 70 files, 1193+/50- at both heads. Apart from hunk offsets, the only differing lines are tests/structure_budgets.json `module_excess_loc` (base 21552 -> 21547, the branch's own -5 kept) and its `recorded_at`.
- Step 14, the budget move is earned and is not a raise. At 0954f066, `python3 tests/structure.py` printed `RESULT module_excess_loc=21547 count`, `ok module_excess_loc 21547 <= 21547` and `STRUCTURE RATCHET PASSED`. The record equals the measured value at the head, and the branch's delta against its base stays the -5 judged in round 1.
- The scope is not widened. Main's custom_components changes between the prior base 3fe682eb28 and 187d6b2cd1 are config_flow.py, narrative.py, topology.py, three translations and the card. None of them is one of the PR's six production files (dhw_approach.py, duty_legs.py, duty_switch.py, optimizer.py, pump_arbiter.py, store.py).
- Merge with main: `git merge-tree --write-tree origin/main 0954f066` (main fdb191b008) exits 0, with `LEDGER-MERGE: resolved` for tests/structure_budgets.json (21533) and tests/closures.json.
- Round-note vacuous probe at 0954f066, base 187d6b2cd1: `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (5 line revert(s), 0 hand-owed)`.
- Not re-run: the step 1 mutation proof. The production lines are unchanged since round 1's LINE_REVERT kills. Round 1's figures, steps 4, 5 and 16 and the D12 matrix also carry, because the PR's own diff is unchanged.
- At 0954f066: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py` printed `ALL 221 FEATURE CHECKS (PLAN SEAM) PASSED` on each kernel and `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels_0954f066.txt).
- The head moved after dispatch. The REST PR head is now 97e3709816a2374a95dd9c900c0fd28e4a9afab0, a bot `ci: merge main` onto 0954f066 (main through #4211). `review_carry.py 0954f066 97e37098` prints `CARRY`: 0 of 1 branch-only commits are non-merge. That merge brings #4221's store.py change into a file this PR edits. I checked whether it puts the PR's `duty_switch/dhw_approach/*` DOMAINS entries at risk. #4221 adds `whole=` reasons to other stores' keys, and changes neither the `Domain` type nor the `duty_switch` entry. `git show --remerge-diff 97e37098` has no hand-resolved path. At 97e37098, the same kernel run of `tests/features_plan.py` printed `ALL 221 FEATURE CHECKS (PLAN SEAM) PASSED` on each kernel and `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels_97e37098.txt).
- CI: 0954f066 has no check runs, because CI was superseded by 97e37098 at once. At 97e37098, `prelude` was queued and `cancel-superseded` in progress at 00:28 UTC. `merge_train.py classify 0954f066 --pr 4224` read `WAIT 0954f0664a49f5f31d1e17ea992c5b6515b2bf5f pending: gate red: none` on every poll (ev/classify.log). It is returned with `pending-ci: gate` as the brief directs, so the relay's carry to 97e37098 decides.

## Delta diff: git diff 0954f0664a49f5f31d1e17ea992c5b6515b2bf5f 22aa8f592e078a37e0239d2b0ab40b19a8cd288a
diff --git a/README.md b/README.md
index caf2bdf4c4..021541e0c4 100644
--- a/README.md
+++ b/README.md
@@ -225,7 +225,7 @@ automations to act on, and the optimizer switches nothing.
 heat pump on and off** — the *Heat pump on/off switch* field on the
 *Optional sensors* screen. The optimizer then turns the pump on and off to follow its plan.
 Without it you are back to plan only. The switch is one
-of three control paths; the other two are in
+of three kinds of control; the heat curve and the compressor frequency are in
 [Supported heat pumps and controls](#supported-heat-pumps-and-controls).
 
 **The next addition worth making: an indoor temperature sensor.** Without
@@ -240,9 +240,10 @@ the outdoor temperature.
 
 ## Supported heat pumps and controls
 
-Control goes through ordinary Home Assistant entities, over three paths. Each
-path is optional, the three are independent of each other, and with none of
-them configured "the plan is published on sensors for your own automations to
+Control goes through ordinary Home Assistant entities, in three kinds: the
+on/off switch, the heat curve (reached one of three ways, a row each below) and
+the compressor frequency. Each kind is optional, the three kinds are independent
+of each other, and with none of them configured "the plan is published on sensors for your own automations to
 act on" — pricing and planning without actuating anything.
 
 | Control path | You provide | The optimizer writes |
@@ -267,8 +268,8 @@ Each path in full: [Switch and climate entity](#switches-climate-and-datetime-en
 [Inverter frequency: observe first, control if you say
 so](#inverter-frequency-observe-first-control-if-you-say-so),
 [Heat-curve control](#heat-curve-control) (three ways: MQTT topics, an offset
-entity, a stored curve parameter); the setup fields for all three paths live
-in [docs/configuration.md](./docs/configuration.md).
+entity, a stored curve parameter); the setup fields for every row of the table
+live in [docs/configuration.md](./docs/configuration.md).
 
 ## Known limitations
 
@@ -287,9 +288,9 @@ list below is what no install gets, and the limits of each path:
   waits for the next one; this is a planner, not a real-time controller.
 - **The on/off path is exactly that.** A `switch` gives the optimizer two
   states, and it may turn the pump off during expensive hours. It is the
-  broadest path — any on/off `switch` will do, and the only one of the three
+  broadest path — any on/off `switch` will do, and the only kind of control
   that needs nothing from the pump's electronics — but any control finer than
-  on-and-off needs one of the other paths.
+  on-and-off needs the heat curve or the compressor frequency.
 - **Heat-curve control needs MQTT or a `number` entity on your controller.**
   Over MQTT, publishing goes through Home Assistant's own `mqtt.publish`
   service, "so the MQTT integration has to be set up"; the two command topics
@@ -639,7 +640,7 @@ every sensor is created on every install regardless of which group it is in.
 | Sensor | Unit | What it tells you | Notes |
 |---|---|---|---|
 | Learning Estimated COP | — | Modelled COP at the current outdoor temperature | Follows the Outdoor Temperature sensor below, forecast fallback included |
-| Learning Model Status | — | Learning, Learned or Needs attention: whether the heat-loss learner has evidence, or the COP health watch has raised an alarm | Diagnostic; the attributes hold each learner's value, sample count and learned flag — heat loss in W/K, lower floor, solar aperture, tank cooling, COP — and, kept out of the recorder, the hourly internal gains, the capacity envelope and system identification; the card's Health tab draws them |
+| Learning Model Status | — | Learning, Learned or Needs attention: whether the heat-loss learner has evidence, or the COP health watch has raised an alarm | Diagnostic; the attributes hold each learner's value, sample count and learned flag — heat loss in W/K, lower floor, solar aperture, tank cooling, COP — and, kept out of the recorder, the hourly internal gains, the capacity envelope and system identification, whose heat-loss figure is on the configured zone total and so reads below `heat_loss_w_per_k` once a two-zone house's learned lower-floor ratio rises above 1; the card's Health tab draws them |
 | Learning Observed COP | — | Efficiency from measurement rather than the nameplate curve | Needs measured power |
 | Measured Power | kW | Real electrical draw, with the commanded power alongside | Disabled by default; unavailable until a power or energy entity is configured |
 | Lifetime Space Heating Energy | kWh | Accumulating, for the Energy dashboard | |
@@ -711,7 +712,7 @@ Heating Schedule, DHW Setpoint Advisor and Plan DHW Heating (next 24 h).
 | External Heat Source | Something other than the heat pump is heating the tanks | Evidence in attributes |
 | Away Mode | The away setback is active | Return time and recovery state in attributes |
 | Mold Floor Breach | The measured room sits below the mold-safe floor the plan promises | Diagnostic; on when the measured room is below the mold floor by the configured margin (default 0.5 °C), typically because space heating is blocked. `floor_c`, `shortfall_c` and `space_blocked` in attributes |
-| Wood Cheaper Than Heat Pump | Burning wood costs less per kWh than running the heat pump | Disabled by default. Unavailable until the furnace is on, a wood-tank probe is set, external-heat detection or the DHW wood coil is on, type and packing are set, the billed price per m³ is greater than 0 (no silent default), and furnace efficiency is 10–95 %. A usable wood tank alone is not enough. Attributes: `sek_per_kwh` (wood's price per kWh), `cheaper_hour_count`, `cheaper_windows` (today's runs of planned heat-pump steps whose heat costs more than wood's, each a `start` and `end` in local time) and `lighting_start` / `lighting_end` (when to light the furnace: from the wood page's lead time before the first window, never before the plan's current step, to that window's start). On a day with no cheaper window, `cheaper_windows` is empty and both lighting times are empty |
+| Wood Cheaper Than Heat Pump | Burning wood costs less per kWh than running the heat pump | Disabled by default. Unavailable until the furnace is on, a wood-tank probe is set, external-heat detection or the DHW wood coil is on, type and packing are set, the billed price per m³ is greater than 0 (no silent default), and furnace efficiency is 10–95 %. A usable wood tank alone is not enough. Attributes: `sek_per_kwh` (wood's price per kWh), `cheaper_hour_count`, `cheaper_windows` (today's runs of planned heat-pump steps whose heat costs more than wood's, each a `start` and `end` in local time) and `lighting_start` / `lighting_end` (when to light the furnace: from the lead time set on the **Heating system and heat storage** page before the first window, never before the plan's current step, to that window's start). On a day with no cheaper window, `cheaper_windows` is empty and both lighting times are empty |
 
 ### Buttons (7 total)
 
@@ -896,43 +897,8 @@ hard-coded to the entity ids the examples assume.
 <img src="./docs/img/readme/how-it-works.png" alt="One optimization interval: prices, weather and sensors feed the coordinator; the optimizer solves 24 hours ahead; the heat pump is switched and the plan published">
 </picture>
 
-<picture>
-<source media="(prefers-color-scheme: dark)" srcset="./docs/img/readme/mermaid-one-interval-dark.png">
-<img src="./docs/img/readme/mermaid-one-interval.png" alt="One optimization interval: what the coordinator does, in order, from reading inputs to publishing the plan">
-</picture>
-
-<details>
-<summary><b>One optimization interval</b> — what the coordinator does, in order (diagram source)</summary>
-
-```mermaid
-sequenceDiagram
-    autonumber
-    participant C as Coordinator
-    participant P as Prices (Tibber or a price sensor, + learned prior)
-    participant W as Weather entity (HA)
-    participant S as Your sensors
-    participant M as Thermal model
-    participant O as Optimizer (MPC)
-    participant E as Entities and card
-
-    Note over C: every optimization interval (default 30 min)
-    C->>P: published hourly prices
-    P-->>C: prices + estimated tail (weekday/weekend prior,<br/>never displacing published data)
-    C->>W: temperature, wind, rain, forecast irradiance
-    Note over W: irradiance has three sources, in order:<br/>a local irradiance sensor, then Open-Meteo when<br/>selected, else this entity's own forecast
-    C->>S: indoor/outdoor temps, tank temps, power
-    S-->>C: staleness check, then Input Problem sensor,<br/>learners freeze on bad input
-    C->>M: build forecast arrays (24 h)
-    M-->>O: predicted heat demand, COP, solar gain,<br/>DHW draw quantiles
-    O->>O: solve: minimize cost + comfort penalty<br/>subject to comfort floor, tank limits,<br/>legionella clock, fuse and peak caps
-    O-->>C: space + DHW slot plan
-    C->>C: apply manual-plan pins,<br/>safety releases pinned-off slots
-    C->>E: publish plan sensors, switch the heat pump,<br/>heat-curve displace / frequency advice
-    Note over C: between plans the peak guard folds power-meter events<br/>and flips a flag (2 agree to engage, 2 to clear).<br/>It never solves — the next solve only reads the flag
-    Note over M: afterwards: compare prediction against reality,<br/>nudge the learned parameters
-```
-
-</details>
+What the coordinator does in one interval, in order, is drawn step by step in
+[The planning cycle](./docs/how-it-works.md#the-planning-cycle).
 
 The prices come from Tibber, and the horizon is longer than the published one.
 For the unpublished tail the integration uses a diurnal shape learned from your
@@ -987,36 +953,8 @@ menu of 25 pages — 24 you can edit plus a read-only overview — and each can
 edited independently. The pages you revisit sit at the top; everything you
 typically set once lives one click further, under **Advanced settings**.
 
-| Page | What it covers |
-|---|---|
-| Your system, as configured | A read-only picture of what is set up and what is missing |
-| Comfort and temperatures | Target, minimum and maximum temperature, day/night hours, mould guard |
-| Hot water | Demand time frames, the temperatures the tank is held to, anti-legionella |
-| Savings vs comfort | Price weight, comfort weight, recalculation interval, compressor start cost, caution with guessed prices |
-| Grid peak tariff | The monthly capacity charge and the clock it is measured on |
-| Away and holiday mode | Occupancy source, holiday calendar, the two setback temperatures |
-| Pre-fill from a heat pump device | Suggested values read from the pump's own device entities or a GCHV pump's Modbus package, edited before they are saved |
-| Quick setup | The one-page house questions from initial setup, pre-filled with this entry's own answers: change one and submit to re-derive the thermal model; untouched, nothing is written |
-
-| Advanced page | What it covers |
-|---|---|
-| Sensors and entities | Tibber token, weather entity, room and tank sensors, the on/off switch |
-| Power and solar sensors | Irradiance, the three power/energy meters, compressor frequency |
-| Heat pump telemetry | Mode, defrost, online, fault |
-| Room thermometers | Optional room thermostats or sensors, one per room: their average and the spread between the coldest and warmest room, as two sensors; optionally a room below its own target raises the planned minimum |
-| Heating system and heat storage | Mixing valve, buffer tank, wood furnace, the heating circulation pump |
-| Building type and emitters | Structure, era, foundation, area and emitters, plus windows and wind/rain sensitivity |
-| Thermal model (expert) | The raw single-zone numbers — heat pump power and COP, masses, losses |
-| Two-zone model | The two-zone switch and the per-floor numbers |
-| Hot water tank and inlet | Volume, daily draw, inlet water, greywater, disinfection extras |
-| Hot water circulation | The DHW loop pump and its lead time |
-| Solar panels | Array size, efficiency, export compensation |
-| Self-learning and diagnostics | Staleness watchdog, comfort learning, identification, price prior |
-| Advanced learning features | Outage recovery, weather/plant learners, curve learning |
-| Fuse and peak guards | Main fuse, the fuse cap, the live peak guard |
-| Transfer fees and contract | DSO product, per-kWh fees, the fixed-contract comparison |
-| Heat curve control | MQTT topics, the offset entity, displace limits and the controller time constant |
-| Reset to factory defaults | The settings, the learned values or both back to a fresh installation, the sensors and wiring kept; `restore_learned_snapshot` undoes it |
+Each page and what it covers is listed under
+[Changing settings later](./docs/configuration.md#changing-settings-later).
 
 Every sensor you picked during setup can be re-pointed here, and clearing a field
 genuinely clears it. On the **Thermal model (expert)** page a field left empty
diff --git a/RELEASE_NOTES.md b/RELEASE_NOTES.md
index 8c82efe618..0570165972 100644
--- a/RELEASE_NOTES.md
+++ b/RELEASE_NOTES.md
@@ -1,3 +1,31 @@
+## v10.3.1
+
+**Patch stamp: 16 merges since v10.3.0: Finnish, Norwegian and Danish translations, store loaders that drop one bad record instead of a whole month, a non-store buffer named for what it is, and the lower-floor learner gated on an indoor sensor.**
+
+No action is needed to update.
+
+### Integration changes
+
+- #4192 Finnish, Norwegian (bokmål) and Danish translations: `fi.json`, `nb.json` and `da.json` carry every `strings.json` key, and the narrative, preset warning and topology texts gain the three languages.
+- #4221 The store loaders drop a single malformed record and keep its container: one bad ledger line no longer quarantines its whole month.
+- #4211 A buffer that is not a store is named "System water" in the text summary and the other views that apply the `buffer.is_store` rule.
+- #4216 The lower-floor learner no longer learns without an indoor sensor, where the replay coupled its prediction to a stand-in upper zone.
+- #4232 `silent_mode.py`'s step-cap guard is pinned by tests that see a moved bound.
+- #4233 `config_flow.py`'s mutation sites are killed and pinned; an unused options-flow view is removed.
+
+### Evidence, tests and tooling
+
+- #4229 Root cause of main's closures red on `verify_eight.py`.
+- #4230 `verify_eight.py` joins `tests/entities.py`'s recorded closure.
+- #4227 CI absorbs main's measured self-test reads.
+- #4212 Instrument self-tests read their own caps, not the live ledger.
+- #4130 Every mutation survivor is routed to a classification.
+- #4208 The nightly coil-wood checks pair the published build by identity.
+- #4164 The documentation is brought to the code.
+- #4236 Roster: R11-D4-WHATIF-REFUSED-TEXT landed.
+- #4139 Site dependency: mermaid 12.3.0 to 12.4.1.
+- #4141 Test dependency: playwright 1.65.1 to 1.65.2.
+
 ## v10.3.0
 
 **Minor stamp: 21 merges since v10.2.6: the card's plan chart can show the price of a kWh of heat per step (outside request #4167), an optional house-circuit flow meter, firewood's cost subtracted from the saving, and fixes for idle-draw learning and installs without indoor readings; the rest is plan page, CI and tooling.**
diff --git a/VERSION b/VERSION
index 0719d81025..a936832581 100644
--- a/VERSION
+++ b/VERSION
@@ -1 +1 @@
-10.3.0
+10.3.1
diff --git a/custom_components/heatpump_optimizer/away.py b/custom_components/heatpump_optimizer/away.py
index 28f41b8590..adde1fc80a 100644
--- a/custom_components/heatpump_optimizer/away.py
+++ b/custom_components/heatpump_optimizer/away.py
@@ -450,13 +450,20 @@ async def restore_override(
     """
     raw = await load_mapping(_away_store(coord), "away override")
     payload = empty_override()
+    # The flag only gates the one-off migration and is no part of the override:
+    # an unreadable one re-runs the migration, which then keeps the stored
+    # override rather than overwrite it from the helpers.
+    unreadable = raw is not None and not isinstance(raw.get("migrated_helpers", False), bool)
     if raw is not None:
         payload["active"] = bool(raw.get("active"))
         parsed = parse_return_time(raw.get("return_time"))
         payload["return_time"] = parsed.isoformat() if parsed else None
         payload["migrated_helpers"] = bool(raw.get("migrated_helpers"))
     if not payload["migrated_helpers"]:
+        stored = {k: payload[k] for k in ("active", "return_time")}
         payload = await _migrate_helpers(coord, config, read_entity, payload)
+        if unreadable:
+            payload.update(stored)
         await persist_override(coord, adopt(payload))
         return
     adopt(payload)
diff --git a/custom_components/heatpump_optimizer/comfort_learning.py b/custom_components/heatpump_optimizer/comfort_learning.py
index ebe9159bb5..689eaad2f5 100644
--- a/custom_components/heatpump_optimizer/comfort_learning.py
+++ b/custom_components/heatpump_optimizer/comfort_learning.py
@@ -220,6 +220,13 @@ class ComfortLearner:
         )
         if not isinstance(data, dict):
             return learner
+        # The override history and the decay clock are observations, not the
+        # estimator: an estimator reset below keeps them, and a bad row costs
+        # only itself.
+        learner.last_update = stored_instant(data.get("last_update"))
+        history = data.get("history")
+        if isinstance(history, list):
+            learner.history = [h for h in history if _readable_row(h)][-40:]
         raw_configured = data.get("configured_weight")
         stored_configured: float | None = None
         # Narrowing first is not the same function as converting and catching:
@@ -247,16 +254,25 @@ class ComfortLearner:
         if stored_configured is None or abs(stored_configured - configured_weight) > 1e-6:
             return learner
         try:
-            learner.learned_weight = float(np.clip(  # the update path's own clip
+            weight = float(np.clip(  # the update path's own clip
                 float(data.get("learned_weight", configured_weight)), COMFORT_WEIGHT_MIN, COMFORT_WEIGHT_MAX))
-            learner.evidence = float(data.get("evidence", 0.0))
-            learner.overrides = max(0, int(data.get("overrides", 0)))
+            evidence = float(data.get("evidence", 0.0))
+            overrides = max(0, int(data.get("overrides", 0)))
         except (TypeError, ValueError, OverflowError):
-            return cls(
-                configured_weight=configured_weight, learned_weight=configured_weight
-            )
-        learner.last_update = stored_instant(data.get("last_update"))
-        history = data.get("history")
-        if isinstance(history, list):
-            learner.history = [h for h in history if isinstance(h, dict)][-40:]
+            return learner
+        learner.learned_weight, learner.evidence, learner.overrides = weight, evidence, overrides
         return learner
+
+
+#: The fields ``record_override`` writes into one history row, beside its stamp.
+_ROW_NUMBERS = ("delta_c", "indoor_temp", "planned_setpoint", "relative_price")
+
+
+def _readable_row(row: Any) -> bool:
+    """Whether a stored history row is one ``record_override`` could have written."""
+    if not isinstance(row, dict) or stored_instant(row.get("t")) is None:
+        return False
+    return all(
+        isinstance(v := row.get(k), (int, float)) and not isinstance(v, bool) and np.isfinite(v)
+        for k in _ROW_NUMBERS
+    )
diff --git a/custom_components/heatpump_optimizer/const.py b/custom_components/heatpump_optimizer/const.py
index c509afe9c6..41bee22766 100644
--- a/custom_components/heatpump_optimizer/const.py
+++ b/custom_components/heatpump_optimizer/const.py
@@ -1982,6 +1982,10 @@ INPUT_PLAUSIBLE_RANGE_C: Final = {
     CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY: WATER_RANGE_C,
     CONF_EXTERNAL_HEAT_ENTITY: FLUE_RANGE_C,
 }
+#: Slots offered for a quantity other than a temperature. Their window gates
+#: a temperature or a unitless reading only. A boiler power sensor at 12000 W
+#: in the external-heat slot is a reading, not a fault code (#4001).
+INPUT_RANGE_TEMPERATURE_ONLY: Final = frozenset({CONF_EXTERNAL_HEAT_ENTITY})
 
 
 # --- Entity families (N-name-sort barrier, #1760) ---------------------------
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index fb74d787a7..4d7b319ec4 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -324,8 +324,8 @@ from .ledger import (
     explain_metered,
     freeze_month_report,
     month_key,
-    restate_total,
     roll_receipts,
+    stored_reports,
 )
 from .wear import RiseHold, StartCounter, wear_price_per_start
 from . import narrative
@@ -5127,7 +5127,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         probe = reader.read(CONF_EXTERNAL_HEAT_ENTITY)
         if probe.ok and probe.value is not None:
             self._external_probe_stale_warned = False
-            return probe.value > 30.0
+            return extheat.reading_of(probe.value, probe.unit)
         if probe.stale:
             # Warned once per outage, not once per cycle: a probe that has
             # gone quiet stays quiet, and a line every five minutes for days
@@ -8100,26 +8100,12 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             self._ledger = MonthlyLedger.from_dict(stored.get("ledger"))
             reports = stored.get("month_reports")
             if isinstance(reports, dict):
-                self._month_reports = {
-                    str(key): restate_total(value)
-                    for key, value in reports.items()
-                    if isinstance(value, dict) and admitted("ledger", {"month_reports": {key: value}})
-                }
-            day = stored.get("score_day")
-            if isinstance(day, dict):
-                # Same corruption barrier as the other riders: a book with a
-                # non-numeric field would take the WHOLE update loop down for
-                # the rest of the day; dropping a corrupt day book costs one
-                # operation sample, never the loop.
-                try:
-                    # A day-less book is the free-day close's #908 streak alone.
-                    keys = ("kwh", "sek", "spot_sum", "spot_h", *driving_grade.book_keys(day)) if "day" in day else ()
-                    numbers = {key: float(day.get(key, 0.0)) for key in (*keys, "free_streak")}
-                    cleaned = {"day": str(day["day"]), **numbers} if keys else numbers
-                    if admitted("ledger", {"score_day": cleaned}):  # finite, and in its domain
-                        self._score_day = cleaned
-                except (TypeError, ValueError, OverflowError):
-                    pass
+                self._month_reports = stored_reports(reports, lambda key, part: admitted(
+                    "ledger", {"month_reports": {key: part}}))
+            book = driving_grade.stored_book(stored.get("score_day"), lambda part: admitted(
+                "ledger", {"score_day": part}))
+            if book is not None:
+                self._score_day = book
             score = stored.get("operation_score")
             if isinstance(score, (int, float)) and np.isfinite(score):
                 self._operation_score = float(np.clip(score, 0.0, 100.0))
diff --git a/custom_components/heatpump_optimizer/driving_grade.py b/custom_components/heatpump_optimizer/driving_grade.py
index c7306187c9..120f8af3f3 100644
--- a/custom_components/heatpump_optimizer/driving_grade.py
+++ b/custom_components/heatpump_optimizer/driving_grade.py
@@ -68,6 +68,37 @@ def book_keys(day: Mapping[str, Any]) -> tuple[str, ...]:
     return tuple(key for key in ("kwh_lo", "sek_lo") if key in day)
 
 
+def stored_book(day: Any, admit: Callable[[dict[str, Any]], bool]) -> dict[str, Any] | None:
+    """A stored day book, each of ``tally``'s records kept or dropped alone;
+    ``None`` when it is no book (a corrupt book once took the update loop down).
+
+    The day keys the accumulators: unreadable, only the free-day streak
+    (#908) stands, as a day-less book does. The energy (kWh with SEK) and the
+    spot clock (sum with hours) are each one record, read as the absent-data
+    zeros when unreadable; the cheap side's share splits the energy, so it
+    goes with it.
+    """
+    if not isinstance(day, Mapping):
+        return None
+
+    def record(keys: tuple[str, ...], absent: dict[str, float]) -> dict[str, float]:
+        try:
+            part = {key: float(day.get(key, 0.0)) for key in keys}
+        except (TypeError, ValueError, OverflowError):
+            return absent
+        return part if admit(part) else absent  # finite, and in its domain
+
+    streak = record(("free_streak",), {"free_streak": 0.0})
+    if "day" not in day or not admit(stamp := {"day": str(day["day"])}):
+        return streak
+    energy = record(("kwh", "sek"), {})  # empty: unreadable
+    return {
+        **stamp, **(energy or {"kwh": 0.0, "sek": 0.0}),
+        **record(("spot_sum", "spot_h"), {"spot_sum": 0.0, "spot_h": 0.0}),
+        **(record(book_keys(day), {}) if energy else {}), **streak,
+    }
+
+
 def day_drivers(book: Mapping[str, Any], mean_spot: float, sample: float) -> dict[str, float]:
     """One priced day's ``sample`` split into its signed drivers, summing to it.
 
diff --git a/custom_components/heatpump_optimizer/external_heat.py b/custom_components/heatpump_optimizer/external_heat.py
index 097854f47e..9cbc2620a9 100644
--- a/custom_components/heatpump_optimizer/external_heat.py
+++ b/custom_components/heatpump_optimizer/external_heat.py
@@ -26,13 +26,16 @@ from __future__ import annotations
 import logging
 from dataclasses import dataclass, field
 from datetime import datetime
+from typing import Any
 
 from .drift import utc_elapsed_seconds
 from .const import (
     EXTERNAL_HEAT_FORECAST_MAX_HOURS,
+    TEMPERATURE_UNIT_TO_C,
     WATER_SPECIFIC_HEAT,
     WOOD_TANK_MIN_MARGIN,
 )
+from .inputs import normalize_power_kw
 from .payload import ExternalHeat, ExternalHeatView
 from .pump_signals import PumpSignals
 
@@ -44,6 +47,35 @@ _LOGGER = logging.getLogger(__name__)
 _NO_MIX = "valve outlet hotter than the wood tank top"
 
 
+#: A flue probe above this reads a fire burning, degC.
+EXTERNAL_HEAT_FLUE_ON_C = 30.0
+#: A power sensor in the slot reads "on" above this, kW: over a boiler's
+#: reported standby draw (31 W, #4001), under any firing boiler's minimum
+#: modulation.
+EXTERNAL_HEAT_POWER_ON_KW = 0.1
+
+
+def reading_of(value: float, unit: Any) -> bool | None:
+    """The external-heat slot's number read as on/off by its unit (#4001,
+    Markus8510), ``None`` where the unit names nothing this slot can read.
+
+    ``value`` is ``InputReader.read``'s, already in model units. A
+    temperature is degC whatever the sensor's unit, and is the flue test. A
+    power unit is converted to kW and reads on above
+    ``EXTERNAL_HEAT_POWER_ON_KW``. No unit reads 1 as on and any other number
+    as a flue probe: a unitless wattage cannot be told from a unitless probe.
+    An energy or other unit is ``None``.
+    """
+    if unit is None:
+        # A 0/1 flag: 0 is off by the flue test too, so only 1 needs a branch.
+        return value == 1.0 or value > EXTERNAL_HEAT_FLUE_ON_C
+    if (unit := str(unit).strip()) in TEMPERATURE_UNIT_TO_C:
+        return value > EXTERNAL_HEAT_FLUE_ON_C
+    # A power unit in kW, or None for an energy or other unit.
+    kw = normalize_power_kw(value, unit)
+    return None if kw is None else kw > EXTERNAL_HEAT_POWER_ON_KW
+
+
 def wood_mean_temperature(
     top: float | None, bottom: float | None
 ) -> float | None:
diff --git a/custom_components/heatpump_optimizer/inputs.py b/custom_components/heatpump_optimizer/inputs.py
index 6364665968..f9ca788dbc 100644
--- a/custom_components/heatpump_optimizer/inputs.py
+++ b/custom_components/heatpump_optimizer/inputs.py
@@ -57,6 +57,7 @@ from .const import (
     INPUT_MAX_AGE_MINUTES,
     INPUT_ON_CHANGE_MAX_AGE_MINUTES,
     INPUT_PLAUSIBLE_RANGE_C,
+    INPUT_RANGE_TEMPERATURE_ONLY,
     POWER_UNIT_TO_KW,
     PRICE_ENERGY_TO_KWH,
     PRICE_MAJOR_SYMBOLS,
@@ -127,6 +128,10 @@ class InputReading:
     #: Stale for control, but no Input Problem: a pushed pump flag past its
     #: limit (:data:`PUSHED_FLAG_KEYS`).
     quiet: bool = False
+    #: The state's ``unit_of_measurement`` as ``read`` found it, ``None``
+    #: without one: ``value`` is already in model units, so this names the
+    #: quantity, never a second conversion (#4001).
+    unit: Any = None
 
     @property
     def ok(self) -> bool:
@@ -273,17 +278,24 @@ def state_age(state: Any, now: datetime) -> timedelta | None:
     return now - stamp
 
 
-def plausible_c(key: str, value_c: float) -> bool:
+def plausible_c(key: str, value_c: float, unit: Any = None) -> bool:
     """Whether ``value_c`` lies in the physical window of what ``key`` measures.
 
-    ``True`` for a key with no window. The boundary D1-s5-52 found missing:
+    ``True`` for a key with no window, and for a reading of a slot in
+    :data:`~.const.INPUT_RANGE_TEMPERATURE_ONLY` whose ``unit`` is neither
+    absent nor a temperature: the window is a temperature window (#4001). The boundary D1-s5-52 found missing:
     a DS18B20 reports -127 degC for a lost bus and 85 degC for a power-on
     reset, both finite numbers in the right unit, and ``read`` delivered
     them as measurements to every consumer. See
     :data:`~.const.INPUT_PLAUSIBLE_RANGE_C` for the windows.
     """
     window = INPUT_PLAUSIBLE_RANGE_C.get(key)
-    return window is None or window[0] <= value_c <= window[1]
+    if window is None:
+        return True
+    if (key in INPUT_RANGE_TEMPERATURE_ONLY and unit is not None
+            and str(unit).strip() not in TEMPERATURE_UNIT_TO_C):
+        return True
+    return window[0] <= value_c <= window[1]
 
 
 def max_age_for(
@@ -1216,8 +1228,9 @@ class InputReader:
             return self.health.record(reading)
 
         reading.value = value
+        reading.unit = state_unit(state)
         self._age_gate(reading, state)
-        if not plausible_c(key, value):
+        if not plausible_c(key, value, reading.unit):
             # A sensor fault code is not a measurement at any age: withheld
             # outright, where a stale value stays readable (D1-s5-52).
             reading.value = None
diff --git a/custom_components/heatpump_optimizer/ledger.py b/custom_components/heatpump_optimizer/ledger.py
index 78599e728d..b6c2d145ef 100644
--- a/custom_components/heatpump_optimizer/ledger.py
+++ b/custom_components/heatpump_optimizer/ledger.py
@@ -292,31 +292,40 @@ def _leaf(raw: Any) -> float:
     return value
 
 
-def _clean_month(value: Any) -> dict[str, Any] | None:
-    """One persisted month with every leaf a finite number, or None to drop it.
+def _amount(entry: Any) -> dict[str, float] | None:
+    """One billed line (its kWh with its SEK), or None when either is unreadable."""
+    try:
+        return {"kwh": _leaf(entry["kwh"]), "sek": _leaf(entry["sek"])}
+    except (TypeError, ValueError, KeyError, IndexError, OverflowError):
+        return None
+
+
+def _mean(entry: Any) -> dict[str, Any] | None:
+    """One meta mean (its sum with its count), or None when either is unreadable."""
+    try:
+        mean = {"sum": _leaf(entry["sum"]), "count": int(_leaf(entry["count"]))}
+    except (TypeError, ValueError, KeyError, IndexError, OverflowError):
+        return None
+    return mean if mean["count"] >= 1 else None  # the first fold writes 1
+
+
+def _clean_month(value: Any) -> tuple[dict[str, Any] | None, int]:
+    """One persisted month with every leaf a finite number, and how many of its
+    entries were dropped; None when it is no month at all.
 
     Structure alone let a hand-edited ``"12,5"`` load, and every refresh then
-    raised in ``line()`` (#1518). The month is dropped whole, as the accuracy,
-    price and wear loaders drop the entry a bad leaf sits in.
+    raised in ``line()`` (#1518). A line or a meta mean with a bad leaf is
+    dropped alone: each is its own record, and the month's others stand.
     """
     if not isinstance(value, dict):
-        return None
+        return None, 0
     lines, meta = value.get("lines", {}), value.get("meta", {})
     if not isinstance(lines, dict) or not isinstance(meta, dict):
-        return None
-    try:
-        return {
-            "lines": {
-                str(name): {"kwh": _leaf(e["kwh"]), "sek": _leaf(e["sek"])}
-                for name, e in lines.items()
-            },
-            "meta": {
-                str(name): {"sum": _leaf(e["sum"]), "count": int(_leaf(e["count"]))}
-                for name, e in meta.items() if int(_leaf(e["count"])) >= 1  # the first fold writes 1
-            },
-        }
-    except (TypeError, ValueError, KeyError, IndexError, OverflowError):
-        return None
+        return None, 0
+    kept_lines = {str(name): entry for name, raw in lines.items() if (entry := _amount(raw)) is not None}
+    kept_meta = {str(name): entry for name, raw in meta.items() if (entry := _mean(raw)) is not None}
+    dropped = len(lines) + len(meta) - len(kept_lines) - len(kept_meta)
+    return {"lines": kept_lines, "meta": kept_meta}, dropped
 
 
 @dataclass
@@ -651,14 +660,13 @@ class MonthlyLedger:
             clean: dict[str, dict[str, Any]] = {}
             dropped = 0
             for key, value in months.items():
-                month = _clean_month(value)
+                month, lost = _clean_month(value)
                 if month is not None:
                     clean[str(key)] = month
-                else:
-                    dropped += 1
+                dropped += 1 if month is None else lost
             if dropped:
                 _LOGGER.warning(
-                    "Quarantined %d malformed ledger month(s) on load; "
+                    "Quarantined %d malformed ledger month(s) or entries on load; "
                     "the rest of the ledger was kept",
                     dropped,
                 )
@@ -732,6 +740,26 @@ def restate_total(report: dict[str, Any]) -> dict[str, Any]:
     return {**report, "total_sek": total, "basis": basis}
 
 
+#: A receipt's fields that reconcile together (``freeze_month_report``): one
+#: unreadable field drops the receipt. Each other field is its own record, and
+#: the total and basis are restated from the lines (``restate_total``).
+_RECEIPT = ("month", "lines", "reasons", "total_kwh", "reasons_reconcile")
+
+
+def stored_reports(raw: Mapping[str, Any], admit: Callable[[str, Any], bool]) -> dict[str, dict[str, Any]]:
+    """The stored receipts by month, each admitted record by record: an
+    unreadable reconciling field drops its receipt, any other field only itself."""
+    out: dict[str, dict[str, Any]] = {}
+    for key, report in raw.items():
+        if not isinstance(report, dict):
+            continue
+        core = {k: report[k] for k in _RECEIPT if k in report}
+        if admit(key, core):
+            rest = {k: v for k, v in report.items() if k not in core and admit(key, {k: v})}
+            out[str(key)] = restate_total({**core, **rest})
+    return out
+
+
 def freeze_month_report(
     ledger: MonthlyLedger,
     month: str,
diff --git a/custom_components/heatpump_optimizer/manifest.json b/custom_components/heatpump_optimizer/manifest.json
index c0c7fe7adc..3767188b72 100644
--- a/custom_components/heatpump_optimizer/manifest.json
+++ b/custom_components/heatpump_optimizer/manifest.json
@@ -25,5 +25,5 @@
     "scipy>=1.10.0",
     "threadpoolctl>=3.5.0"
   ],
-  "version": "10.3.0"
+  "version": "10.3.1"
 }
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index 6a944ad264..cb32457a3b 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -116,6 +116,11 @@ from .thermal_model import (
     added_power_for_heat_per_cop_kw,
 )
 from .valve_store import (
+    SecondSource,
+    end_price,
+    fuel_cost,
+    fuel_report,
+    priced_source,
     valve_charge_demand,
     valve_hold_temperature,
     valve_top_draw,
@@ -2671,6 +2676,11 @@ class OptimizationResult:
     # Two-zone trajectories
     upper_temp_trajectory: list[float] = field(default_factory=list)
     lower_temp_trajectory: list[float] = field(default_factory=list)
+    #: The priced second source (#4001): its planned kW per step and the fuel
+    #: it costs over the horizon, money, never in ``predicted_cost``; both
+    #: ``None`` without a source.
+    source_kw_schedule: list[float] | None = None
+    source_fuel_cost: float | None = None
     solar_gain_trajectory: list[float] = field(default_factory=list)
     upper_setpoints: list[float] = field(default_factory=list)
     lower_setpoints: list[float] = field(default_factory=list)
@@ -3086,6 +3096,10 @@ class _Horizon:
     #: and the reference thermostat is granted the same free heat rather than
     #: booking it as savings. ``None`` means none.
     external_heat_kw: np.ndarray | None = None
+    #: The priced source and its cost per kWh of heat per step
+    #: (``valve_store.priced_source``, #4001); ``None`` off.
+    second_source: SecondSource | None = None
+    source_cost: np.ndarray | None = None
     #: Per heat source, its fuel cost per kWh of heat (``ForecastSeries``).
     fuel_sek_per_kwh: Mapping[str, float | None] | None = None
     #: Optional per-step mixing-valve target schedule, fully resolved. Only
@@ -3171,10 +3185,15 @@ class ForecastSeries:
     price_sigma: np.ndarray | None = None
     humidity: np.ndarray | None = None
     external_heat_kw: np.ndarray | None = None
-    #: Per heat source besides the pump, its fuel cost per kWh of heat, which
-    #: the saving subtracts (owner ruling, 2026-12-02) and the objective never
-    #: weighs; a source absent or ``None`` adds none. ``wood_fuel.WOOD_SOURCE``
-    #: is wood's, with ``external_heat_kw`` its planned heat.
+    #: A priced second heat source (R11-OUTSIDE-HYBRID-SOURCE-P2, #4001,
+    #: Markus8510) and its fuel cost per step, money per kWh of heat. The
+    #: source is planned only with a cost; ``None`` is off.
+    second_source: SecondSource | None = None
+    source_cost: np.ndarray | None = None
+    #: Per heat source besides the pump and the priced one (``source_cost``),
+    #: its fuel cost per kWh of heat, which the saving subtracts (owner ruling,
+    #: 2026-12-02) and the objective never weighs; a source absent or ``None``
+    #: adds none. ``wood_fuel.WOOD_SOURCE`` is wood's, ``external_heat_kw`` its heat.
     fuel_sek_per_kwh: Mapping[str, float | None] | None = None
 
 
@@ -3264,6 +3283,7 @@ def _horizon_weather(series: ForecastSeries, n_steps: int) -> WeatherSeries:
         outdoor_temps=series.outdoor_temps[:n_steps], wind_speeds=wind_speeds[:n_steps],
         precipitation=precipitation[:n_steps], solar_radiation=solar_radiation[:n_steps],
         humidity=humidity, external_heat_kw=external_heat_kw,
+        second_source=priced_source(series.second_source, series.source_cost, n_steps)[0],
     )
 
 
@@ -3482,6 +3502,17 @@ def _bought_back(
     return heat_per_cop if law is None else law(heat_per_cop)
 
 
+def _source_capped(
+    row_cost: Callable[[Iterable[float]], float], source_price: float,
+    term_values: Iterable[float],
+) -> float:
+    """One plan's terminal cost, at most the source's price for the heat:
+    the deficit is bought back at the cheaper of the pump and the source
+    (#4001). Both twins run it per row, so they agree bit for bit."""
+    values = list(term_values)
+    return min(row_cost(values), source_price * sum(values))
+
+
 def _terminal_row_cost(
     refill_price: float,
     cop_end: float,
@@ -3744,6 +3775,7 @@ class HeatPumpOptimizer:
         temp_min_bounds: np.ndarray,
         temp_max_bounds: np.ndarray,
         comfort_band: np.ndarray,
+        fuel_cost_of: Callable[[np.ndarray], float] | None = None,
     ) -> np.ndarray:
         """The batched objective's cost half: every term, once per batch (#948).
 
@@ -3767,10 +3799,13 @@ class HeatPumpOptimizer:
             traj["room"], traj["upper"], traj["lower"],
             comfort_targets, temp_min_bounds, temp_max_bounds, comfort_band,
         )
+        energy = energy_cost_of(grid_power) * weight
+        if fuel_cost_of is not None:  # per row, the scalar objective's own function (#4001)
+            energy = energy + np.array([fuel_cost_of(row) for row in traj["source"]]) * weight
         # ``np.asarray`` on the sum is a no-op view: it types the value
         # without touching a bit of it.
         return np.asarray(
-            energy_cost_of(grid_power) * weight
+            energy
             + penalty
             + comfort_cost
             + level_cost * weight
@@ -3815,6 +3850,7 @@ class HeatPumpOptimizer:
         outdoor_temps: np.ndarray,
         solar_gains: np.ndarray | None = None,
         humidity: np.ndarray | None = None,
+        source_price: float | None = None,
     ) -> tuple[Callable[..., float], Callable[[dict[str, np.ndarray]], np.ndarray]]:
         """Price the heat the plan leaves unstored at the end of the horizon.
 
@@ -3841,6 +3877,8 @@ class HeatPumpOptimizer:
 
         The shortfall is priced against the same reference the savings
         settle-up uses — the 25th-percentile price and the mean-outdoor COP,
+        capped at ``source_price``, a priced source's cost per kWh of heat
+        at the last step (``valve_store.end_price``, #4001) —
         exactly as ``_deferred_energy_cost`` prices it — so the plan and the
         reported savings agree. Scaled by ``price_weight`` because the energy
         term is: an unscaled terminal cost at a non-default weight changes the
@@ -3911,6 +3949,9 @@ class HeatPumpOptimizer:
             refill_price, cop_end, cop_buffer, stores,
             _refill_law(params, len(prices), self.config.dt_hours),
         )
+        if source_price is not None:
+            row_cost = partial(
+                _source_capped, row_cost, source_price * self.config.price_weight)
 
         def cost(
             room_temps: np.ndarray,
@@ -4042,6 +4083,7 @@ class HeatPumpOptimizer:
         dhw_ready: np.ndarray | None = None,
         dhw_legionella_step: int | None = None,
         dhw_floors: np.ndarray | None = None,
+        source_kw: np.ndarray | None = None,
     ) -> OptimizationResult:
         """Assemble the result both solve paths return, once, so the two cannot
         diverge; what is specific to hot water arrives through the optional
@@ -4059,6 +4101,7 @@ class HeatPumpOptimizer:
         grid = self._grid_report(total_power, baseline_load, h.dt, h.start_time, h.compressor_running)
         upper_setpoints, lower_setpoints = self._zone_setpoints(space_power)
         room = upper_temps if self.model.params.two_zone_enabled else room_temps
+        source_report = fuel_report(h.source_cost, source_kw, h.dt)
 
         return OptimizationResult(
             power_schedule=space_power.tolist(),
@@ -4089,6 +4132,7 @@ class HeatPumpOptimizer:
             ),
             upper_temp_trajectory=upper_temps.tolist(),
             lower_temp_trajectory=lower_temps.tolist(),
+            source_kw_schedule=source_report[0], source_fuel_cost=source_report[1],
             solar_gain_trajectory=[
                 self.model.compute_solar_gain(sr) for sr in h.solar_radiation
             ],
@@ -4664,6 +4708,8 @@ class HeatPumpOptimizer:
                 power_caps=power_caps,
                 power_caps_extra=caps_extra_arr,
                 external_heat_kw=external_heat_kw,
+                second_source=weather.second_source,
+                source_cost=priced_source(series.second_source, series.source_cost, n_steps)[1],
                 fuel_sek_per_kwh=series.fuel_sek_per_kwh,
                 valve_targets=valve_targets,
                 humidity=humidity,
@@ -5497,8 +5543,8 @@ class HeatPumpOptimizer:
         # a fixed quadratic penalty.
         comfort_band = np.maximum(comfort_targets - temp_min_bounds, 1.0)
         terminal_cost, terminal_cost_batch = self._terminal_cost(
-            prices, outdoor_temps, h.solar_gains, h.humidity
-        )
+            prices, outdoor_temps, h.solar_gains, h.humidity, end_price(h.second_source, h.source_cost))
+        fuel_cost_of = None if h.source_cost is None else partial(fuel_cost, h.source_cost, dt=dt)
         capacity, capacity_batch = self._grid_terms(h.n_steps, dt, h.start_time)
         energy_cost_of = self._energy_cost_fn(prices, dt)
         start_cost, switch_cost = _start_cost_fn(self, h.compressor_running), _switch_cost_fn(self)
@@ -5523,7 +5569,7 @@ class HeatPumpOptimizer:
             """Compute the total cost with predictive weather anticipation."""
             space_power, dhw_plan_power, heat_power = _shipped_and_received(
                 self, space_power, dhw_plan_power, avail, descent)
-            room_temps, slab_temps, upper_temps, lower_temps, buffer_temps, _, _, _ = (
+            room_temps, slab_temps, upper_temps, lower_temps, buffer_temps, _, _, source_kw = (
                 _space_traj(heat_power, buffer_exo_kw)
             )
 
@@ -5539,9 +5585,9 @@ class HeatPumpOptimizer:
             # Electricity cost, piecewise in PV surplus. ``float()`` is
             # identity on the 1-D branch's return and states it.
             drawn = combined if heat_power is space_power else heat_power + (0.0 if dhw_plan_power is None else dhw_plan_power)
-            energy_cost = (
-                float(energy_cost_of(drawn)) * self.config.price_weight
-            )
+            energy_cost = float(energy_cost_of(drawn)) * self.config.price_weight
+            if fuel_cost_of is not None:  # inside the objective both arms score (#4001)
+                energy_cost = energy_cost + fuel_cost_of(source_kw) * self.config.price_weight
 
             penalty, comfort_cost = self._comfort_terms(
                 room_temps, upper_temps, lower_temps,
@@ -5614,6 +5660,7 @@ class HeatPumpOptimizer:
                 temp_min_bounds=temp_min_bounds,
                 temp_max_bounds=temp_max_bounds,
                 comfort_band=comfort_band,
+                fuel_cost_of=fuel_cost_of,
             )
 
         return (
@@ -5744,7 +5791,7 @@ class HeatPumpOptimizer:
             buffer_temps,
             _,
             wood_temps,
-            _,
+            source_kw,
         ) = _space_traj(_shipped_and_received(self, optimal_power, None, None)[2])
         # The achieved objective, for candidate comparison across valve
         # schedules. One extra evaluation, robust on the failure path too.
@@ -5758,11 +5805,7 @@ class HeatPumpOptimizer:
         predicted_cost = float(paid_cost_of(optimal_power))
 
         optimized_end = self._replay_end_state(
-            initial_state, optimal_power, outdoor_temps, wind_speeds,
-            precipitation, solar_radiation, dt,
-            external_heat_kw=h.external_heat_kw,
-            valve_targets=h.valve_targets, humidity=h.humidity,
-        )
+            initial_state, optimal_power, weather, dt, valve_targets=h.valve_targets)
         deferred_cost = self._settle_horizon(
             h, weather, comfort_targets, _sharing_wood_side(baseline_end, optimized_end), optimized_end, baseline_cost,
         )
@@ -5793,6 +5836,7 @@ class HeatPumpOptimizer:
             deferred_cost=deferred_cost,
             fuel_cost=fuel_cost,
             baseline_power=baseline_power,
+            source_kw=source_kw,
         )
 
     # ------------------------------------------------------------------
@@ -5998,7 +6042,7 @@ class HeatPumpOptimizer:
         shipped = _lowest_arm(self, arm_through, h.branch_descents)
         optimal_space, optimal_dhw, status, heat_space = shipped.space, shipped.dhw, shipped.status, shipped.heat
         published_end, achieved_objective = shipped.end, shipped.objective_value
-        room_temps, slab_temps, upper_temps, lower_temps, dhw_temps, buffer_temps, wood_temps, _ = shipped.walk
+        room_temps, slab_temps, upper_temps, lower_temps, dhw_temps, buffer_temps, wood_temps, source_kw = shipped.walk
 
         # Baseline cost. The reference holds the comfort schedule, not the comfort the plan
         # delivered (#2255): the baseline must not move with the plan's start.
@@ -6066,6 +6110,7 @@ class HeatPumpOptimizer:
             dhw_ready=dhw_ready_temps,
             dhw_legionella_step=dhw_plan.legionella_step,
             dhw_floors=dhw_floor_temps,
+            source_kw=source_kw,
             predictive_info={
                 "dhw_peak_usage_hours": [
                     int(step_hours[idx]) % 24
@@ -6553,14 +6598,9 @@ class HeatPumpOptimizer:
         self,
         initial_state: ThermalState,
         power_schedule: np.ndarray,
-        outdoor_temps: np.ndarray,
-        wind_speeds: np.ndarray,
-        precipitation: np.ndarray,
-        solar_radiation: np.ndarray,
+        weather: WeatherSeries,
         dt: float,
-        external_heat_kw: np.ndarray | None = None,
         valve_targets: np.ndarray | None = None,
-        humidity: np.ndarray | None = None,
     ) -> ThermalState:
         """Final state after running a power schedule through the model.
 
@@ -6568,7 +6608,12 @@ class HeatPumpOptimizer:
         state rebuilt from them silently falls back to defaults for the zone and
         buffer temperatures. Replaying the schedule keeps every part of the
         state consistent with the model in both single and two-zone mode.
+        ``weather`` is the plan's, its free heat and priced source included.
         """
+        outdoor_temps, external_heat_kw, humidity, second_source = (
+            weather.outdoor_temps, weather.external_heat_kw, weather.humidity, weather.second_source)
+        wind_speeds, precipitation, solar_radiation = weather_or_calm(
+            len(power_schedule), weather.wind_speeds, weather.precipitation, weather.solar_radiation)
         state = initial_state
         for i in range(len(power_schedule)):
             state = self.model.simulate_step(
@@ -6585,6 +6630,7 @@ class HeatPumpOptimizer:
                     else None
                 ),
                 humidity=_step_humidity(humidity, i),
+                source=None if second_source is None else second_source.at(i),
             )
         return state
 
diff --git a/custom_components/heatpump_optimizer/price_model.py b/custom_components/heatpump_optimizer/price_model.py
index c31fd7e899..08c871ec72 100644
--- a/custom_components/heatpump_optimizer/price_model.py
+++ b/custom_components/heatpump_optimizer/price_model.py
@@ -30,7 +30,7 @@ from __future__ import annotations
 
 import logging
 from dataclasses import dataclass, field
-from datetime import datetime, timedelta
+from datetime import date, datetime, timedelta
 from typing import Any, Iterable, Mapping
 
 import aiohttp
@@ -477,16 +477,30 @@ class PriceShapeLearner:
         self.model = PriceShapeModel.from_dict(stored.get("model"))
         days = stored.get("days_seen")
         if isinstance(days, list):
-            self.days_seen = _newest_days(str(d) for d in days)
+            self.days_seen = _newest_days(d for d in days if is_iso_day(d))
         qdays = stored.get("quarter_days_seen")
         if isinstance(qdays, list):
-            self.quarter_days_seen = _newest_days(str(d) for d in qdays)
+            self.quarter_days_seen = _newest_days(d for d in qdays if is_iso_day(d))
 
     def adopt_model(self, payload: dict[str, Any]) -> None:
         """A snapshot's model (the drift rollback); the days already folded stay folded."""
         self.model = PriceShapeModel.from_dict(payload)
 
 
+def is_iso_day(value: Any) -> bool:
+    """Whether ``value`` is the ISO day a writer stores, ``date.isoformat``'s text.
+
+    The seen-day loader and the store's ``day`` domain share this one rule:
+    ``strptime("%Y-%m-%d")`` also reads a non-padded ``2026-1-5``, and
+    ``date.fromisoformat`` an ISO week date ``2026-W01-1`` (Python 3.11+);
+    either sorts after every real day and would evict one.
+    """
+    try:
+        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
+    except ValueError:
+        return False
+
+
 def _newest_days(days: Iterable[str]) -> set[str]:
     """The newest ``DAYS_SEEN_RETENTION`` ISO days: one bound for memory and store (#3795)."""
     return set(sorted(days)[-DAYS_SEEN_RETENTION:])
diff --git a/custom_components/heatpump_optimizer/price_tiles.py b/custom_components/heatpump_optimizer/price_tiles.py
index dceec98459..709c758575 100644
--- a/custom_components/heatpump_optimizer/price_tiles.py
+++ b/custom_components/heatpump_optimizer/price_tiles.py
@@ -308,6 +308,13 @@ def _aware(stamp: Any) -> bool:
         return False
 
 
+def _overrides(name: str, raw: Any, admit: Callable[[str, Any], bool]) -> dict[str, Any]:
+    """A tile's stored overrides, each its own record: a bad one costs only itself."""
+    if not isinstance(raw, Mapping):
+        return {}
+    return {"overrides": {k: v for k, v in raw.items() if admit(name, {"overrides": {k: v}})}}
+
+
 def restore(out: dict[str, dict[str, Any]], raw: Any, admit: Callable[[str, Any], bool]) -> None:
     """Load the ledger store's tiles into the book ``out``, each field and
     each day admitted on its own, so one bad day costs that day and not the
@@ -319,7 +326,8 @@ def restore(out: dict[str, dict[str, Any]], raw: Any, admit: Callable[[str, Any]
         if not isinstance(tile, Mapping) or not isinstance(tile.get("days"), list):
             continue
         days = [d for d in tile["days"] if isinstance(d, dict) and admit(name, {"days": [d]})]
-        kept = {k: v for k, v in tile.items() if k != "days" and admit(name, {k: v})}
+        kept = {k: v for k, v in tile.items() if k not in ("days", "overrides") and admit(name, {k: v})}
+        kept.update(_overrides(name, tile.get("overrides"), admit))
         if not _aware(kept.get("computed_at")):
             kept.pop("computed_at", None)  # a naive stamp is no instant (F3.1)
         if days:
diff --git a/custom_components/heatpump_optimizer/silent_mode.py b/custom_components/heatpump_optimizer/silent_mode.py
index b645198f1e..aa13c75796 100644
--- a/custom_components/heatpump_optimizer/silent_mode.py
+++ b/custom_components/heatpump_optimizer/silent_mode.py
@@ -71,6 +71,8 @@ def caps(
     weekday when the spec names days. Inside a window the ceiling is
     ``max(fraction, CAPACITY_FLOOR_FRACTION) * p_max``; outside it, nameplate.
     """
+    # An early-out before the step walk: a fraction of 1.0, a zero nameplate or
+    # an empty horizon would cap nothing anyway; a negative horizon would raise.
     if fraction >= 1.0 or p_max <= 0.0 or n_steps <= 0:
         return None
     if not windows and weekly is None:
diff --git a/custom_components/heatpump_optimizer/store.py b/custom_components/heatpump_optimizer/store.py
index c1f766bf7f..39096dbfde 100644
--- a/custom_components/heatpump_optimizer/store.py
+++ b/custom_components/heatpump_optimizer/store.py
@@ -56,7 +56,7 @@ from .flow_lift import FLOW_BIAS_CLAMP_K, FLOW_SUPPLY_MAX_C
 from .freq_control import FREQ_DECILES, FREQ_MAX_KW_PER_HZ
 from .ledger import BILLED_LINES, migrate_ledger_v1
 from .price_model import (
-    QUARTER_FACTOR_MAX, QUARTER_FACTOR_MIN, RESIDUAL_VAR_MAX, SHAPE_MAX, SHAPE_MIN,
+    QUARTER_FACTOR_MAX, QUARTER_FACTOR_MIN, RESIDUAL_VAR_MAX, SHAPE_MAX, SHAPE_MIN, is_iso_day,
 )
 from .issues import create_issue
 from .log_latch import log_held
@@ -252,7 +252,7 @@ _KINDS: dict[str, Any] = {
     "text": lambda v, d: isinstance(v, str),
     "choice": lambda v, d: any(v == m and isinstance(v, bool) == isinstance(m, bool) for m in d.choices),
     "instant": lambda v, d: _parses(v, datetime.fromisoformat, 16) and v[10] in "T ",
-    "day": lambda v, d: len(str(v)) == 10 and _parses(v, date.fromisoformat, 10),
+    "day": lambda v, d: is_iso_day(v),
     "month": lambda v, d: len(str(v)) == 7 and _parses(f"{v}-01", date.fromisoformat, 10),
 }
 
@@ -309,6 +309,13 @@ _RESTATED = "ledger.restate_total re-derives them from the receipt's own lines o
 _DHW_INTENSITY = Domain("real", 0.0, 3.5, whole=_PROFILE)
 
 _WRITTEN = "an unreadable value or time drops the slot's (value, at) pair"
+_LINE = "a line's kWh and SEK are one billed amount: an unreadable half drops the line"
+_MEAN = "a meta mean's sum and count are one: an unreadable half drops the mean"
+_RECEIPT = "a receipt's month, lines, reasons and totals reconcile together: one unreadable drops the receipt"
+_COMPARISON = "the contract comparison is one computed result: one unreadable field drops it"
+_BOOK_PAIR = "an unreadable half reads its accumulator pair as the absent-data zeros"
+_ADVICE = "the fuse advice is one computation, recomputed at its next run: one unreadable field drops it"
+_TILE_DAY = "a tile day's sum and count are one record: an unreadable cell drops the day"
 _DRAW_KEY = "the configuration keys the record: unreadable, the samples and the latch are dropped with it"
 #: ``DrawRange.from_dict`` keeps a record and drops an unreadable row: one
 #: sample (drawn, asked) or one ceiling reading (drawn, when) is read whole,
@@ -317,8 +324,21 @@ _DRAW_ROW = "an unreadable cell drops its row's sample, or its command pair, nev
 #: A metered running draw: one at or below standby is not a running one, and is dropped.
 _RUNNING_KW = Domain("real", math.nextafter(RUNNING_FLOOR_KW, math.inf))
 
+_PROMISE = "an unreadable part drops its pending (due, lead, predicted) promise"
+#: ``DefrostDerate.from_dict``: a bucket is its cell in each parallel grid.
+_BUCKET_CELLS = "a bucket is its cell in each parallel grid: an unreadable one restarts the bucket"
+#: ``PeakTracker.from_dict``: the open window's accumulators restart together.
+_WINDOW = "the open window's accumulators are one state: an unreadable one restarts the window"
+#: ``ComfortLearner.from_dict``: the estimator is the learned weight with its evidence.
+_ESTIMATOR = "the comfort estimator is one state: an unreadable part restarts it, history kept"
+
+#: ``_stored_peaks`` drops a bad peak with its label (``PeakTracker`` slices the labels to the peaks).
+_PEAKS = "the billed-peak mean ranks the peaks, zipped with `peak_days`"
+
 _ACCURACY: dict[str, Domain | str] = {
-    "samples/#/t": _AT, "samples/#/predicted_power_kw": _Z0,
+    # A sample is one interval's row: an unreadable stamp drops it (AccuracySample.from_dict).
+    "samples/#/t": _AT._replace(whole="an unreadable stamp drops its sample row"),
+    "samples/#/predicted_power_kw": _Z0,
     # predicted_cost: None for an interval no price covered (#2229).
     **{f"samples/#/{k}": _N for k in (
         "actual_power_kw", "predicted_temp", "actual_temp", "predicted_cost", "actual_cost",
@@ -329,9 +349,10 @@ _ACCURACY: dict[str, Domain | str] = {
     "lead_sigma/~": Domain("choice", choices=_LEADS), "lead_sigma/*": _Z,
     "lead_counts/~": Domain("choice", choices=_LEADS), "lead_counts/*": Domain("int", 1),
     # A promise falls due at its lead: up to the longest bucket ahead (D1-s2-01).
-    "lead_pending/#/0": Domain("instant", ahead_h=max(LEAD_BUCKETS)),
-    "lead_pending/#/1": Domain("choice", choices=LEAD_BUCKETS),
-    "lead_pending/#/2": _R,
+    # A pending promise is one (due, lead, predicted) triple, kept or dropped whole.
+    "lead_pending/#/0": Domain("instant", ahead_h=max(LEAD_BUCKETS), whole=_PROMISE),
+    "lead_pending/#/1": Domain("choice", choices=LEAD_BUCKETS, whole=_PROMISE),
+    "lead_pending/#/2": _R._replace(whole=_PROMISE),
     # #1936: the last restore -- pairs before it never feed a refit.
     "evidence_since": _AT,
     # R9-UX-6: the plan's day-ahead promise per local date (plan_promise).
@@ -344,7 +365,7 @@ _ACCURACY: dict[str, Domain | str] = {
     # nothing commanded the draw; and the readings taken at the gate.
     "draw/samples/#/2": _N._replace(whole=_DRAW_ROW),
     "draw/samples/#/3": _N._replace(whole=_DRAW_ROW),
-    "draw/idle/#": _Z,
+    "draw/idle/#": _Z._replace(order_free="DrawRange.idle_kw reads the idle readings as a multiset (their median)"),
     # R10-CEILING-PROBE: the experiment's ceiling-commanded draws, each beside
     # its interval's start in epoch seconds, and the overdraws since.
     "draw/ceiling/#/0": _RUNNING_KW._replace(whole=_DRAW_ROW),
@@ -390,10 +411,15 @@ _COP_WATCH: dict[str, Domain] = {
     "cop_baseline_measured/~": _TEXT, "cop_baseline_measured/*/0": Domain("real", _POS),
     "cop_baseline_measured/*/1": Domain("int", 1),
 }
+#: ``_learned_pair`` (coordinator.py) reads a bucket's [value, count] whole or drops it.
+_BUCKET = "a bucket's value and its sample count are one entry: an unreadable half drops the pair"
 _UNMEASURED = "an earlier release's COP watch, no sample of it measured: the loader reads only the _measured keys"
+_READING = "the measurement is one reading: an unreadable time, COP or tank temperature drops it whole"
+_FLOW_STATE = "the bias and its sample count are one estimator state: an unreadable half restarts the learner"
 #: ``debugger._repair`` keeps a stored cycle row whole or drops it: one bad
 #: cell leaves a row no single cycle wrote.
 _CYCLE_ROW = "a row with a cell outside its domain is dropped whole (debugger._repair)"
+_SNAPSHOT_ROW = "a snapshot with a cell outside its domain is dropped whole (debugger._repair)"
 #: ``off_restore._entry_of``: a baseline is the entity beside its value.
 _COMMAND = "a manual plan is one user command: one unreadable field discards it whole"
 _ARMED = "an entity without its baseline value, or a value without its entity, reads as no baseline"
@@ -423,8 +449,11 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
         c.CONF_COP_SCALE: Domain("real", c.COP_SCALE_MIN, c.COP_SCALE_MAX),
         **{f"{k}_samples": _COUNT for k in ("buffer_cooling", "house_heat_loss", "lower_floor_loss", "cop")},
         # MeasuredCop.from_dict: the learner refuses a COP at or under 0.1 before rounding.
-        "measured_cop/cop": Domain("real", 0.1, null=True),
-        "measured_cop/curve_dhw": _FLAG, "measured_cop/dhw_temp": _N, "measured_cop/at": _AT0,
+        # The measurement (at, cop, and the tank temperature it was taken at)
+        # is one reading: MeasuredCop.from_dict drops it whole on any bad part.
+        "measured_cop/cop": Domain("real", 0.1, null=True, whole=_READING),
+        "measured_cop/curve_dhw": _FLAG, "measured_cop/dhw_temp": _N._replace(whole=_READING),
+        "measured_cop/at": _AT0._replace(whole=_READING),
         # R11-OUTSIDE-SELF-SETTING-PUMP: MeasuredCop.from_dict reads it apart from the measurement.
         "measured_cop/scale_response": Domain("choice", choices=(ASK_PENDING, ASK_FOLLOWS, ASK_IGNORED)),
         "measured_cop/scale_base": Domain("real", c.COP_SCALE_MIN, c.COP_SCALE_MAX, null=True),
@@ -433,6 +462,8 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
         **{f"vent_cusum/{f}": d for f, d in (("tripped", _FLAG), ("evidence/#", _TEXT), ("last_fed", _AT0))},
         **_COP_WATCH,
         **{k.replace("_measured", "", 1): d._replace(unread=_UNMEASURED) for k, d in _COP_WATCH.items()},
+        **{f"cop_baseline_measured/*/{i}": _COP_WATCH[f"cop_baseline_measured/*/{i}"]._replace(whole=_BUCKET)
+           for i in (0, 1)},
         # The open-window detector's fit (#2241, Cusum._departure): None
         # until seeded; a cell no fit can hold drops the whole fit, which
         # re-seeds at the next sample (Cusum.load).
@@ -441,10 +472,10 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
             "real", -REFERENCE_PRIOR_COV, REFERENCE_PRIOR_COV, whole=_REFIT),
         "immersion_events/#": _AT,
         "snow_accum_cm": _Z, "snow_accum_last": _AT0, "last_heavy_snow": _AT0,
-        "capacity_envelope/~": Domain("int"), "capacity_envelope/*/0": Domain("real", _POS),
+        "capacity_envelope/~": Domain("int"), "capacity_envelope/*/0": Domain("real", _POS, whole=_BUCKET),
         # The capping samples: 0 for a bucket only a measured floor has
         # raised (#1955 fold e), which never counts towards capping.
-        "capacity_envelope/*/1": _COUNT,
+        "capacity_envelope/*/1": _COUNT._replace(whole=_BUCKET),
         "solar_aperture/n": _Z, "solar_aperture/mx": _Z, "solar_aperture/my": _R,
         "solar_aperture/cov": _R, "solar_aperture/var": _Z,
         "solar_aperture/scale": Domain("real", c.SOLAR_APERTURE_MIN, c.SOLAR_APERTURE_MAX),
@@ -454,10 +485,13 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
         "curve_learner/comfortable_days": _COUNT, "curve_learner/resets": _COUNT,
         "curve_learner/last_day": _DAY0, "curve_learner/last_step_at": _AT0,
         "freq_map/~": Domain("int", 0, FREQ_DECILES - 1),
-        "freq_map/*/0": Domain("real", _POS, FREQ_MAX_KW_PER_HZ), "freq_map/*/1": _COUNT,
+        "freq_map/*/0": Domain("real", _POS, FREQ_MAX_KW_PER_HZ, whole=_BUCKET),
+        "freq_map/*/1": _COUNT._replace(whole=_BUCKET),
         "freq_fallback": _FLAG,
-        "flow_bias/bias_k": Domain("real", -FLOW_BIAS_CLAMP_K, FLOW_SUPPLY_MAX_C),
-        "flow_bias/samples": _COUNT,
+        # The flow estimator's state: a bias without the evidence behind it is
+        # no estimate, so an unreadable half restarts the inert learner.
+        "flow_bias/bias_k": Domain("real", -FLOW_BIAS_CLAMP_K, FLOW_SUPPLY_MAX_C, whole=_FLOW_STATE),
+        "flow_bias/samples": _COUNT._replace(whole=_FLOW_STATE),
         "updated_at": _AT,
     },
     "price_model": {
@@ -466,27 +500,38 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
         "model/days/#": Domain("int", 0, whole=_PAIR),
         "model/quarter_days/#": Domain("int", 0, whole=_PAIR),
         "model/residual_var/#/#": Domain("real", 0.0, RESIDUAL_VAR_MAX, whole=_PAIR),
-        "days_seen/#": _DAY, "quarter_days_seen/#": _DAY,
+        # Sets of day keys: PriceShapeLearner.restore drops an unreadable day alone.
+        **{f"{k}/#": _DAY._replace(order_free="_newest_days reads the days as a set, ranked by date")
+           for k in ("days_seen", "quarter_days_seen")},
     },
     "accuracy": {
         **{f"accuracy/{k}": d for k, d in _ACCURACY.items()},
         "dhw_accuracy": "accuracy/accuracy",
         "defrost/version": Domain("int", STORE_VERSION, STORE_VERSION),
-        "defrost/factors/#/#": Domain("real", DERATE_MIN, DERATE_MAX),
-        "defrost/duty/#/#": Domain("real", 0.0, 1.0),
-        **{f"defrost/{k}/#/#": _COUNT for k in ("counts", "duty_counts", "duty_events")},
-        "peaks/month": Domain("month", null=True), "peaks/peaks/#": _Z,
+        "defrost/factors/#/#": Domain("real", DERATE_MIN, DERATE_MAX, whole=_BUCKET_CELLS),
+        "defrost/duty/#/#": Domain("real", 0.0, 1.0, whole=_BUCKET_CELLS),
+        **{f"defrost/{k}/#/#": _COUNT._replace(whole=_BUCKET_CELLS) for k in ("counts", "duty_counts")},
+        "defrost/duty_events/#/#": _COUNT,
+        "peaks/month": Domain("month", null=True),
+        "peaks/peaks/#": _Z._replace(order_free=_PEAKS),
         "peaks/peak_days/#": _DAY0, "peaks/window_key": Domain("text", null=True),
-        "peaks/closed_month": Domain("month", null=True), "peaks/closed_peaks/#": _Z,
-        "peaks/window_sum": _Z, "peaks/window_wsum": _Z, "peaks/window_weight": _Z,
-        "peaks/window_samples": _COUNT, "peaks/window_factor": Domain("real", 0.0, 1.0),
+        "peaks/closed_month": Domain("month", null=True),
+        "peaks/closed_peaks/#": _Z._replace(order_free="the closed month's billed-peak mean ranks its peaks"),
+        **{f"peaks/{k}": _Z._replace(whole=_WINDOW) for k in ("window_sum", "window_wsum", "window_weight")},
+        "peaks/window_samples": _COUNT._replace(whole=_WINDOW),
+        "peaks/window_factor": Domain("real", 0.0, 1.0, whole=_WINDOW),
+        # The stored configured weight keys the estimator: unreadable or since
+        # changed, the estimator restarts.
         "comfort/configured_weight": Domain("real", COMFORT_WEIGHT_MIN, COMFORT_WEIGHT_MAX, unread=(
-            "the configured weight is the options' on every load (ComfortLearner.from_dict)")),
-        "comfort/learned_weight": Domain("real", COMFORT_WEIGHT_MIN, COMFORT_WEIGHT_MAX),
-        "comfort/evidence": _R, "comfort/overrides": _COUNT, "comfort/last_update": _AT0,
-        "comfort/history/#/t": _AT,
-        **{f"comfort/history/#/{k}": _R for k in (
-            "delta_c", "indoor_temp", "planned_setpoint", "relative_price")},
+            "the configured weight is the options' on every load (ComfortLearner.from_dict)"),
+            whole="the configured weight keys the comfort estimator: unreadable, the estimator restarts"),
+        "comfort/learned_weight": Domain("real", COMFORT_WEIGHT_MIN, COMFORT_WEIGHT_MAX, whole=_ESTIMATOR),
+        "comfort/evidence": _R._replace(whole=_ESTIMATOR),
+        "comfort/overrides": _COUNT._replace(whole=_ESTIMATOR), "comfort/last_update": _AT0,
+        # One override's row, as record_override writes it: kept or dropped whole.
+        **{f"comfort/history/#/{k}": d._replace(whole="an unreadable cell drops its override's history row")
+           for k, d in (("t", _AT), *((k, _R) for k in (
+               "delta_c", "indoor_temp", "planned_setpoint", "relative_price")))},
         "mode": Domain("choice", choices=tuple(c.OPERATION_MODES)),
     },
     "energy": {
@@ -497,48 +542,58 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
     "ledger": {
         "ledger/months/~": _MONTH, "ledger/months/*/lines/~": _TEXT,
         # MonthlyLedger.add bounds a line to finite only: its kWh are unsigned.
-        "ledger/months/*/lines/*/kwh": _R, "ledger/months/*/lines/*/sek": _R,
-        "ledger/months/*/meta/~": _TEXT, "ledger/months/*/meta/*/sum": _R,
-        "ledger/months/*/meta/*/count": Domain("int", 1),
+        # A line and a meta mean are each one record (ledger._clean_month).
+        "ledger/months/*/lines/*/kwh": _R._replace(whole=_LINE), "ledger/months/*/lines/*/sek": _R._replace(whole=_LINE),
+        "ledger/months/*/meta/~": _TEXT, "ledger/months/*/meta/*/sum": _R._replace(whole=_MEAN),
+        "ledger/months/*/meta/*/count": Domain("int", 1, whole=_MEAN),
         "starts/lifetime": _COUNT, "starts/months/~": _MONTH,
         "starts/months/*": Domain("int", 1), "starts/running": _FLAG,
-        "month_reports/~": _MONTH, "month_reports/*/month": _MONTH,
+        # A receipt's reconciling set is one record (ledger.stored_reports);
+        # each other field of it is its own.
+        "month_reports/~": _MONTH, "month_reports/*/month": _MONTH._replace(whole=_RECEIPT),
         **{f"month_reports/*/{k}/~": _TEXT for k in ("lines", "reasons")},
-        **{f"month_reports/*/{k}/*/kwh": _R for k in ("lines", "reasons")},
-        **{f"month_reports/*/{k}/*/sek": _R for k in ("lines", "reasons")},
-        "month_reports/*/total_kwh": _R,
+        **{f"month_reports/*/{k}/*/{e}": _R._replace(whole=_RECEIPT)
+           for k in ("lines", "reasons") for e in ("kwh", "sek")},
+        "month_reports/*/total_kwh": _R._replace(whole=_RECEIPT),
         "month_reports/*/total_sek": Domain("real", unread=_RESTATED),
         "month_reports/*/compressor_starts": _COUNT,
-        "month_reports/*/reasons_reconcile": Domain("flag", null=True),
+        "month_reports/*/reasons_reconcile": Domain("flag", null=True, whole=_RECEIPT),
         "month_reports/*/mean_spot_price": _R,
         # R9-UX-6: the billed lines the total adds, and the peak the capacity line prices.
         "month_reports/*/basis/#": Domain("choice", choices=BILLED_LINES, unread=_RESTATED),
         "month_reports/*/capacity_peak_kw": _Z,
-        "month_reports/*/contract_comparison/month": _MONTH,
-        "month_reports/*/contract_comparison/kwh": _R,
-        **{f"month_reports/*/contract_comparison/{k}": _R for k in (
-            "hourly_spot_sek", "grid_fee_sek", "monthly_avg_spot_sek", "fixed_sek",
+        # The contract comparison is one computed result within the receipt.
+        "month_reports/*/contract_comparison/month": _MONTH._replace(whole=_COMPARISON),
+        **{f"month_reports/*/contract_comparison/{k}": _R._replace(whole=_COMPARISON) for k in (
+            "kwh", "hourly_spot_sek", "grid_fee_sek", "monthly_avg_spot_sek", "fixed_sek",
             "load_profile_value_per_kwh")},
         "month_reports/*/contract_comparison/cheapest": Domain(
-            "choice", choices=("hourly_spot", "monthly_avg_spot", "fixed")),
-        "score_day/day": _DAY, "score_day/kwh": _R, "score_day/sek": _R,
-        "score_day/spot_sum": _R, "score_day/spot_h": _Z, "score_day/free_streak": _Z,
+            "choice", choices=("hourly_spot", "monthly_avg_spot", "fixed"), whole=_COMPARISON),
+        # The day book (driving_grade.stored_book): the day keys it, and each
+        # accumulator pair is one record.
+        "score_day/day": _DAY._replace(whole="the day keys the book: unreadable, only the free-day streak stands"),
+        "score_day/kwh": _R._replace(whole=_BOOK_PAIR), "score_day/sek": _R._replace(whole=_BOOK_PAIR),
+        "score_day/spot_sum": _R._replace(whole=_BOOK_PAIR), "score_day/spot_h": _Z._replace(whole=_BOOK_PAIR),
+        "score_day/free_streak": _Z,
         "operation_score": Domain("real", 0.0, 100.0, null=True),
-        "score_day/kwh_lo": _R, "score_day/sek_lo": _R,
+        "score_day/kwh_lo": _R._replace(whole=_BOOK_PAIR), "score_day/sek_lo": _R._replace(whole=_BOOK_PAIR),
         "operation_drivers/~": Domain("choice", choices=("cheap_hours", "dear_hours")),
         "operation_drivers/*": _R,
-        "fuse_advisor/month": _MONTH, "fuse_advisor/current_fuse_a": Domain("real", _POS),
-        "fuse_advisor/candidate_fuse_a": Domain("real", _POS),
-        "fuse_advisor/candidate_kw": Domain("real", _POS), "fuse_advisor/feasible": _FLAG,
-        "fuse_advisor/comfort_shortfall_c": _Z, "fuse_advisor/worst_margin_kw": _R,
-        "fuse_advisor/cost_delta_sek_month": _N, "fuse_advisor/error": _TEXT,
+        # One computation, recomputed at its next run (_stored_fuse_advisor).
+        **{f"fuse_advisor/{k}": d._replace(whole=_ADVICE) for k, d in (
+            ("month", _MONTH), ("current_fuse_a", Domain("real", _POS)),
+            ("candidate_fuse_a", Domain("real", _POS)), ("candidate_kw", Domain("real", _POS)),
+            ("feasible", _FLAG), ("comfort_shortfall_c", _Z), ("worst_margin_kw", _R),
+            ("cost_delta_sek_month", _N), ("error", _TEXT))},
         "fuse_advisor_at": _AT0,
         # The price tiles' horizon (price_tiles.py): the shadow solve's
         # overrides, and per local day the sum and count of its monthly figures.
         "price_tiles/~": Domain("choice", choices=TILE_NAMES),
         "price_tiles/*/overrides/~": _TEXT, "price_tiles/*/overrides/*": _R,
-        "price_tiles/*/days/#/day": _DAY, "price_tiles/*/days/#/sum": _R,
-        "price_tiles/*/days/#/count": Domain("int", 1),
+        # A day row is one record; price_tiles.restore drops it alone.
+        "price_tiles/*/days/#/day": _DAY._replace(whole=_TILE_DAY),
+        "price_tiles/*/days/#/sum": _R._replace(whole=_TILE_DAY),
+        "price_tiles/*/days/#/count": Domain("int", 1, whole=_TILE_DAY),
         "price_tiles/*/min_room_temperature": _N, "price_tiles/*/computed_at": _AT,
     },
     "dhw_profile": {
@@ -548,7 +603,8 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
         "updated_at": _AT,
     },
     "dhw_draws": {
-        "reservoirs/~": _TEXT, "reservoirs/*/#": _Z, "open_label": Domain("text", null=True),
+        "reservoirs/~": _TEXT, "open_label": Domain("text", null=True),
+        "reservoirs/*/#": _Z._replace(order_free="DrawStats.quantile reads a window's events as a multiset"),
         "open_date": _DAY0, "open_kwh": _Z,
     },
     "dhw_legionella": {
@@ -693,7 +749,9 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
             # #2271: the release that wrote the row (#2209's forward-carry).
             "version": _TEXT,
         }.items()},
-        "snapshots/#/t": _AT, "snapshots/#/cycle": _COUNT, "snapshots/#/data": _TEXT,
+        # A snapshot is one row (t, cycle, data): ``debugger._kept`` keeps it or drops it.
+        **{f"snapshots/#/{k}": d._replace(whole=_SNAPSHOT_ROW)
+           for k, d in (("t", _AT), ("cycle", _COUNT), ("data", _TEXT))},
         # #1940: the self-tests' results, as their JSON text (the snapshots' precedent).
         "self_tests": _TEXT,
         # #2814: when they ran, so a download can say how old they are.
diff --git a/custom_components/heatpump_optimizer/thermal_model.py b/custom_components/heatpump_optimizer/thermal_model.py
index 90fc31c3ce..b858154305 100644
--- a/custom_components/heatpump_optimizer/thermal_model.py
+++ b/custom_components/heatpump_optimizer/thermal_model.py
@@ -3090,6 +3090,7 @@ class WeatherSeries:
             solar_radiation=h.solar_radiation,
             humidity=h.humidity,
             external_heat_kw=h.external_heat_kw,
+            second_source=h.second_source,
         )
 
 
diff --git a/custom_components/heatpump_optimizer/topology.py b/custom_components/heatpump_optimizer/topology.py
index 74e7475c9b..541966cf5e 100644
--- a/custom_components/heatpump_optimizer/topology.py
+++ b/custom_components/heatpump_optimizer/topology.py
@@ -818,14 +818,16 @@ def _positional(layout: Layout) -> Layout:
 
 
 def _slot_labels(p: ThermalParameters, zone_emitters: Mapping[str, str | None]) -> dict[str, str]:
-    """The slots titled by what their probe measures on this install.
-
-    The floor-loop return probe is drawn in the lower-zone box and sits on
-    that zone's emitter loop, so a radiator answer names it as such. A buffer
-    the model does not run as a store is the system's water, and its probe is
-    titled by that role, as the card titles the box (R11 D12 G6).
+    """Every slot's title on this install, by what its probe measures.
+
+    The one table each published row naming a slot reads: the setup
+    diagram's slots and the sensor advisor's candidates. The floor-loop
+    return probe is drawn in the lower-zone box and sits on that zone's
+    emitter loop, so a radiator answer names it as such. A buffer the model
+    does not run as a store is the system's water, and its probe is titled
+    by that role, as the card titles the box (R11 D12 G6).
     """
-    labels = {}
+    labels = {key: label for key, _place, label, _domains, _class in _SLOTS}
     if zone_emitters["lower_zone"] == "radiators":
         labels[CONF_FLOOR_RETURN_TEMP_ENTITY] = "Radiator loop return"
     if not p.buffer_is_store:
@@ -1545,10 +1547,8 @@ def rank_sensor_advisor(
             *buffer_cooling_rate_bounds(params.buffer_tank_volume),
         ),
     }
-    labels = {
-        key: _tr(label, language)
-        for key, _place, label, _domains, _class in _SLOTS
-    }
+    titles = _slot_labels(params, _zone_emitters(config, two_zone=params.two_zone_enabled))
+    labels = {key: _tr(title, language) for key, title in titles.items()}
     rows: list[SensorAdvisorRow] = []
     for key in candidates:
         lane = lanes.get(key)
diff --git a/custom_components/heatpump_optimizer/valve_store.py b/custom_components/heatpump_optimizer/valve_store.py
index ff86af2611..f9faa649a0 100644
--- a/custom_components/heatpump_optimizer/valve_store.py
+++ b/custom_components/heatpump_optimizer/valve_store.py
@@ -336,6 +336,54 @@ def source_track(series: SecondSource | None, track: np.ndarray) -> np.ndarray |
     return None if series is None else track
 
 
+def priced_source(
+    series: SecondSource | None, cost: Any, n_steps: int,
+) -> tuple[SecondSource | None, np.ndarray | None]:
+    """The source a solve plans and its cost per kWh of heat, ``n_steps``
+    long (R11-OUTSIDE-HYBRID-SOURCE-P2, #4001, Markus8510).
+
+    A step with no finite, non-negative cost carries no capacity: a source
+    the plan cannot price is not planned. No capacity on any step is
+    ``(None, None)``, the solve without a source bit for bit.
+    """
+    if series is None or cost is None:
+        return None, None
+    head = np.asarray(cost, dtype=float)[:n_steps]
+    cost = np.pad(head, (0, n_steps - head.size), constant_values=np.nan)
+    priced = np.isfinite(cost) & (cost >= 0.0)
+    cap = np.clip(np.asarray(series.capacity_kw, dtype=float), 0.0, None)[:n_steps]
+    capacity = np.where(priced, np.pad(cap, (0, n_steps - cap.size)), 0.0)
+    if not np.any(capacity > 0.0):
+        return None, None
+    return replace(series, capacity_kw=capacity), np.where(priced, cost, 0.0)
+
+
+def fuel_cost(cost: np.ndarray, source_kw: np.ndarray, dt: float) -> float:
+    """The source's fuel over one trajectory, money: per step its cost times
+    its delivered kW times ``dt``. ``math.fsum`` over the elementwise
+    products, so a batch twin running it per row agrees bit for bit whatever
+    the row's memory layout (``fixer.md`` step 15)."""
+    return math.fsum((cost * source_kw).tolist()) * dt
+
+
+def fuel_report(
+    cost: np.ndarray | None, source_kw: np.ndarray | None, dt: float,
+) -> tuple[list[float] | None, float | None]:
+    """A plan's source kW per step and its fuel, money; ``(None, None)``
+    without a source."""
+    if cost is None or source_kw is None:
+        return None, None
+    return source_kw.tolist(), fuel_cost(cost, source_kw, dt)
+
+
+def end_price(series: SecondSource | None, cost: np.ndarray | None) -> float | None:
+    """The source's cost per kWh of heat at the horizon's last step, ``None``
+    where it is off there: the price a terminal refill is capped at."""
+    if series is None or cost is None or not series.capacity_kw[-1] > 0.0:
+        return None
+    return float(cost[-1])
+
+
 def source_active(source: SourceStep | None) -> bool:
     """Whether a step's source delivers at all: off is ``None`` or no capacity."""
     return source is not None and source.capacity_kw > 0.0
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index a677e0ac6b..d66030dd81 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -11,7 +11,7 @@
 
 const CARD_TAG = "heatpump-optimizer-card";
 const EDITOR_TAG = "heatpump-optimizer-card-editor";
-const CARD_VERSION = "10.3.0";
+const CARD_VERSION = "10.3.1";
 
 // Home Assistant's default --primary-color (#03a9f4) is 2.63:1 on a white
 // card — too light for text or for white label text on a filled button.
diff --git a/dev/audit/harnesses/coil_wood_pairing.py b/dev/audit/harnesses/coil_wood_pairing.py
new file mode 100644
index 0000000000..076acf2f27
--- /dev/null
+++ b/dev/audit/harnesses/coil_wood_pairing.py
@@ -0,0 +1,130 @@
+"""Drive the coil-wood pairing span of tests/features_model.py (R11-NIGHTLY-COLD-RANK P1).
+
+    python3 dev/audit/harnesses/coil_wood_pairing.py live     # the span as landed
+    python3 dev/audit/harnesses/coil_wood_pairing.py forced   # three arms, the both arm shipped
+    python3 dev/audit/harnesses/coil_wood_pairing.py mutants  # the pairing's hand mutants
+
+Run from the repository root, under
+tools/audit/seat/cloud-setup.sh --kernels for the per-kernel figures. The span
+is cut from the script by its section title and run alone behind the script's
+own import header, so the driver measures the landed text, never a copy.
+`live` prints the pairing (gaps and the build site of P, B and Q). `forced`
+runs _lowest_arm with branch=True and _better_objective returning its left
+argument, so the both arm ships and _UNPRICED runs last, and prints beside it
+main's old pairing (the last build whose schedule equals the published one).
+`mutants` applies each mutant the design names and prints KILLED or SURVIVED
+with the checks that went red.
+"""
+from __future__ import annotations
+
+import os
+import subprocess
+import sys
+import tempfile
+from pathlib import Path
+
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
+SCRIPT = ROOT / "tests" / "features_model.py"
+TITLE = 'R.section("The DHW planner prices the coil at the published plan\'s wood'
+
+FORCED = (
+    "def _wf_lowest_spy(*a, **k):\n    out = _wf_real_lowest(*a, **k)\n",
+    "_wf_real_better = _wf_mod._better_objective\n\n\n"
+    "def _wf_lowest_spy(opt, through, branch):\n"
+    "    _wf_mod._better_objective = lambda left, right: left\n"
+    "    try:\n        out = _wf_real_lowest(opt, through, True)\n"
+    "    finally:\n        _wf_mod._better_objective = _wf_real_better\n",
+)
+REPORT = """
+print("LIVE", _wf_why, [b.site for b in _wf_builds], "walks", len(_wf_walks))
+_old_s = np.asarray(_wf_res.dhw_power_schedule, float)
+_old = [b for b in _wf_builds if np.shape(b.schedule) == _old_s.shape and np.array_equal(b.schedule, _old_s)]
+_old_w = [w for w in _wf_walks
+          if np.array_equal(np.asarray(w.out[4], float), np.asarray(_wf_res.dhw_temp_trajectory, float))]
+if _old and _old_w and _old[-1].wood is not None:
+    print("OLD-PAIRING", _old[-1].site, "matches", len(_old),
+          "wood gap %.4f K" % float(np.max(np.abs(np.asarray(_old[-1].wood) - _old_w[-1].read))),
+          "is P:", _old[-1] is _wf_pair(_wf_builds, _wf_joints, _wf_walks, _wf_shipped[-1])[0])
+"""
+MUTANTS = {
+    "B matched by value, not identity": (
+        "[x for x in builds if x.schedule is dhw_in]",
+        "[x for x in builds if np.array_equal(x.schedule, dhw_in)]"),
+    "step 4 (the kept replan) deleted": ("        p = q\n", "        pass\n"),
+    "the adoption tolerance always true": (
+        "and np.allclose(q.schedule, b.schedule, atol=_WF_ADOPT_ATOL)):", "and True):"),
+    "the build's draws window taken as the last call": (
+        "return inside[0] if len(inside) == 1 else None", "return calls[end - 1] if end else None"),
+    "the published walk taken as the last walk": (
+        'walk, why = _wf_one([w for w in walks if w.out is shipped.walk], "published walks")',
+        "walk, why = walks[-1], None"),
+}
+
+
+def _span(src: str) -> tuple[str, str]:
+    """(import header, the span) of the script's text."""
+    start = src.index(TITLE)
+    nxt = src.find("\nR.section(", start + 1)
+    end = src.index("\nsys.exit(R.close(", start) if nxt < 0 else nxt
+    header = src[: src.index("\nR = Results(")]
+    return header, src[start:end]
+
+
+def _run(body: str) -> subprocess.CompletedProcess:
+    with tempfile.TemporaryDirectory() as d:
+        p = Path(d) / "coil_wood_probe.py"
+        p.write_text(body)
+        env = {**os.environ, "PYTHONPATH": os.pathsep.join(
+            [str(ROOT / "tests" / "hastub"), str(ROOT / "tests"), os.environ.get("PYTHONPATH", "")])}
+        return subprocess.run([sys.executable, str(p)], capture_output=True, text=True,
+                              cwd=ROOT / "tests", env=env)
+
+
+def _probe(header: str, span: str, tail: str = "") -> str:
+    return f'{header}\nR = Results("coil-wood pairing")\n{span}\n{tail}\nsys.exit(R.close("COIL-WOOD"))\n'
+
+
+def main(mode: str) -> int:
+    header, span = _span(SCRIPT.read_text())
+    if mode == "forced":
+        if span.count(FORCED[0]) != 1:
+            print("REFUSED: the _lowest_arm spy is not in the span")
+            return 2
+        span = span.replace(FORCED[0], FORCED[1])
+    if mode in ("live", "forced"):
+        r = _run(_probe(header, span, REPORT))
+        print(r.stdout[-3000:] + r.stderr[-2000:])
+        return r.returncode
+    if mode == "mutants":
+        rc = 0
+        for name, (a, b) in MUTANTS.items():
+            if span.count(a) != 1:
+                print("REFUSED", name, ": the mutated text is not in the span once")
+                rc = 2
+                continue
+            r = _run(_probe(header, span.replace(a, b)))
+            red = [ln.strip()[5:120] for ln in r.stdout.splitlines() if ln.strip().startswith("FAIL")]
+            print("KILLED" if r.returncode else "SURVIVED", name, "|", red)
+            rc |= 0 if r.returncode else 1
+        return rc
+    print(__doc__)
+    return 2
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ""))
diff --git a/dev/audit/harnesses/r11_outside_hybrid_source.py b/dev/audit/harnesses/r11_outside_hybrid_source.py
index 03008d893d..defb5da9f3 100644
--- a/dev/audit/harnesses/r11_outside_hybrid_source.py
+++ b/dev/audit/harnesses/r11_outside_hybrid_source.py
@@ -25,6 +25,14 @@ a 20 C house and a 30 C tank, unless a row says otherwise.
 
 The control for the share arm is its perturbation: a law not reading the
 spread or the hold would print one value across each row.
+
+    priced  part 2 (R11-OUTSIDE-HYBRID-SOURCE-P2): the solve with the source's fuel
+            at 0, 0.1, 0.3, 1 and 3 per kWh of heat, prices 1.0 +- 0.8 over the day.
+            Per row the objective of the shipped plan, of pump-never (zeros) and of
+            the request's rule (the pump at its maximum where price / COP is below
+            the fuel's cost, off elsewhere), each scored by the solve's own
+            objective, with the pump kWh and source kWh of the plan. ``off`` is the
+            solve with no source, the null: its objective is the mode-off one.
 """
 
 import math
@@ -109,3 +117,43 @@ for label, two_zone in (("single", False), ("two-zone", True)):
         print(f"cap {label} {cap:>4}: source {float(sc[7].sum()) * 0.25:7.3f} kWh, "
               f"max {float(sc[7].max()):.3f} kW, room {float(sc[0][-1]):.3f} C")
     print(f"cap {label} none: room {float(none[0][-1]):.3f} C")
+
+
+# -- priced: part 2's objective against pump-never and the request's rule.
+from datetime import datetime, timezone  # noqa: E402
+
+from heatpump_optimizer import optimizer as om  # noqa: E402
+
+_PRICES = 1.0 + 0.8 * np.sin(2 * np.pi * (np.arange(N) - 30) / 96.0)
+_captured = []
+_real = om.HeatPumpOptimizer._optimize_space_only
+
+
+def _capture(self, h):
+    _captured.append(h)
+    return _real(self, h)
+
+
+om.HeatPumpOptimizer._optimize_space_only = _capture
+for label, two_zone in (("single", False), ("two-zone", True)):
+    for cost in (None, 0.0, 0.1, 0.3, 1.0, 3.0):
+        p = params(two_zone)
+        opt = om.HeatPumpOptimizer(ThermalModel(p), om.OptimizationConfig())
+        src = None if cost is None else vs.SecondSource(capacity_kw=np.full(N, math.inf), design_spread_k=5.0)
+        state = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
+                             lower_floor_temperature=20.0, buffer_tank_temperature=30.0, outdoor_temperature=OUT)
+        res = opt.optimize(inputs=om.SolveInputs(
+            state=state, start_time=datetime(2026, 1, 10, tzinfo=timezone.utc),
+            forecast=om.ForecastSeries(prices=_PRICES, outdoor_temps=np.full(N, OUT), second_source=src,
+                                       source_cost=None if cost is None else np.full(N, cost))))
+        h = _captured[-1]
+        _, objective, _, _ = opt._solve_objectives(h)
+        cop = opt.model.compute_cop(OUT)
+        rule = np.where(_PRICES / cop < (math.inf if cost is None else cost), p.max_electrical_power, 0.0)
+        plan = float(objective(np.asarray(res.power_schedule)))
+        never, ruled = float(objective(np.zeros(N))), float(objective(rule))
+        print(f"priced {label} {'off' if cost is None else cost:>4}: plan {plan:9.3f} never {never:9.3f} "
+              f"rule {ruled:9.3f} plan<=never {plan <= never} plan<=rule {plan <= ruled}; "
+              f"pump {sum(res.power_schedule) * 0.25:6.2f} kWh source "
+              f"{0.0 if res.source_kw_schedule is None else sum(res.source_kw_schedule) * 0.25:6.2f} kWh")
+om.HeatPumpOptimizer._optimize_space_only = _real
diff --git a/dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py b/dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py
new file mode 100644
index 0000000000..56a46cbfb1
--- /dev/null
+++ b/dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py
@@ -0,0 +1,23 @@
+"""Carry 1 probe: the mixing-valve write target modbus_prefill._plant suggests, over water control x two-zone, against
+docs/configuration.md's row ("flow ... only where the two-zone model is configured").
+
+    python3 -I dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py     (from a checkout root)
+"""
+import re, sys
+sys.path[:0] = ["tests/hastub", "custom_components"]
+from pathlib import Path
+from heatpump_optimizer import modbus_prefill as mp, const
+row = next(l for l in Path("docs/configuration.md").read_text().splitlines() if l.startswith("| What the control entity expects | read from the device"))
+doc_says_two_zone_only = bool(re.search(r"only where the two-zone model is configured", row))
+bad = 0
+for water in (True, False):
+    for two_zone in (True, False):
+        snap = {"r4109": ("number.x", "0" if water else "1", 1.0)}
+        cur = {const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON if two_zone else const.TWO_ZONE_MODE_OFF}
+        got = mp._plant(snap, cur)[const.CONF_MIXING_VALVE_WRITE_TARGET_KIND]
+        doc = "flow" if (water and (two_zone or not doc_says_two_zone_only)) else None
+        ok = (got == mp.WRITE_TARGET_FLOW) == (doc == "flow")
+        bad += not ok
+        print(f"   water={water} two_zone={two_zone}: code {got!r}, doc {doc!r} {'ok' if ok else 'BAD'}")
+print(f"RESULT doc_states_two_zone_condition={int(doc_says_two_zone_only)}")
+print(f"RESULT carry1_mismatches={bad}")
diff --git a/dev/audit/harnesses/r11_seam_docs/comment_texts.py b/dev/audit/harnesses/r11_seam_docs/comment_texts.py
new file mode 100644
index 0000000000..2009abf54f
--- /dev/null
+++ b/dev/audit/harnesses/r11_seam_docs/comment_texts.py
@@ -0,0 +1,27 @@
+"""Companion to D5/s2/comments.py's false_units (which reads the facts, flat at both ends): each of its two false
+units' claim TEXT against the fact it names, in the checkout it runs in.
+
+    python3 -I dev/audit/harnesses/r11_seam_docs/comment_texts.py     (from a checkout root)
+"""
+import json, re, sys
+from pathlib import Path
+mmf = Path("docs/img/model/make_model_figures.py").read_text()
+mcf = Path("docs/img/card/make_card_figures.mjs").read_text()
+closure = Path("tests/closure.py").read_text()
+closures = json.loads(Path("tests/closures.json").read_text())
+in_except = "docs/img/model/make_model_figures.py" in closure
+dc = next((v for k, v in closures["closures"].items() if k.endswith("doc_claims.py")), None)
+in_closure = bool(dc) and "docs/img/model/make_model_figures.py" in json.dumps(dc)
+says_unread = "nothing under ``tests/`` reads it" in mmf
+print(f"RESULT fact_inert_except={int(in_except)} fact_in_doc_claims_closure={int(in_closure)}")
+print(f"RESULT docstring_says_nothing_reads_it={int(says_unread)}")
+mm_font = re.search(r'^FONT = "(.*)"', mmf, re.M) or re.search(r"^FONT = '(.*)'", mmf, re.M)
+cf_font = re.search(r"^const FONT = `(.*)`;", mcf, re.M).group(1)
+readme_hero_css = "font-family" in Path("README.md").read_text().split("## ", 1)[0]
+says_readme = "matching the hero in README.md" in mcf
+says_model = "make_model_figures.py's FONT" in mcf
+print(f"RESULT fact_readme_hero_has_font_stack={int(readme_hero_css)} fact_font_equals_model_figures={int(bool(mm_font) and mm_font.group(1) == cf_font)}")
+print(f"RESULT font_comment_says_readme_hero={int(says_readme)} font_comment_says_model_figures={int(says_model)}")
+false = int(says_unread and in_except and in_closure) + int(says_readme and not readme_hero_css) \
+      + int(says_model and not (bool(mm_font) and mm_font.group(1) == cf_font))
+print(f"RESULT false_comment_texts={false}")
diff --git a/dev/audit/harnesses/r11_seam_docs/contributing_table.py b/dev/audit/harnesses/r11_seam_docs/contributing_table.py
new file mode 100644
index 0000000000..2bf358d18b
--- /dev/null
+++ b/dev/audit/harnesses/r11_seam_docs/contributing_table.py
@@ -0,0 +1,44 @@
+#!/usr/bin/env python3
+"""Companion to D6/s7/contributing.py's classes arm: the path table of docs/CONTRIBUTING.md, read literally
+in whichever form the page holds (the base's three rows or the head's), against tools/pr/outside.py:Rules.classify
+over every tracked path. Prints the page form it detected and the mismatch count per (page, code) class pair.
+Run from a checkout root: python3 -I dev/audit/harnesses/r11_seam_docs/contributing_table.py ."""
+import os, subprocess, sys
+from pathlib import Path
+ROOT = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(ROOT / "tools" / "pr")); sys.path.insert(0, str(ROOT / "tools" / "audit" / "seat")); os.chdir(ROOT)
+import outside
+from record_row import ROW_PATH
+page = (ROOT / "docs/CONTRIBUTING.md").read_text()
+head_form = "dev/programme/delivery/<its number>.md" in page and "`tests/README.md`" in page and "`.github/CODEOWNERS` gives an owner" in page
+rules = outside.Rules("HEAD", ROOT, codeowners=(ROOT / ".github/CODEOWNERS").read_text())
+gate = set(outside.gate_files(ROOT))
+def doc_class(p, pr):
+    owned = rules.is_owned(p)
+    if p.startswith(("custom_components/", "blueprints/")) or p == "README.md":
+        return "F"
+    if head_form and p == f"dev/programme/delivery/{pr}.md":
+        return "F"
+    if (p.startswith((".github/", "tools/", ".claude/", "dev/governance/", "tests/golden/", "tests/mutation_ledger/"))
+            or (head_form and (p.startswith(".cursor/") or any(r.search(p) for r in rules.policy)))
+            or p.endswith("_budgets.json") or p == "tests/closures.json" or p in gate or "/" not in p):
+        return "R"
+    if p.startswith("docs/") and not p.startswith("docs/site/") and p.endswith((".md", ".png", ".svg")) and not (head_form and owned):
+        return "F"
+    if p.startswith(("tests/", "docs/")) or (head_form and owned):
+        return "O"
+    return "R"
+mism = {}
+files = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.split()
+for p in files:
+    m = ROW_PATH.match(p); pr = int(m.group(1)) if m else 0
+    d, c = doc_class(p, pr), rules.classify(p, pr)
+    if d != c:
+        mism.setdefault((d, c), []).append(p)
+print(f"RESULT page_form={'head' if head_form else 'base'}")
+print(f"RESULT files_compared={len(files)}")
+print(f"RESULT class_mismatch={sum(len(v) for v in mism.values())} files")
+for (d, c), v in sorted(mism.items()):
+    print(f"RESULT class_mismatch[page {d}, code {c}]={len(v)}  e.g. {', '.join(sorted(v)[:3])}")
+ci = page.count("nothing is skipped")
+print(f"RESULT ci_sentence_nothing_skipped={ci}")
+print(f"RESULT head_rule_stated={int('except `## Head`' in page)}")
diff --git a/dev/audit/harnesses/r11_seam_docs/d5s1_texts.py b/dev/audit/harnesses/r11_seam_docs/d5s1_texts.py
new file mode 100644
index 0000000000..f48a264489
--- /dev/null
+++ b/dev/audit/harnesses/r11_seam_docs/d5s1_texts.py
@@ -0,0 +1,63 @@
+"""R11-SEAM-docs carry 4 companion: the four D5-s1 findings' sentences against the code facts they state.
+
+The round's harnesses (dev/audit/rounds/round11/D5/s1/) encode each document's rule by hand or read the code alone,
+so they read flat across a text fix; this reads the sentences in the checkout it runs in. Per finding, the stale
+sentences still present, each counted only while the code fact that makes it stale holds (the fact is printed):
+
+  two_tank   the two-tank rule stated as the top probe or without two zones, while the model runs two tanks on a
+             throttling valve, two zones and EITHER wood probe (ThermalParameters.two_tank_modelled)
+  paths      README's "three paths" counts (D5-s1-02) beside the Supported table's rows
+  pages      option pages named by a label no options menu shows (D5-s1-03), over README.md and docs/*.md
+  fee        "flagged, not refused" for a rules text grid_fee.spec_problem refuses on save (D5-s1-04)
+
+    python3 -I dev/audit/harnesses/r11_seam_docs/d5s1_texts.py     (from a checkout root)
+"""
+import json
+import re
+import sys
+from pathlib import Path
+
+sys.path[:0] = ["tests/hastub", "custom_components"]
+from heatpump_optimizer import const, grid_fee, thermal_model  # noqa: E402
+
+docs = {p: Path(p).read_text(encoding="utf-8") for p in ["README.md"] + sorted(str(x) for x in Path("docs").glob("*.md"))}
+flat = {p: " ".join(t.split()) for p, t in docs.items()}
+
+
+def two_tank(valve, zones, top, bottom):
+    cfg = {const.CONF_MIXING_VALVE_MODE: valve, const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON if zones else const.TWO_ZONE_MODE_OFF,
+           const.CONF_WOOD_FURNACE_ENABLED: True}
+    if top:
+        cfg[const.CONF_WOOD_TANK_TOP_ENTITY] = "sensor.top"
+    if bottom:
+        cfg[const.CONF_WOOD_TANK_BOTTOM_ENTITY] = "sensor.bottom"
+    return thermal_model.ThermalParameters.from_config(cfg).two_tank_modelled
+
+
+throttling = "manual"  # a throttling mode (mixing_valve.is_throttling), as the round harness drives it
+bottom_alone = two_tank(throttling, True, False, True)
+needs_zones = not two_tank(throttling, False, True, True)
+print(f"RESULT fact_bottom_probe_alone_two_tank={int(bottom_alone)} fact_two_tank_needs_two_zones={int(needs_zones)}")
+stale_two_tank = [
+    ("docs/setup.md", "together with a throttling mixing valve, the two probes below it switch the two-tank physics on", needs_zones),
+    ("docs/configuration.md", "a throttling valve, two zones **and** a wood tank top sensor →", bottom_alone),
+    ("docs/configuration.md", "**The switch for the two-tank model.**", bottom_alone),
+    ("docs/how-it-works.md", "With the wood-tank top probe configured on such a system", bottom_alone),
+]
+n = sum(1 for doc, s, fact in stale_two_tank if fact and s in flat[doc])
+print(f"RESULT two_tank_stale={n} of {len(stale_two_tank)} sentences")
+
+sup = docs["README.md"].split("## Supported heat pumps and controls", 1)[1].split("\n## ", 1)[0]
+rows = sum(1 for line in sup.splitlines() if line.startswith("| **"))
+counts = re.findall(r"three control paths|other two are in|over three paths|all three paths|only one of the three", flat["README.md"])
+print(f"RESULT paths_table_rows={rows} paths_three_counts={len(counts)}")
+
+steps = json.load(open("custom_components/heatpump_optimizer/translations/en.json", encoding="utf-8"))["options"]["step"]
+labels = {(v.get("title") or "").lower() for v in steps.values()}
+informal = re.compile(r"\b(?:the|on) (Grid costs|heating-system|metering|wood|building|sensors|expert|learning) page")
+named = [(p, m.group(1)) for p, t in flat.items() for m in informal.finditer(t) if m.group(1).lower() not in labels]
+print(f"RESULT pages_unknown_names={len(named)} {sorted(set(named))}")
+
+refuses = grid_fee.spec_problem("Nov-Mar Mon-Fri 06:00-22:00 = 25") is not None
+says_flagged = "flagged, not refused: it is almost always öre typed into a field" in flat["docs/how-it-works.md"]
+print(f"RESULT fact_rules_above_bound_refused={int(refuses)} fee_stale={int(refuses and says_flagged)}")
diff --git a/dev/audit/harnesses/r11_seam_docs/mutants.py b/dev/audit/harnesses/r11_seam_docs/mutants.py
new file mode 100644
index 0000000000..109eb833fb
--- /dev/null
+++ b/dev/audit/harnesses/r11_seam_docs/mutants.py
@@ -0,0 +1,37 @@
+"""R11-SEAM-docs mutation proof: each mutant replaces one line of tests/doc_claims.py's new arms in place, runs
+those arms (check_mechanism_defaults, check_one_home, check_product_page) and restores the file. M0 is the null
+mutant (a comment edit) and must exit 0; every other must exit non-zero, printing the checks that went red.
+
+    python3 dev/audit/harnesses/r11_seam_docs/mutants.py     (from the repository root, on a clean checkout)
+"""
+import os
+import pathlib
+import subprocess
+import sys
+
+ARMS = ("import sys; sys.argv = ['doc_claims.py']; import doc_claims as d; "
+        "[getattr(d, n)() for n in ('check_mechanism_defaults', 'check_one_home', 'check_product_page')]; "
+        "raise SystemExit(d.R.close('checks'))")
+F = pathlib.Path("tests/doc_claims.py"); orig = F.read_text()
+M = {
+ "M0 null (comment edit)": ("# fenced block of five lines or more shares 60 %", "# fenced block of five lines or more (null) shares 60 %"),
+ "M1 dup_paragraph count": ("for locs in seen.values() if len(locs) > 1]", "for locs in seen.values() if len(locs) > 2]"),
+ "M2 dup_fence share": ("if d1 != d2 and len(a & b) / min(len(a), len(b)) >= 0.6]", "if d1 != d2 and len(a & b) / min(len(a), len(b)) >= 1.1]"),
+ "M3 orphan predicate": ("if doc != \"README.md\" and doc not in MOVED_PAGES and not links]", "if doc != \"README.md\" and doc not in MOVED_PAGES and links]"),
+ "M4 MOVED_PAGES exemption dropped": ("if doc != \"README.md\" and doc not in MOVED_PAGES and not links]", "if doc != \"README.md\" and not links]"),
+ "M5 paragraph word floor": ("if len(_WORDS.findall(para)) >= 12:", "if len(_WORDS.findall(para)) >= 1200:"),
+ "M6 mechanism compare": ("if abs(stated - have) > 1e-9:", "if abs(stated - have) > 1e9:"),
+ "M7 unmatched skipped": ("            bad.append(f\"{doc} {what}: unmatched\")\n", "            pass\n"),
+ "M8 setup-flow predicate": ('    return setup_flow_homes(corpus) == ["README.md"]', '    return "README.md" in setup_flow_homes(corpus)'),
+ "M9 setup-flow selector": ("for block in re.findall(r\"```mermaid\\n(flowchart TD\\n.*?)```\", text, re.S) if \"Quick setup\" in block)", "for block in re.findall(r\"```mermaid\\n(flowchart TD\\n.*?)```\", text, re.S) if \"Quick setup\" in block[:0])"),
+}
+env = {**os.environ, "PYTHONPATH": "tests/hastub:tests:custom_components"}
+try:
+    for name, (a, b) in M.items():
+        assert orig.count(a) == 1, (name, a)
+        F.write_text(orig.replace(a, b))
+        r = subprocess.run([sys.executable, "-c", ARMS], capture_output=True, text=True, env=env)
+        fails = [l.strip()[6:90] for l in r.stdout.splitlines() if l.strip().startswith("FAIL")]
+        print(f"{name}: exit {r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} {fails[:3]}")
+finally:
+    F.write_text(orig)
diff --git a/dev/audit/harnesses/r11_seam_docs/png_content.py b/dev/audit/harnesses/r11_seam_docs/png_content.py
new file mode 100644
index 0000000000..76546f98e8
--- /dev/null
+++ b/dev/audit/harnesses/r11_seam_docs/png_content.py
@@ -0,0 +1,28 @@
+"""R11-SEAM-docs carry 0: pixels of two same-size 8-bit PNGs whose RGB differs by more than 48 levels in any channel;
+antialiasing between rasterisers stays under it, a changed word does not.
+
+    python3 -I dev/audit/harnesses/r11_seam_docs/png_content.py <a.png> <b.png>
+"""
+import struct, sys, zlib
+def pixels(b):
+    i, idat = 8, b""
+    while i < len(b):
+        n = struct.unpack(">I", b[i:i + 4])[0]; t = b[i + 4:i + 8]; d = b[i + 8:i + 8 + n]; i += 12 + n
+        if t == b"IHDR": w, h, _bd, ct = struct.unpack(">IIBB", d[:10])
+        elif t == b"IDAT": idat += d
+    raw = zlib.decompress(idat); bpp = {6: 4, 2: 3}[ct]; stride = w * bpp; out = bytearray(); prev = bytearray(stride); p = 0
+    for _ in range(h):
+        f = raw[p]; line = bytearray(raw[p + 1:p + 1 + stride]); p += 1 + stride
+        for x in range(stride):
+            a = line[x - bpp] if x >= bpp else 0; up = prev[x]; c = prev[x - bpp] if x >= bpp else 0
+            if f == 1: line[x] = (line[x] + a) & 255
+            elif f == 2: line[x] = (line[x] + up) & 255
+            elif f == 3: line[x] = (line[x] + ((a + up) >> 1)) & 255
+            elif f == 4:
+                pa, pb, pc = abs(up - c), abs(a - c), abs(a + up - 2 * c)
+                line[x] = (line[x] + (a if pa <= pb and pa <= pc else up if pb <= pc else c)) & 255
+        out += line; prev = line
+    return w, h, bpp, bytes(out)
+(w, h, bpp, a), (w2, h2, _, b) = pixels(open(sys.argv[1], "rb").read()), pixels(open(sys.argv[2], "rb").read())
+assert (w, h) == (w2, h2), "sizes differ"
+print(f"RESULT strong_pixel_diff={sum(1 for k in range(0, len(a), bpp) if max(abs(a[k + j] - b[k + j]) for j in range(3)) > 48)} of {w * h}")
diff --git a/dev/audit/harnesses/r11_seam_docs/ports.py b/dev/audit/harnesses/r11_seam_docs/ports.py
new file mode 100644
index 0000000000..8c1ab0e763
--- /dev/null
+++ b/dev/audit/harnesses/r11_seam_docs/ports.py
@@ -0,0 +1,56 @@
+"""R11-SEAM-docs: run a round-11 D5-s2 / D6 harness ported to the names the tree now holds.
+
+The round's harnesses under dev/audit/rounds/round11/ stay as recorded; each port below is the list of literal
+(old, new) replacements applied to a temporary copy, which then runs from the repository root with the arguments
+given after the name. A replacement that no longer matches refuses, so a port cannot run a harness it did not edit.
+
+    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_seam_docs/ports.py <name> [harness args ...]
+
+  defaults      D5/s2/defaults.py: TANK_RISE_C moved from pump_arbiter to duty_ledger.
+  cycling       D5/s2/cycling.py: the optimizer's config field cycling_cost is now start_price.
+  dhw_enable    D5/s2/dhw_enable.py: thermal_model._dhw_enabled_from_config is now public.
+  contributing  D6/s7/contributing.py: its push null control passes push_range=None, the unreadable-run answer,
+                so the prelude grades the push in full without asking the API.
+  claims        D6/s1/claims.py: a unit anchor whose text the docs no longer carry is skipped, not asserted; the
+                rows it writes go to --out (pass one outside the tree).
+"""
+from __future__ import annotations
+
+import os
+import subprocess
+import sys
+import tempfile
+from pathlib import Path
+
+ROUND = Path("dev/audit/rounds/round11")
+PORTS = {
+    "defaults": ("D5/s2/defaults.py", (("mod:pump_arbiter.TANK_RISE_C", "mod:duty_ledger.TANK_RISE_C"),)),
+    "cycling": ("D5/s2/cycling.py", (("config=SimpleNamespace(cycling_cost=cost)", "config=SimpleNamespace(start_price=cost)"),)),
+    "dhw_enable": ("D5/s2/dhw_enable.py", (("thermal_model._dhw_enabled_from_config", "thermal_model.dhw_enabled_from_config"),)),
+    "contributing": ("D6/s7/contributing.py", (
+        ('pout, _ = prelude.outputs(fork_ctx("push"), ["docs/setup.md"], no_api, selftests=lambda c: "all")',
+         'pout, _ = prelude.outputs(fork_ctx("push"), ["docs/setup.md"], no_api, selftests=lambda c: "all", '
+         'push_range=lambda c, g: None)'),)),
+    "claims": ("D6/s1/claims.py", (("    assert hits, (path, needle)\n", "    pass  # stale anchor skipped (port)\n"),)),
+}
+
+
+def main() -> int:
+    if len(sys.argv) < 2 or sys.argv[1] not in PORTS:
+        print(f"usage: ports.py {{{','.join(PORTS)}}} [args ...]", file=sys.stderr)
+        return 2
+    rel, edits = PORTS[sys.argv[1]]
+    src = (ROUND / rel).read_text(encoding="utf-8")
+    for old, new in edits:
+        if src.count(old) < 1:
+            print(f"REFUSE: {rel} no longer holds {old!r}", file=sys.stderr)
+            return 2
+        src = src.replace(old, new)
+    with tempfile.TemporaryDirectory() as tmp:
+        path = Path(tmp) / Path(rel).name
+        path.write_text(src, encoding="utf-8")
+        return subprocess.run([sys.executable, str(path), *sys.argv[2:]], env=os.environ.copy()).returncode
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md b/dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md
new file mode 100644
index 0000000000..ca85cf2298
--- /dev/null
+++ b/dev/audit/rca/R11-RCA-CLOSURES-VERIFY-EIGHT.md
@@ -0,0 +1,206 @@
+# R11-RCA-CLOSURES-VERIFY-EIGHT: main carries an in-process read of an INERT file filed under `inert_reads`
+
+The root-cause seat beside hotfix `r11-hotfix-closures-verify-eight`. It follows
+`dev/governance/roles/root-cause.md` and `dev/governance/rules/defect-root-cause.md`,
+and ran at `origin/main` `513331e0b9`. It changed no production or test code,
+posted nothing and filed no issue. Trigger: the second one (a required check,
+`tests / closures`, red on PRs whose diff did not cause it, where a pre-push
+detector existed and ran).
+
+## 1. The cause, reproduced
+
+**The read.** `0cd09e404c` added to `tests/entities.py` (`_PYC_SEAT`, line 37708
+at `513331e0b9`):
+
+    _pyc_fns(Path("tools/audit/seat/verify_eight.py"), "worker", "run")
+
+`_pyc_fns` runs `ast.parse(_src.read_text())`: an **in-process** open by the
+`tests/entities.py` process. The closures recorder files an in-process read
+under the recording's `files`, which `closure.py check` compares against the
+committed `closures` table only (`committed = table["closures"]`,
+`tests/closure.py:2413`). `inert_reads` is compared only against a recording's
+own `inert_reads` (child-process reads, `tests/closure.py:2490-2495`).
+
+**The classification.** `tools/audit/seat/verify_eight.py` is INERT (the
+`tools/audit/seat/` prefix; `closure.is_inert(...)` returns `True` at
+`513331e0b9`) and is not in `INERT_EXCEPT`. An INERT file cannot enter a
+closure: `inert_closure_violations` refuses that pair in `check` and in
+`merge`. So the only repair that clears the red is the one 31 earlier
+`INERT_EXCEPT` entries record: add the file to `INERT_EXCEPT` in
+`tests/closure.py` and to `tests/entities.py`'s closure (e.g. `gh_calls.py`,
+#4172 job 146495441906; `topic_grammar.py`, job 128825445404; `review_carry.py`,
+#3954).
+
+**The repair that was applied instead.** `4c658176d0` ("closures: entities.py
+reads verify_eight.py (ci_predict --apply-inert)") added the file to
+`inert_reads["tests/entities.py"]`. That key is not what `check` reads for an
+in-process read, so the red stands on every run that records
+`tests/entities.py`.
+
+**Which instrument sent it there (reproduced).** `tools/pr/ci_predict.py
+--base 69dce95ccd` at `0cd09e404c` (the code commit, before the repair), 30 s:
+
+    PREDICT tests / closures INERT READS tests/entities.py: tools/audit/seat/verify_eight.py (a new file beside 60 it lists)
+    CI PREDICT: an INERT READS entry is written with `python3 tools/pr/ci_predict.py --apply-inert` and committed: ...
+    CI PREDICT: 3 predicted red(s) on governance / wave-script, tests / closures against 69dce95ccd5a -- repair before the handoff; `--apply-inert` repairs the 1 INERT READS, the lines above the rest
+
+At `4c658176d0`, the same command predicts no `tests / closures` red (only
+`governance / wave-script`). The predictor was green on a head CI reddened.
+
+The line comes from the `inert-siblings` arm (`inert_siblings`,
+`tools/pr/ci_predict.py:283`). It fires on any **changed** INERT file beside
+three or more same-suffix siblings in a script's `inert_reads`, on the model
+that the script reads the directory by glob from a child process
+(`harness_headers.py` over `dev/audit/harnesses/`). `tests/entities.py` lists
+60 such siblings in `tools/audit/seat/`, so the arm treated a changed
+`verify_eight.py` as a glob read. It does not check whether the reading
+script names the file as a literal, which is an in-process read. The docstring
+names this case ("so the one file `entities.py` names in `tools/audit/seat/`
+is not mistaken for a glob"). The three-sibling threshold was meant to guard
+it, and 60 siblings get past that threshold. The import case is excluded
+(`imported`, `inert_imports`). A literal-path read has no exclusion, and no
+arm predicts one statically: `self_test_reads` covers only reads a changed
+file's `--self-test` makes.
+
+**CI's side.** The closures job at `#4218`'s head `4d39fb6a` (run 48498508786,
+job 149018300757, `SCOPE_CASE: full`, 09:36-10:13Z) printed
+`UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure
+does not list: tools/audit/seat/verify_eight.py`. `closures-autofix` (job
+149069515100, 10:42Z) printed `closure: files on the INERT list are actually
+read by tests: tools/audit/seat/verify_eight.py ... AUTOFIX: skip-merge-failed`.
+Both reds were correct, and the second one names the right repair.
+
+**Reach of the class.** The same shape is a test that newly reads, in process,
+a file under an INERT prefix. It already has 31 `INERT_EXCEPT` entries whose
+comments cite a CI red: 13 entries were first named in `tests/closure.py` on
+or after 2026-11-01, and 4 of them in December (`git log -S`, which gives a
+proxy date). It is class **I2** in `dev/audit/config/bugclasses.json`
+(`barriered`, R11: 5 instances, detector: the closures job). This instance is
+new in one way: the pre-push predictor ran and named the wrong repair. No
+earlier instance in the cited comments followed `--apply-inert`.
+`R10-RCA-INERT-PREDICT` covers the opposite failure: the right prediction,
+with no route to the repair. A search of `ci_predict.py` found no other arm
+that could misroute a literal read, because no arm reads literals at all.
+
+## 2. The process state
+
+**(c) the process was followed and did not produce the intended result.**
+The process is `tools/pr/prepr.sh` step 6d (`ci_predict.py`; its comment at
+`prepr.sh:645-652` names `--apply-inert` as "the pre-push repair"). The commit
+message of `4c658176d0` shows the fixer followed it. The predictor's
+`inert-siblings` arm misread an in-process literal read as a glob read, so the
+repair it advised could not clear the red. After the repair, the predictor
+read green. A firmer instruction to the fixer would not have helped: the fixer
+did what the instrument said.
+
+**Why it landed although the gates refused it (a second finding, state
+undetermined).** The closures job and closures-autofix both refused `#4218`'s
+head before the merge. `tests / closures` is in `merge_train.py owed-reds`.
+The record shows:
+
+- `Fix review: merge 4d39fb6a` was committed 08:20Z (probe/rev-4218-babb9a03).
+  That was before `tests / closures` started (09:36Z) or concluded red
+  (10:13Z). Under `fix-review.md` a verdict carries while the diff is
+  unchanged, so it was never re-read against that red.
+- The body's `## Red checks` answers `tests / closures` only at `a7cb4671`
+  (`cancelled`). It does not answer the failure at `4d39fb6a`.
+- The orchestrator's approving review (10:50Z) cites the verdict, not the
+  checks.
+- `gate` at `4d39fb6a` concluded `failure` at 09:07Z and 11:34Z, each time
+  with `FAIL run(s) [...] at this head are still being judged; their gate
+  decides`. The PR went `ready_for_review` at 11:47:08Z and was merged by
+  `tvofi` at 11:47:23Z.
+
+This seat cannot see which merge path ran or whether the required `gate`
+status was bypassed, so it records no state for this finding. Two things
+settle it: the merging seat's log for 11:47Z, and whether `merge_train.py`
+admits a head whose owed red is unanswered in the body. If the train refused
+and a manual merge went around it, the state is (b). If the train admitted it,
+the state is (c), and the unit to change is the train's owed-red read.
+
+## 3. The cost test, with numbers
+
+Read from `gh api .../actions/runs` (900 runs created since 2026-12-10T02:00Z,
+292 of them `CI code|edit|review`) and from each failed closures job's log,
+at 19:53Z:
+
+| measure | value |
+|---|---|
+| `tests / closures` jobs red naming `tools/audit/seat/verify_eight.py` | **20** (09:36Z to 18:28Z) |
+| distinct PRs among them | **17** (#4218 itself, then #4179 ×2, #4201 ×2, #4216, #4224, #4211, #4202, #4173, #4226, #4227, #4148, #4221, #4222, #4192, #4223, #4130, #4154) |
+| main pushes red on it | 1 (`d191021e5d`, job 149161111451); later main closures runs cancelled by supersession |
+| runner minutes in those 20 red jobs | **1147** (mean 57) |
+| paired `closures-autofix` jobs | 18 `failure`, 1 `cancelled`, 1 `skipped`; 3 sampled: 2 `skip-merge-failed` naming `verify_eight.py`, 1 `skip-failed-recording` |
+| main red on it | from 11:47Z (merge of #4218) to at least 19:53Z: **8.1 h**, still open at `513331e0b9` |
+| seats spent | 2 (this hotfix and this RCA), plus the re-runs the 16 affected PRs owe after the hotfix: about 16 × 57 = **~910 runner-min** if each re-runs a full closures job |
+
+`cost(defect)` per occurrence, wall clock: about 8 h with main's `tests /
+closures` red. Every PR that selects `tests/entities.py` carries a required
+red it did not cause until the hotfix lands. Runner time comes on top: about
+1150 min spent red and about 910 owed.
+
+`P(recurrence)`: the exact shape needs three things in one diff. The diff
+adds an in-process literal read of an INERT file, it also changes that file,
+and the reading script lists three or more siblings in that directory. One
+instance is known (this one). The wider class, a new in-process read of an
+INERT file, has 13 CI-red-cited `INERT_EXCEPT` entries since 2026-11-01, about
+2.3 per week. The share of the wider class with the file also changed in the
+diff is not measured. This seat's estimate is a third, because a fixer often
+reads the file it edits. That gives about 0.75 occurrences per week. Each one
+is misrouted only when the `inert-siblings` arm fires, which needs three or
+more siblings. In `tools/audit/seat/` that is always true for
+`tests/entities.py` (60 listed). Not measured: `loop_ledger.py` (so the L7
+kill criterion is not evaluated here).
+
+`cost(countermeasure, recurring)`: measured **13.6 ms** on this container to
+read each script that carries `inert_reads` (3 scripts) and test one literal
+path. That cost is added to a ci_predict run of about 30 s. Induced work is
+one arm edit with its self-test, and no generated pins go stale. The
+inequality holds by orders of magnitude: 13.6 ms per prepr run, against about
+8 h × 0.75 per week.
+
+## 4. Countermeasure (proposal only; the instrument freeze triages it at round end, nothing is built)
+
+It addresses state (c): the instrument that was followed gave the wrong repair.
+
+Rungs, in order:
+
+1. **Delete** the `inert-siblings` arm: not possible. It predicts real glob
+   reads, which CI reddened on #2157, #2251 and #2244 (`R10-RCA-INERT-PREDICT`).
+2. **Self-repair**: `closures-autofix`, on `files on the INERT list are
+   actually read by tests: <f>`, would add `<f>` to `INERT_EXCEPT` and merge
+   the recording. This would have repaired `#4218` at 10:42Z. It is not
+   proposed first, for two reasons. An `INERT_EXCEPT` entry carries a
+   classification comment that no bot can write. Once the red is on main,
+   each of the 16 inheriting PRs would carry the same `tests/closure.py` edit
+   and conflict at merge. Record it as the alternative for triage.
+3. **Narrow** (proposed). In `inert_siblings`, before predicting `INERT READS
+   <script>: <f>`, read `<script>`'s source. If it names `<f>` as a string
+   literal, route the pair to the existing UNDER-SCOPED INERT advice instead
+   (`ci_predict.py:1577-1578`: "leaves INERT through INERT_EXCEPT in
+   tests/closure.py and joins" the closure). Leave it out of `pairs`, so
+   `--apply-inert` never writes it. This is a correction to an existing arm.
+   It adds no new refusal.
+
+The demonstration it owes before it gates (`defect-root-cause.md`, "A detector
+must be shown to detect"):
+
+- **On the defect:** `ci_predict.py --base 69dce95ccd` at `0cd09e404c` must
+  print the INERT_EXCEPT route for `tools/audit/seat/verify_eight.py`, not
+  `INERT READS`. At `4c658176d0` it must still predict the `tests / closures`
+  red. Today it predicts none (reproduced above).
+- **Once fixed:** at the hotfix head it prints no `tests / closures` line.
+- **Null control:** the `R10-RCA-INERT-PREDICT` plant (a new harness under
+  `dev/audit/harnesses/` with no literal read in `tests/harness_headers.py`)
+  still prints `INERT READS`, and `--apply-inert` still writes it. On the last
+  20 healthy heads the arm's output is unchanged.
+
+The merge-side finding (section 2) gets no countermeasure from this seat until
+its state is settled. The rules it would apply (`fix-review.md` C8,
+`owed-reds`) already exist.
+
+## 5. Not done
+
+No issue was filed, nothing was posted, and no code was changed. The `I2` row
+in `bugclasses.json` is not updated: that is the roster's and the round-end
+triage's. The hotfix seat owns the repair (`INERT_EXCEPT` plus the closure).
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index 2989d99b43..6d7cb201fe 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -373,7 +373,7 @@
   "source": "manifest.json",
   "claim": "manifest version equals VERSION",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented='10.3.0' measured='10.3.0'",
+  "result": "documented='10.3.1' measured='10.3.1'",
   "verdict": "true",
   "truth": ""
  },
@@ -965,9 +965,9 @@
  {
   "id": "C108",
   "source": "README.md + docs/*.md",
-  "claim": "every relative link resolves (106 links)",
+  "claim": "every relative link resolves (111 links)",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "106 links, broken=[], of which removed-by-the-export=[]",
+  "result": "111 links, broken=[], of which removed-by-the-export=[]",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index bcdee42600..b82e34e864 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -45,7 +45,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C39 | `docs/architecture.md:module map` | sensor.py -- 62 sensors | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=62 measured=62 | **true** |  |
 | C40 | `docs/architecture.md:module map` | switch.py -- the comment names every switch the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'], the platform constructs ['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] | **true** |  |
 | C41 | `docs/architecture.md:module map` | binary_sensor.py -- the comment names every binary sensor the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'], the platform constructs ['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] | **true** |  |
-| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.3.0' measured='10.3.0' | **true** |  |
+| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.3.1' measured='10.3.1' | **true** |  |
 | C43 | `hacs.json` | hacs.json requires Home Assistant 2025.6.0 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C44 | `README.md badge` | Home Assistant 2025.6.0+ badge matches hacs.json | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C45 | `README.md Requirements` | Home Assistant 2025.6.0 or newer | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
@@ -111,7 +111,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C105 | `docs/automations.md` | the Power Headroom sensor appears once anything bounds the house -- a main fuse OR a capacity tariff -- and a tariff-only install reads 0.0 kW with limit_source='capacity tariff with no peak reference yet' until the month's first metering window closes; with neither it stays unavailable | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | no fuse + capacity tariff enabled -> {'available': True, 'limit_kw': 0.0, 'headroom_kw': 0.0, 'baseline_source': 'planned power only (no meter)', 'limit_source': 'capacity tariff with no peak reference yet'}; fuse only -> available=True; neither -> available=False | **true** |  |
 | C106 | `docs/automations.md` | Power Headroom is min(main fuse, capacity threshold) - current house draw, clamped at zero, in kW | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | fuse 20 A 3-phase -> limit_kw=13.8, headroom_kw=13.8, limit_source='main fuse' | **true** |  |
 | C107 | `README.md + docs/*.md + the card` | every entity id quoted in the documentation is an entity the platforms construct | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 9 distinct ids cited, not constructed=[] | **true** |  |
-| C108 | `README.md + docs/*.md` | every relative link resolves (106 links) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 106 links, broken=[], of which removed-by-the-export=[] | **true** |  |
+| C108 | `README.md + docs/*.md` | every relative link resolves (111 links) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 111 links, broken=[], of which removed-by-the-export=[] | **true** |  |
 | C109 | `README.md + docs/how-it-works.md` | the links to docs/audit-2026-08.md, docs/audit-2026-09.md and docs/backlog.md resolve | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | finder_wall in tools/audit/prepare_baseline.sh removes docs/audit-*.md, dev/archive/audits/audit-*.md and dev/archive/backlog.md; this tree cannot answer | **unverifiable** | not checkable in the export -- finder_wall removes docs/audit-*.md, dev/archive/audits/audit-*.md and dev/archive/backlog.md |
 | C110 | `README.md + docs/*.md` | every image the documentation embeds exists (21 images) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 21 images, missing=[] | **true** |  |
 | C111 | `README.md + docs/*.md` | every external link answers 200 to a HEAD request (22 links) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py --links` | not run: pass --links | **unverifiable** | re-run with --links |
diff --git a/dev/programme/delivery/4164.md b/dev/programme/delivery/4164.md
new file mode 100644
index 0000000000..53b2cf530f
--- /dev/null
+++ b/dev/programme/delivery/4164.md
@@ -0,0 +1 @@
+- [#4164](https://github.com/tvofi/heatpump_optimizer/pull/4164) — **open**, R11-SEAM-docs: the documentation brought to the code (R11-SEAM-docs)
diff --git a/dev/programme/delivery/4202.md b/dev/programme/delivery/4202.md
new file mode 100644
index 0000000000..b91af70907
--- /dev/null
+++ b/dev/programme/delivery/4202.md
@@ -0,0 +1 @@
+- [#4202](https://github.com/tvofi/heatpump_optimizer/pull/4202) — **open**, R11-OUTSIDE-HYBRID-SOURCE-P2: r11 outside hybrid source p2 (R11-OUTSIDE-HYBRID-SOURCE-P2)
diff --git a/dev/programme/delivery/4208.md b/dev/programme/delivery/4208.md
new file mode 100644
index 0000000000..41a4372c69
--- /dev/null
+++ b/dev/programme/delivery/4208.md
@@ -0,0 +1 @@
+- [#4208](https://github.com/tvofi/heatpump_optimizer/pull/4208) — **open**, R11-NIGHTLY-COLD-RANK P1: coil-wood checks pair the published build by identity (R11-NIGHTLY-COLD-RANK)
diff --git a/dev/programme/delivery/4211.md b/dev/programme/delivery/4211.md
new file mode 100644
index 0000000000..235d21e909
--- /dev/null
+++ b/dev/programme/delivery/4211.md
@@ -0,0 +1 @@
+- [#4211](https://github.com/tvofi/heatpump_optimizer/pull/4211) — **open**, R11-D12-BUFFER-LABEL-P2: name a non-store buffer by what it is (R11-D12-BUFFER-LABEL-P2)
diff --git a/dev/programme/delivery/4221.md b/dev/programme/delivery/4221.md
new file mode 100644
index 0000000000..a8bd0af535
--- /dev/null
+++ b/dev/programme/delivery/4221.md
@@ -0,0 +1 @@
+- [#4221](https://github.com/tvofi/heatpump_optimizer/pull/4221) — **open**, R11-SEAM-store-cells-loaders-P2: the remaining parts of the approved store-cells loaders design (R11-SEAM-store-cells-loaders-P2)
diff --git a/dev/programme/delivery/4229.md b/dev/programme/delivery/4229.md
new file mode 100644
index 0000000000..396762d8c8
--- /dev/null
+++ b/dev/programme/delivery/4229.md
@@ -0,0 +1 @@
+- [#4229](https://github.com/tvofi/heatpump_optimizer/pull/4229) — **open**, R11-RCA-CLOSURES-VERIFY-EIGHT: root cause of main's closures red on verify_eight.py (R11-RCA-CLOSURES-VERIFY-EIGHT)
diff --git a/dev/programme/delivery/4230.md b/dev/programme/delivery/4230.md
new file mode 100644
index 0000000000..39c76bb6eb
--- /dev/null
+++ b/dev/programme/delivery/4230.md
@@ -0,0 +1 @@
+- [#4230](https://github.com/tvofi/heatpump_optimizer/pull/4230) — **open**, R11-HOTFIX-CLOSURES-VERIFY-EIGHT: verify_eight.py joins tests/entities.py's recorded closure (R11-HOTFIX-CLOSURES-VERIFY-EIGHT)
diff --git a/dev/programme/delivery/4232.md b/dev/programme/delivery/4232.md
new file mode 100644
index 0000000000..2ee2d02c30
--- /dev/null
+++ b/dev/programme/delivery/4232.md
@@ -0,0 +1 @@
+- [#4232](https://github.com/tvofi/heatpump_optimizer/pull/4232) — **open**, R11-MUTPIN-silent-mode: mutation test debt for silent_mode.py (R11-MUTPIN-silent-mode)
diff --git a/dev/programme/rosters/wave-r11-groups.json b/dev/programme/rosters/wave-r11-groups.json
index dd06e7d4e9..a4fb208dbb 100644
--- a/dev/programme/rosters/wave-r11-groups.json
+++ b/dev/programme/rosters/wave-r11-groups.json
@@ -9719,6 +9719,57 @@
     "next_step": "held for the round-end instrument triage; not dispatched mid-round",
     "note": "instrument carry for the round-end instrument triage; pr-contract.yml needs the owner's review"
    }
+  },
+  {
+   "group": "R11-D4-WHATIF-REFUSED-TEXT",
+   "lane": "CORE",
+   "kind": "defect",
+   "class": "production",
+   "severity": "high",
+   "size": "S",
+   "wave": 1,
+   "issues": [
+    3798
+   ],
+   "fixes": [
+    3798
+   ],
+   "after": [],
+   "hot_files": [],
+   "fixture": false,
+   "owner_gate": null,
+   "rca": [],
+   "effort": "medium",
+   "fixerModel": "opus",
+   "reviewerModel": "opus",
+   "model": {
+    "fixer": "opus",
+    "reviewer": "opus",
+    "rca": null,
+    "runner": "haiku",
+    "record": "sonnet"
+   },
+   "findings": [],
+   "architect_note": "",
+   "brief": "Closes issue #3798's last open site. The card's what-if panel, on a refused simulation result (the result branch, not the catch branch), still splices the coordinator's English refusal text into errors.could_not_simulate, so a non-English user reads English. The refusal text comes from the what-if refusal the coordinator raises when a simulation is refused. Give each refusal a translation key carried in the result, translate it in the card, and pin it with a test that fails at the merge base. Also classify, at your merge base, every services.py site issue #3798 lists and fix any still open in the same PR. The card's service-failure fallback to the raw error message when Home Assistant sends no key is out of scope. D12: a combination matrix over the refusal kinds and the card languages, with a null control (an accepted simulation renders unchanged). The PR body says Closes #3798.",
+   "enumeration": "grep -n \"_replay_step\\|room_temperature\" custom_components/heatpump_optimizer/coordinator.py",
+   "resume": {
+    "stage": "not-started",
+    "branch": "fix/r11-d4-whatif-refused-text",
+    "commit": null,
+    "last_step": null,
+    "pr": null,
+    "next_step": "fixer (opus, cloud) now; issue #3798 closes at merge",
+    "note": "cut 2026-12-10 by standing-dispatch on the orchestrator order: #3798 remainder (one open site on main) after R11-SEAM-SERVICE-ERROR-KEYS closed at base by #4196; overlap admitted (R11-D12-clamped-floor, R11-OUTSIDE-HYBRID-SOURCE-P4, R11-D12-TWOZONE-NO-LOWER-LEARNER): overlap admitted: coordinator.py what-if refusal sites only; the clamped-floor and hybrid-P4 groups own other coordinator.py stages"
+   },
+   "carry": [],
+   "source": "audit",
+   "files": [
+    "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js",
+    "custom_components/heatpump_optimizer/coordinator.py",
+    "custom_components/heatpump_optimizer/whatif.py",
+    "custom_components/heatpump_optimizer/services.py"
+   ]
   }
  ]
 }
\ No newline at end of file
diff --git a/docs/CONTRIBUTING.md b/docs/CONTRIBUTING.md
index ec8394c721..df1c2a5309 100644
--- a/docs/CONTRIBUTING.md
+++ b/docs/CONTRIBUTING.md
@@ -18,7 +18,8 @@ any other account is refused by the `pr-contract` check.
 - **One pull request per head.** Do not open a second pull request from the
   same commit; close the old one and push a new commit first.
 - **Body.** Use the headings of `.github/PULL_REQUEST_TEMPLATE.md`. Each is
-  content or `n/a: <reason>`.
+  content or `n/a: <reason>`, except `## Head`, which names the pull
+  request's 40-character head commit.
 - **Never edit** `VERSION`, the `version` in the integration's
   `manifest.json`, or the `RELEASE_NOTES.md` heading. Versions are assigned
   after the merge.
@@ -44,15 +45,21 @@ accept, review or maintain a contribution.
 
 | Paths | What happens |
 |---|---|
-| `custom_components/`, `blueprints/`, `README.md`, and `*.md`, `*.png`, `*.svg` under `docs/` (not `docs/site/`) | Accepted on CI and your review alone. |
-| Other files under `tests/` and `docs/` (test scripts, `docs/index.html`, `docs/site/`, the figure scripts under `docs/img/`) | Accepted only after the owner, or the project's tooling on his behalf, has read that part of the diff and approved it at your head commit. |
-| Everything else: `.github/`, `tools/`, `.claude/`, `dev/governance/`, any `*_budgets.json`, `tests/closures.json`, `tests/golden/`, `tests/mutation_ledger/`, the test runner files, files in the repository root other than `README.md`, and any new top-level directory | Refused. Open an issue; the project's own tooling makes that change. |
+| `custom_components/`, `blueprints/`, `README.md`, the pull request's own delivery row `dev/programme/delivery/<its number>.md`, and `*.md`, `*.png`, `*.svg` under `docs/` (not `docs/site/`, nor a file `.github/CODEOWNERS` gives an owner) | Accepted on CI and your review alone. |
+| Other files under `tests/` and `docs/` (test scripts, `docs/index.html`, `docs/site/`, the figure scripts under `docs/img/`), and any other file `.github/CODEOWNERS` gives an owner, such as some files under `dev/audit/` | Accepted only after the owner, or the project's tooling on his behalf, has read that part of the diff and approved it at your head commit. |
+| Everything else: `.github/`, `tools/`, `.claude/`, `.cursor/`, the policy files (`dev/governance/`, `tests/README.md` and the others `tools/policy/policy_lint.mjs` lists), any `*_budgets.json`, `tests/closures.json`, `tests/golden/`, `tests/mutation_ledger/`, the test runner files, files in the repository root other than `README.md`, and any new top-level directory | Refused. Open an issue; the project's own tooling makes that change. |
 
 A fix normally adds its failing test by editing an existing test script. A fix
 that needs a new tracked file outside `docs/`, a changed golden fixture or a
 budget edit cannot be accepted as written.
 
-CI runs every lane on every push from a fork; nothing is skipped.
+A fork's pull request is tested like any other: CI runs only the test
+scripts your diff can reach, as measured in `tests/closures.json`, stands the
+machinery lanes down for a diff that touches only the product, and skips the
+CodeQL analysis for a diff touching neither `custom_components/` nor
+`.github/`. Once merged, the push to `main` always runs the CodeQL analysis,
+and runs every lane in full when it touches the product (`custom_components/`,
+`README.md`, `hacs.json`, `LICENSE`) or `.github/`.
 
 ## The review
 
diff --git a/docs/architecture.md b/docs/architecture.md
index 699049a531..ebe83958c7 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -2,7 +2,9 @@
 
 For anyone reading or changing the code. If you want to know what the
 integration does rather than how it is built, start with
-[how-it-works.md](how-it-works.md).
+[how-it-works.md](how-it-works.md). To propose a change from a fork, read
+[CONTRIBUTING.md](CONTRIBUTING.md) first: it says which paths a fork pull
+request may touch and how it is reviewed.
 
 The shape is a thin Home Assistant layer wrapped around a much larger core that
 knows nothing about Home Assistant: fewer than half of the modules import the
diff --git a/docs/automations.md b/docs/automations.md
index 5b14298868..d932928f73 100644
--- a/docs/automations.md
+++ b/docs/automations.md
@@ -179,4 +179,4 @@ Blueprints → Import Blueprint:
 - [Economy mode through the evening price peak](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/economy_mode_on_price_peak.yaml) — from the second example above.
 - [Notify when a manual plan takes over](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notify_on_manual_plan.yaml) — from the third example above.
 - [Notifications](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notifications.yaml) — sends the five events above to a notify target, one switch per event, with quiet hours that the comfort alert passes through. Where wood is configured, the monthly receipt's message says the saving subtracts an estimated firewood cost (`saving_wood_cost`), or, where the price or the sensors that estimate it are missing, that it includes heat from wood and firewood's cost is not counted (`saving_includes_wood`).
-- [Notify when wood beats the heat pump today](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notify_wood_cheaper_window.yaml) — one phone notification on a day the plan expects firewood to be cheaper than the heat pump, naming the cheaper windows (the Wood Cheaper Than Heat Pump sensor's `cheaper_windows` attribute) and when to light the furnace (`lighting_start` to `lighting_end`, opened by the wood page's lead time before the first window), with an optional follow-up when a replan brings a window that is not yet open and overlaps none the plan had before (a moved or split window sends nothing), and no follow-up after a configurable time, 21:00 by default. Silent on a day with none.
+- [Notify when wood beats the heat pump today](https://raw.githubusercontent.com/tvofi/heatpump_optimizer/main/blueprints/automation/notify_wood_cheaper_window.yaml) — one phone notification on a day the plan expects firewood to be cheaper than the heat pump, naming the cheaper windows (the Wood Cheaper Than Heat Pump sensor's `cheaper_windows` attribute) and when to light the furnace (`lighting_start` to `lighting_end`, opened by the lead time set on the **Heating system and heat storage** page before the first window), with an optional follow-up when a replan brings a window that is not yet open and overlaps none the plan had before (a moved or split window sends nothing), and no follow-up after a configurable time, 21:00 by default. Silent on a day with none.
diff --git a/docs/configuration.md b/docs/configuration.md
index 618f1d2177..9ade24e878 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -24,30 +24,8 @@ the integration from planning.
 
 The flow is not a straight line. After the two required screens, a menu asks
 how far to go now, and after the temperatures a second branch chooses how the
-thermal model gets its starting values:
-
-```mermaid
-flowchart TD
-    A["1 · Basics<br/>name, price source (Tibber token or price entity),<br/>weather entity"] --> B["2 · Optional sensors<br/>temperatures, on/off switch, solar,<br/>tank probes, pump signals"]
-    B --> M{"3 · Finish setup now? A menu:<br/>Quick setup (recommended) ·<br/>Continue setup · Finish setup now"}
-    B -. "only if another entry turned the pre-fill<br/>offer on and a device qualifies" .-> P0["Heat pump entities<br/>read from a device<br/>(leave the pick empty to skip)"]
-    P0 --> M
-    M -- "Quick setup (recommended)" --> Q["Quick setup<br/>five house toggles and<br/>the building questionnaire"]
-    Q --> P["Heat pump entities<br/>read from a device<br/>(leave the pick empty to skip)"]
-    P -- "back to the menu,<br/>without Quick setup" --> M
-    M -- "Finish setup now" --> R["Review and confirm<br/>(read-only summary)"]
-    M -- "Continue setup" --> T["4 · Temperatures<br/>target, band, day and night comfort,<br/>day hours"]
-    T --> C{"5 · How do you want to<br/>describe your building?"}
-    C -- "Describe my building<br/>(recommended)" --> E["Questionnaire<br/>structure, era, foundation,<br/>heated area, emitters"]
-    E --> F["Heat pump basics<br/>nominal COP,<br/>max power, min power"]
-    C -- "Enter thermal values<br/>directly" --> G["Thermal model<br/>masses, loss coefficient,<br/>COP, power limits"]
-    G --> H["Two-zone and solar<br/>per-floor masses, buffer tank,<br/>windows, orientation"]
-    F --> I["6 · Hot water<br/>tank, setpoint, time frames,<br/>anti-legionella"]
-    H --> I
-    I --> K["7 · Weather sensitivity<br/>wind and rain"]
-    K --> R
-    R --> J(["Confirming creates the entry:<br/>the first plan is solved within<br/>one optimization interval"])
-```
+thermal model gets its starting values. The whole flow is drawn once, under the
+[README's Quick start](../README.md#quick-start--the-first-30-minutes).
 
 The menu's **Quick setup (recommended)** answers five house toggles plus the
 same building questionnaire as *Continue setup* below, then offers to read the
@@ -171,7 +149,7 @@ the wider it is, the further the house may coast through an expensive hour.
 
 | Setting | Default | Range | What it means |
 |---|---|---|---|
-| Target indoor temperature | 21.0 °C | 15–28, 0.5 steps | The temperature the thermostat entity shows and sets; it must lie between the coldest and warmest acceptable temperatures. The plan aims at the daytime and night-time comfort temperatures below, and only drifts from them to avoid expensive hours. |
+| Target indoor temperature | 21.0 °C | 15–28, 0.5 steps | As on [Comfort and temperatures](#comfort-and-temperatures). |
 | Coldest acceptable temperature | 19.0 °C | 14–25 | The coldest the plan will take the house. Priced, not fenced (see [how it works](how-it-works.md#the-objective-term-by-term)), but firm at any real price. |
 | Warmest acceptable temperature | 23.0 °C | 18–28 | A limit on pre-heating during cheap hours, never a target. Priced the same way; free solar gain can still carry a room past it. |
 | Daytime comfort temperature | 21.0 °C | 16–26 | Preferred temperature during waking hours. |
@@ -277,17 +255,17 @@ the saving comes from.
 | Setting | Default | Range | What it means |
 |---|---|---|---|
 | The house has a hot water tank | unticked, or your Quick setup answer | on/off | On: hot water is planned and the tank charged. Leave it off unless the heat pump really heats a tank; the other fields only apply while it is on. |
-| Hot water tank size | 200 L | 50–1500, 10 steps | A larger tank stores more cheap electricity and can skip more expensive hours. |
-| Highest tank temperature to charge to | 55 °C | 40–65 | An upper limit on charging, not a target. The tank is only filled this high when storing extra cheap heat pays. A disinfection cycle goes above it while the cycle runs. |
+| Hot water tank size | 200 L | 50–1500, 10 steps | As on [Hot water tank and inlet](#hot-water-tank-and-inlet). |
+| Highest tank temperature to charge to | 55 °C | 40–65 | As on [Hot water](#hot-water). |
 | Hot water temperature you need | 45 °C | 35–55 | What the plan aims to reach inside the time frames below. Must be at least 5 °C below the charge limit, or the plan sits in permanent slight violation. |
-| Hot water used per day | 150 L/day | 50–1500 | Roughly your household's daily draw. Used to size what to store before each period. |
-| Tank heat loss | 0.3 °C/h | 0.05–3.0, 0.05 steps | Standby cooling at 45 °C in a 20 °C room. A starting point only: the real rate is measured and refined. |
-| Only plan hot water for set times | on | on/off | Off keeps the tank hot around the clock, which costs noticeably more. |
+| Hot water used per day | 150 L/day | 50–1500 | As on [Hot water tank and inlet](#hot-water-tank-and-inlet). |
+| Tank heat loss | 0.3 °C/h | 0.05–3.0, 0.05 steps | As on [Hot water tank and inlet](#hot-water-tank-and-inlet). |
+| Only plan hot water for set times | on | on/off | As on [Hot water](#hot-water). |
 | When you need hot water | `06:00-08:30, 17:00-22:00` | 24-hour times, comma separated | The tank is heated in the cheapest hours before each period. Each period must be at least 15 minutes — one planning step; a shorter one can fall between two steps and never take effect. Leave empty to let the integration learn your habits from actual usage. |
-| Let the tank cool to | 20 °C | 10–55 | How cold the tank may get between periods. The default is roughly room temperature — nothing is spent at all. |
-| Run an anti-legionella cycle | on | on/off | Because the tank spends long stretches cool, it is periodically heated to the anti-legionella temperature. Whether to run this cycle follows local guidance; ask your installer. |
+| Let the tank cool to | 20 °C | 10–55 | As on [Hot water](#hot-water). |
+| Run an anti-legionella cycle | on | on/off | As on [Hot water](#hot-water). |
 | Anti-legionella temperature | 60 °C | 55–70 | The temperature each cycle heats the tank to; 60 °C is the default, not a recommendation. Take the value from local guidance or your installer. This applies only while a cycle is running: if it is above the charge limit above, the tank goes above that limit for the cycle and at no other time. |
-| Anti-legionella interval | 7 days | 1–30 | Placed in the cheapest hour before each deadline. |
+| Anti-legionella interval | 7 days | 1–30 | As on [Hot water](#hot-water). |
 
 Per-weekday windows are an options-page feature (see
 [Hot water](#hot-water) under *Changing settings later*); the setup wizard's
@@ -342,10 +320,10 @@ control, described once here rather than twenty-three times below:
 | Your system, as configured | A read-only picture of your setup, drawn from the same description the card's setup tab uses |
 | Comfort and temperatures | The temperature band, the heating day, weekend and holiday profiles, and the mold guard |
 | Hot water | Time frames, the temperatures the tank is held to, and anti-legionella |
-| Savings vs comfort | The weights, the interval, and what a compressor start costs |
+| Savings vs comfort | The weights, the interval, what a compressor start costs, and caution with guessed prices |
 | Grid peak tariff | The monthly capacity charge and the clock it is measured on |
 | Away and holiday mode | An occupancy source, a holiday calendar, and the two setback temperatures |
-| Pre-fill from a heat pump device | Suggested values read from the pump's own device entities or a GCHV pump's Modbus package |
+| Pre-fill from a heat pump device | Suggested values read from the pump's own device entities or a GCHV pump's Modbus package, edited before they are saved |
 | Quick setup | The one-page house questions from [initial setup](#initial-setup), pre-filled with this entry's own answers: change one and submit to re-derive the thermal model; untouched, nothing is written |
 
 | Advanced settings | What lives there |
@@ -361,11 +339,11 @@ control, described once here rather than twenty-three times below:
 | Hot water tank and inlet | Volume, daily draw, inlet water, greywater, disinfection extras |
 | Hot water circulation | The DHW loop pump and its lead time |
 | Solar panels | Array size, efficiency, export compensation |
-| Self-learning and diagnostics | The staleness watchdog and the three core learners |
+| Self-learning and diagnostics | The staleness watchdog, comfort learning, identification, the price prior and a week of debug data |
 | Advanced learning features | Outage recovery, weather/plant learners, curve learning |
 | Fuse and peak guards | Main fuse, the fuse cap, the live peak guard, the heat pump's silent mode |
 | Transfer fees and contract | DSO product, per-kWh fees, the fixed-contract comparison |
-| Heat curve control | MQTT topics, the offset entity and displace limits |
+| Heat curve control | MQTT topics, the offset entity, displace limits and the controller response time |
 | Reset to factory defaults | The settings, the learned values, or both, back to a fresh installation; undone by `restore_learned_snapshot` |
 
 ### Your system, as configured
@@ -584,7 +562,7 @@ What the second form can suggest, and where each value comes from:
 | Pump's own night-mode schedule | Night mode start and end (0206H, 0207H) | hour × 256 plus minute |
 | Heat pump max power (kW) | Unit capacity (1006H) | the unit's thermal capacity divided by the nominal COP in force |
 | What that set-point entity expects | Control mode (100DH) | *flow* when the unit runs on water temperature control |
-| What the control entity expects | Control mode (100DH) | *flow* on water temperature control, and only where the two-zone model the building page requires for it is configured |
+| What the control entity expects | Control mode (100DH) | *flow* on water temperature control, and only where the two-zone model the **Heating system and heat storage** page requires for it is configured |
 | Outdoor temperature sensor, Hot water tank temperature sensor, Supply (flow) water temperature, Return water temperature, Actual frequency sensor (recommended for control), Capacity limited (night mode), Fault alarm (*HP Alarm*) | the package's own sensors | suggested only while that slot is empty |
 
 A register that is missing or unreadable suggests nothing, a value equal to the
@@ -690,7 +668,7 @@ are on **Power and solar sensors**; mode / defrost / online / fault are on
 **The return slot is the pump loop's return, not necessarily the floor's.**
 If the pump feeds your floor loops directly, with no buffer tank and no mixing
 valve in between, the two are the same water and the same sensor may go in both
-this field and *Floor or radiator loop return temperature sensor* on the sensors page. Behind a buffer
+this field and *Floor or radiator loop return temperature sensor* on the **Sensors and entities** page. Behind a buffer
 tank or a mixing valve they are **different water**: the pump's return comes
 back from the tank, the floor's from the slab, and they can differ by ten
 degrees or more. *Floor or radiator loop return temperature sensor* is what the optimizer estimates
@@ -1111,13 +1089,13 @@ catalog below keys off.
 | Drinking water held inside the tank | 30 L | 0–500 | The coil's content or the inner tank (about 100–250 L); 0 for a station. It adds to the store's heat capacity. |
 | Run the legionella cycle anyway | off | on/off | With 3 L or less of drinking water in the tank there is none standing to disinfect, so the cycle defaults off there; this forces it on. Whether a tank this small needs the cycle follows local guidance; ask your installer. |
 | Temperature after the wood/heat-pump mixing valve | none | a sensor | With the tank sensors, this says how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing. |
-| Wood tank top sensor | none | a sensor | **The switch for the two-tank model.** Together with the bottom sensor it says how much a fire has left: a hot top over a cold bottom means the charge is nearly spent. |
+| Wood tank top sensor | none | a sensor | Either wood tank sensor, top or bottom, switches the two-tank model on behind a throttling valve with two zones. Together with the bottom sensor it says how much a fire has left: a hot top over a cold bottom means the charge is nearly spent. |
 | Wood tank bottom sensor | none | a sensor | With the top sensor the two are averaged for the remaining-energy estimate; the top alone is read as 5 °C colder than it shows, and the bottom alone gives no estimate. |
 | Wood tank volume | 500 L | 50–3000, 50 steps | Bounds how much free heat a fire can still deliver. The Quick setup question **Wood buffer tank** answers this with one toggle. |
 | Hot water refilled through the wood tank | off | on/off | The hot water tank's cold inlet passes through a coil in the wood tank, so refill water arrives preheated. Only takes effect when the wood tank is modelled as its own store. |
 | Wood furnace | off, unless a wood tank, coil or flue sensor is already set | on/off | Off hides the wood probes, detection and the four fuel-price fields; stored values are kept. A lone 500 L tank volume does not turn this on. |
 | Detect a wood furnace or other heat source | off | on/off | Watches the hot-water and buffer tanks for warming the heat pump cannot explain: rising while the compressor is off, or faster than the pump could deliver. While a source is believed active, planned electric hot water is held back — paying to heat water already being heated for free is the most expensive mistake available. Two consecutive confirming samples are needed before it acts. |
-| Stove or flue sensor (optional) | none | a `sensor`, `binary_sensor`, `switch` or `input_boolean` | A flue thermostat or stove switch you already have. Trusted over the automatic detection in both directions — it can say a fire is lit, and it can say one is not. A switch stays trusted until you change it; a temperature probe is trusted for an hour after its last report, so one stuck reading hot on a flat battery cannot hold heating back forever. |
+| Stove or flue sensor (optional) | none | a `sensor`, `binary_sensor`, `switch` or `input_boolean` | A flue thermostat or stove switch you already have. Trusted over the automatic detection in both directions — it can say a fire is lit, and it can say one is not. A switch stays trusted until you change it; a temperature probe is trusted for an hour after its last report, so one stuck reading hot on a flat battery cannot hold heating back forever. A number is read by its unit: a temperature means a fire above 30 °C; a power sensor (W or kW) means one above 100 W, so a boiler's standby draw reads off; a number with no unit reads 1 as on and is otherwise taken as a flue temperature, so a power sensor must carry its unit. |
 | Temperature rise that counts as evidence | 1.5 °C/h | 0.5–10, 0.1 steps | The tank-warming rate above which something is judged to be heating the tank. Below it, sensor quantisation and thermosiphon drift dominate. Raise it if normal operation triggers detection. |
 | How long to keep assuming it after it stops | 90 min | 15–360, 15 steps | After the evidence fades, the assumption decays over this window rather than clearing — re-planning a full charge the instant a fire burns down is the wrong move. A sensed wood tank can shorten the window, never extend it. |
 | Wood type | Mixed | Birch · Pine · Mixed | The billed species. Used with packing and the price below to get a SEK/kWh figure for the cheaper-than-pump sensor. |
@@ -1148,7 +1126,7 @@ turning the preset on.
 
 | Setting | Default | Range | What it means |
 |---|---|---|---|
-| Derive thermal values from the building type | off | on/off | While this is on, **every save of this page** recalculates the ten derived values on *Thermal model (expert)* from your answers below and overwrites whatever is there. It never runs at any other time. Changing one of those values to a different number on the expert page switches this back off, so your own number stays; re-saving the expert page unchanged does not. |
+| Derive thermal values from the building type | off | on/off | While this is on, **every save of this page** recalculates the ten derived values on *Thermal model (expert)* from your answers below and overwrites whatever is there. It never runs at any other time. Changing one of those values to a different number on *Thermal model (expert)* switches this back off, so your own number stays; re-saving *Thermal model (expert)* unchanged does not. |
 | The six questionnaire fields | as setup | see setup step 3 | Identical questions and choices; one field list serves both flows. |
 | Window area facing the sun | 10 m² | 0.01–50, 0.5 steps | Glazing that gets direct sun. Not derived by the preset. |
 | How much sunlight the windows let through | 0.7 | 0.1–1.0 | The glazing's solar heat gain coefficient. |
@@ -1435,7 +1413,7 @@ the model and the settings on the pages above can never drift apart.
 Most people never touch this. The layout is derived from what you configured:
 
 - no throttling mixing valve → **No mixing valve**;
-- a throttling valve, two zones **and** a wood tank top sensor → **Two tanks, one 4-way valve**;
+- a throttling valve, two zones **and** a wood tank sensor, top or bottom → **Two tanks, one 4-way valve**;
 - any other throttling valve → **One tank behind a valve**.
 
 The layout editor on the card's Setup tab is where you override that, and
@@ -1678,8 +1656,8 @@ the entry and the scope; if Home Assistant refuses to unload the entry, the call
 fails and nothing is changed. Within a week of it, `restore_learned_snapshot` undoes it.
 **`diagnose_interval`** attributes the last interval's temperature error
 input by input and publishes the result on the Prediction Accuracy sensor.
-**`debug_collect`** takes `action`: `start`, `stop` or `status`. Collect a week of debug data is the learning page's option that turns the collection on. `start` turns
-the learning page's debug-collection option on, which reloads the entry and
+**`debug_collect`** takes `action`: `start`, `stop` or `status`. Collect a week of debug data is the **Self-learning and diagnostics** page's option that turns the collection on. `start` turns
+the **Self-learning and diagnostics** page's debug-collection option on, which reloads the entry and
 begins the week (or clears a collection that has already finished and begins
 again). `stop` ends it now, which is what the Finalize Debug Collection button
 does. `status` reports how many cycles it holds and how large it is, and that
diff --git a/docs/dashboard-card.md b/docs/dashboard-card.md
index e4959723fc..a5a3574989 100644
--- a/docs/dashboard-card.md
+++ b/docs/dashboard-card.md
@@ -620,7 +620,7 @@ the configured schedule the plan sensors publish as `dhw_windows_spec`, not
 from the plan's reading of it (`dhw_windows`), which on a weekly schedule is
 one day's windows; an integration that publishes no spec, or an install with
 nothing configured, still pre-fills from the plan. Per-weekday *overrides* —
-the seven one-day fields on the Hot water options page — sit outside this
+the seven one-day fields on the **Hot water** options page — sit outside this
 editor: it saves the schedule it shows, and what it shows is the ordinary
 spec. When overrides are in force the plan honours them instead, and the
 [resolved band](#the-two-kinds-of-dashed-line) on the chart is what follows
diff --git a/docs/heat-curve.md b/docs/heat-curve.md
index 8a3b595b87..12671c2384 100644
--- a/docs/heat-curve.md
+++ b/docs/heat-curve.md
@@ -296,7 +296,8 @@ owed then, a warning names the entity and the value to set by hand.
 
 **Where the defaults come from.** A web survey of controller documentation
 (handoff-body/r10-ghc-research 52f5a442, BODY.md, "Recommended defaults";
-*[documented]*, *[forum]*, *[estimate]* and *[snippet only]* mark the evidence)
+*[documented]*, *[forum]*, *[estimate]*, *[snippet only]* and, below,
+*[measured]* mark the evidence)
 found no manufacturer endurance figure for a generic curve parameter, so these
 rest partly on forum posts and estimates; lower them if your controller's maker
 documents a quota.
@@ -326,15 +327,19 @@ documents a quota.
 writes the baseline plus the displace, which moves the water target by the
 displace only if the parameter shifts the whole curve. Many controllers' curve
 settings are not shifts. On a Luxtronik (controller firmware V3.92.3, from one
-outside contributor's static analysis of its heating-curve function, checked
-against the targets that contributor's controller reported *[third party]*) the
+outside contributor's static analysis of its heating-curve function) the
 two curve parameters are the end point E and the *Parallelverschiebung* F,
 5 to 35 °C, and the target at outdoor temperature T is
 
     F + (E − 20) × (F − T) / (20 − (T − F) / 2)
 
 before the circuit's minimum and maximum clamp it (the return target for the
-heating circuit, the flow target for a mixing circuit). F is the outdoor
+heating circuit, the flow target for a mixing circuit). T is the instantaneous
+outdoor temperature, not the controller's averaged one. A controlled test on
+one install (Bankaifan: firmware V3.92.3, an LWDV 91-1/3, the optimizer off)
+read the return target at five E/F pairs within 0.1 K of the formula
+*[measured]*; at E/F 30/22 and an outdoor 8.25 °C the formula gives 27.12 °C
+against 27.1 °C read, where the averaged 6.5 °C would give 27.59 °C. F is the outdoor
 temperature at which the target equals the outdoor temperature, and moving it
 changes the slope too: it is neither a parallel shift nor a foot point the
 curve turns about. With E = 30, raising F from 22 to 23 °C raises the target
diff --git a/docs/how-it-works.md b/docs/how-it-works.md
index 19a35fea0e..3b3c50ecb3 100644
--- a/docs/how-it-works.md
+++ b/docs/how-it-works.md
@@ -71,12 +71,12 @@ sequenceDiagram
     S-->>C: staleness check → Input Problem sensor,<br/>learners freeze on bad input
     C->>M: build forecast arrays (24 h, 15-minute steps)
     M-->>O: predicted heat demand, COP, solar gain,<br/>DHW draw quantiles
-    O->>O: solve: hot water first (LP + repair),<br/>then space heating around it,<br/>then one co-optimization pass
+    O->>O: solve: minimize cost + comfort penalty<br/>subject to comfort floor, tank limits,<br/>legionella clock, fuse and peak caps:<br/>hot water first (LP + repair), then space<br/>heating around it, then one co-optimization pass
     O-->>C: space + DHW slot plan
     C->>C: apply manual-plan pins (≤20 h),<br/>safety releases pinned-off slots
-    C->>E: publish plan sensors, switch heat pump,<br/>heat-curve displace / frequency advice
+    C->>E: publish plan sensors, switch the heat pump,<br/>heat-curve displace / frequency advice
     Note over C: between plans the peak guard folds power-meter events<br/>and flips a flag (2 agree engage / 2 clear).<br/>It never solves — the next solve only reads the flag
-    Note over M: afterwards: compare prediction vs reality,<br/>nudge learned parameters
+    Note over M: afterwards: compare prediction against reality,<br/>nudge the learned parameters
 ```
 
 **Why hot water is solved first.** The two circuits share one compressor but
@@ -306,8 +306,10 @@ Defaults, for orientation: upper mass 3 kWh/°C, lower 8 kWh/°C, upper loss
 0.08 kW/°C, lower 0.07 kW/°C, inter-zone transfer 0.5 kW/°C, radiator share
 0.4, buffer tank 35 L. Single-zone defaults are a 10 kWh/°C house at
 0.15 kW/°C. When two-zone parameters are not configured the model falls back to
-single-zone; hot water optimization activates as soon as any one of a DHW
-temperature sensor, a tank volume or a set of demand windows is configured.
+single-zone. Hot water is planned when **The house has a hot water tank** is
+ticked; an entry created before that switch existed has no answer stored, and
+there hot water is planned when any one of a DHW temperature sensor, a tank
+volume or a set of demand windows is configured.
 
 ### Heat loss, wind and rain
 
@@ -777,14 +779,17 @@ zero confidence.
 Added per kWh moved through the grid, and increasingly by time of day: several
 Swedish grid companies charge roughly 25 öre/kWh more on winter weekdays 06–22.
 Tibber's price does not include it, and a price sensor includes it only if you
-added it there yourself. Configure it on the Grid costs page — as
+added it there yourself. Configure it on **Advanced settings → Transfer fees and
+contract** — as
 time-of-use rules like `Nov-Mar Mon-Fri 06:00-22:00 = 0.25`, as a flat figure,
 or as a live sensor — and every planned hour is priced at spot *plus* fee, which
 moves load to nights and weekends in winter even when spot alone would not. The
 fee is booked as its own line in the monthly ledger, and the learned price prior
-never sees it. A fee component above a plausibility bound (10 SEK/kWh) is
-flagged, not refused: it is almost always öre typed into a field expecting the
-major unit — the 100× slip — so the integration raises a repair issue naming the
+never sees it. A time-of-use rule above a plausibility bound (10 SEK/kWh, in
+your price currency's units) is refused when you save it: it is almost always öre
+typed into a field expecting the major unit — the 100× slip. A fee above the bound
+that reaches the plan any other way, such as from a fee sensor or a stored
+setting, is flagged, not refused: the integration raises a repair issue naming the
 rate and where it came from, and the plan goes on running on exactly what you
 configured. Mutating or suppressing the value would make the planning prices
 silently diverge from what you typed and from the settlement paths reading the
@@ -820,7 +825,7 @@ Four things matter:
 
 Most real effekttariffs also do not bill every hour equally: many count only
 weekday daytime peaks, bill night peaks at half rate, or apply only
-November–March. Month, hour and weekday masks on the Grid costs page teach the
+November–March. Month, hour and weekday masks on the **Grid peak tariff** page teach the
 plan which hours a peak actually costs money in, so night-time stacking that is
 genuinely free stops being avoided. Metering windows are anchored at local
 midnight and stepped by the window length, which is what makes 90- and
@@ -856,10 +861,10 @@ water is the wrong trade.
 ### Compressor starts
 
 A start costs oil dilution, wear, and the loss while the system re-establishes
-steady state. It is modelled as a smooth term on the step-to-step power
-difference, which keeps the problem continuous — a true minimum-runtime
-constraint would make it a mixed-integer program, not affordable inside a Home
-Assistant update.
+steady state. The solve charges the cycling cost once per start, an off-to-on
+edge of the compressor; a change of level inside a run costs nothing, and the
+commit pass in [The objective, term by term](#the-objective-term-by-term)
+(*A priced start is counted as one start*) turns the plan into whole runs.
 
 It defaults to **zero**, because the measurement came first: realistic plans
 make two to four starts a day, so most installs have nothing to fix. The plan's
@@ -872,7 +877,7 @@ eventual swap — and an opt-in switch lets that realised wear price floor the
 cycling cost the optimizer plans with.
 
 A switch between hot water and heating at a steady draw is invisible to the
-cycling term, which prices swings in the total draw. On a pump that stops
+cycling term, which counts starts of the combined draw. On a pump that stops
 the compressor at such a switch, it is a stop and a start. With **Pump duty
 control** at Control the optimizer learns, per direction, how often a switch
 it wrote stopped the compressor and for how long; once that is established
@@ -938,7 +943,7 @@ Measurement is only ever allowed to argue for *less* trust in the fire, never
 more: a wrong promise of free heat is a cold house in winter.
 
 **With a two-zone house and a mixing valve, the wood tank becomes its own
-modelled store.** With the wood-tank top probe configured on such a system, the
+modelled store.** With a wood-tank probe, top or bottom, configured on such a system, the
 model simulates two tanks side by side: a burn charges the *wood* tank, the
 4-way valve draws wood-first while the wood side can meet the flow temperature
 and shifts to the heat-pump tank as it depletes, and the blend law is the same
@@ -973,7 +978,7 @@ while it is stale, the wood tank is not a store of its own: the model keeps the
 one buffer tank, and a burn is the bounded free heat described above.
 
 If your hot water tank refills **through a coil immersed in the wood tank**,
-enable that option on the heating-system page: refill water then enters
+enable that option on the **Heating system and heat storage** page: refill water then enters
 preheated whenever the modelled wood tank is warm, each draw costs less
 electricity, and exactly that heat is drawn out of the wood tank. It only acts
 while the wood tank is modelled as its own store.
@@ -1048,8 +1053,11 @@ restart.
 So each input has a maximum age, and an over-age value is treated as **missing**
 rather than as data: the learners freeze rather than training on it. A room
 temperature may reasonably be minutes old and an outdoor forecast hours, so the
-limits differ per input (60 minutes for indoor and tank temperatures, 180 for
-outdoor, 30 for power meters, with a configurable slack multiplier). The **Input
+limits differ per input (six hours for the indoor, tank, floor-return and
+lower-floor temperatures, whose probes report only on change and can stay silent
+through a calm night; 180 minutes for outdoor; 30 for a power meter that polls,
+none for one that reports only on change and holds 0 W while the pump idles; 60
+for the valve outlet and the wood tank; with a configurable slack multiplier). The **Input
 Problem** binary sensor names which inputs are stale, how old they are, and why
 the learners paused. It is on by default, because it protects everything else
 and costs nothing. Learning also freezes while an external heat source is active
@@ -1133,7 +1141,7 @@ discards the evidence gathered on the weaker one.
 
 **An estimated power reading.** The heat-loss learner reads a power figure the
 heat pump computes for itself exactly as it reads a revenue meter: both are the
-measured draw. The *meter or estimate* setting on the metering page decides only
+measured draw. The *meter or estimate* setting on the **Power and solar sensors** page decides only
 whether a COP counts as measured, not what the learners train on. If yours is
 an estimate and it reads high, the house looks leakier by about the same
 factor, and the plan buys heat it does not need.
@@ -1161,7 +1169,7 @@ meter.
 **Measured COP, and the model's COP.** A COP is *measured* only where both sides
 are meters: a heat energy meter or a thermal power meter for the heat, and a
 power or energy meter for the electricity, neither of them the pump's own
-estimate (the *meter or estimate* settings on the metering page), and, for an
+estimate (the *meter or estimate* settings on the **Power and solar sensors** page), and, for an
 interval that heated hot water, a heat reading declared to see the hot-water
 circuit. Only a measured COP is recorded and graded. Every other install still
 trains `cop_scale`, from the vendor's estimate or from the commanded-versus-
@@ -1361,6 +1369,13 @@ by the achieved temperature excursion, because R² cannot see that a flat fit
 explains flat data well. If the data cannot support three columns at all, the
 fit degrades to the two-column form and reports no gains figure.
 
+The loss coefficient the identification publishes (`heat_loss_kw_per_c` in its
+attributes) is on the configured zone total, the upper floor's loss plus the
+lower floor's as configured, which is the base the learned heat-loss scale
+multiplies. It is not the effective loss `heat_loss_w_per_k` reports: on a
+two-zone house that effective figure also carries the learned lower-floor ratio,
+so once that ratio rises above 1 the identification figure reads below it.
+
 ### The rest of the learners
 
 | Learner | Learned from | Bound / safeguard |
diff --git a/docs/img/card/make_card_figures.mjs b/docs/img/card/make_card_figures.mjs
index 12b597ecbe..c57ff8e8f7 100644
--- a/docs/img/card/make_card_figures.mjs
+++ b/docs/img/card/make_card_figures.mjs
@@ -1,15 +1,15 @@
 // Generates the docs/ figures that are pictures OF THE CARD, by running the
 // shipped card through the same rig tests/card.mjs uses and annotating what it
-// drew. Nothing here draws a chart: every coordinate a callout points at is
+// drew. Nothing here draws a chart. Every coordinate a callout points at is
 // read back out of the card's own output, so a series that moves takes its
 // label with it and a series that stops being drawn takes its label away.
 //
 // Lives beside its output because `docs/` is INERT in tests/closure.py --
 // nothing under tests/ reads it -- so the generator needs no closure entry and
-// changing it selects no gate script. The cost of that is that nothing re-runs
-// it either: a change to what the CARD draws leaves these figures stale and no
-// check anywhere says so, so the seat that changes the card is the one that
-// has to run this (#558 C2/C3). tests/card_drift.mjs says the same thing where
+// changing it selects no gate script. The cost is that nothing re-runs it
+// either. A change to what the CARD draws leaves these figures stale, and no
+// check anywhere says so. The seat that changes the card has to run this
+// (#558 C2/C3). tests/card_drift.mjs says the same thing where
 // that seat will be reading. (A generator under tools/ would be an
 // orphan until tests/closure.py named it, and closure.py is a GATE_FILE.)
 //
@@ -59,12 +59,12 @@ const cardSrc = fs.readFileSync(path.join(ROOT, CARD_PATH), "utf8");
  *
  * The instant matters. The plotted window is `[now, now + horizon]`
  * (`defaultWindow`), so the now marker sits at the plot's left edge on every
- * real install -- the plan starts at now -- and it is drawn at all only while
- * the clock is inside the window. Freezing at the payload's first sample is
- * therefore both the faithful view and the one whose plot is full: any later
- * instant leaves the tail of the window empty, and any earlier one (the real
- * clock, months away) trips `defaultWindow`'s historical-data fallback and
- * draws no marker.
+ * real install, where the plan starts. It is drawn at all only while the clock
+ * is inside the window. Freezing at the payload's first sample is therefore
+ * both the faithful view and the one whose plot is full. Any later instant
+ * leaves the tail of the window empty, and any earlier one (the real clock,
+ * months away) trips `defaultWindow`'s historical-data fallback and draws no
+ * marker.
  */
 function renderChart(planPath, extraConfig) {
   const plan = JSON.parse(fs.readFileSync(planPath, "utf8"));
@@ -173,8 +173,8 @@ function at(pts, frac) {
 }
 
 /** Only one series visible, as a real card config would ask for it.
- * `series: {key: false}` is the documented option, and hiding the rest makes
- * the card rescale the axes to what is left -- so each panel is the card's own
+ * `series: {key: false}` is the documented option. Hiding the rest makes the
+ * card rescale the axes to what is left, so each panel is the card's own
  * answer to "show me just this", not a crop with the neighbours painted out. */
 function onlySeries(keep) {
   const series = {};
@@ -209,7 +209,7 @@ function bbox(lists) {
 
 const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
 
-// The one font stack, matching the hero in README.md.
+// The system font stack, the same one make_model_figures.py's FONT draws with.
 const FONT = `-apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`;
 const INK = "#1c1c1c";
 const RULE = "#8a8a8a";
diff --git a/docs/img/model/make_card_weekly_figure.mjs b/docs/img/model/make_card_weekly_figure.mjs
index 8feb8fe2ca..4037ab9df1 100644
--- a/docs/img/model/make_card_weekly_figure.mjs
+++ b/docs/img/model/make_card_weekly_figure.mjs
@@ -1,15 +1,15 @@
 // Regenerates docs/img/model/card-dhw-band-weekly.png: the shipped card's enlarged
 // Plan page across a Friday and a Saturday, with a per-weekday hot-water
-// schedule (`weekdays 07:30-08:30, weekend 19:00-21:00`) in force, so the
-// tank's dashed lower edge is held at the 45 degree minimum inside Friday's
-// morning window and Saturday's evening window and runs free outside them.
+// schedule (`weekdays 07:30-08:30, weekend 19:00-21:00`) in force. The tank's
+// dashed lower edge is held at the 45 degree minimum inside Friday's morning
+// window and Saturday's evening window and runs free outside them.
 //
 // The card is the real one, in real Chromium (a picture OF the card, like
 // card-plan-chart.png and docs/img/card/*; the older picture was taken from an
 // earlier card design and nothing re-ran it). Only the payload is built here:
 // the solved one-day payload tests/plan_view.py writes, repeated onto a
-// second day shifted to start on a Friday, with the second day's prices
-// marked estimated and its evening lower edge 2.5 degrees under the tank curve
+// second day shifted to start on a Friday. The second day's prices are marked
+// estimated, and its evening lower edge sits 2.5 degrees under the tank curve
 // (which sits at or above the 45 degree minimum) so the clamp is visible.
 //
 //   python3 tests/plan_view.py
diff --git a/docs/img/model/make_model_figures.py b/docs/img/model/make_model_figures.py
index 92407d290a..01fc16ebf0 100644
--- a/docs/img/model/make_model_figures.py
+++ b/docs/img/model/make_model_figures.py
@@ -5,10 +5,11 @@ Every curve here is produced by calling production code -- ``ThermalModel``,
 writes -- so a figure cannot go on illustrating a claim the model has stopped
 making. Nothing is drawn from the prose it accompanies.
 
-Lives beside its output because ``docs/`` is INERT in ``tests/closure.py``:
-nothing under ``tests/`` reads it, so it needs no closure entry and editing it
-selects no gate script. (A generator under ``tools/`` would be an orphan until
-``closure.py`` named it, and ``closure.py`` is a GATE_FILE.)
+Lives beside its output. ``docs/`` is INERT in ``tests/closure.py``, but this
+file is not: ``tests/doc_claims.py`` imports it, so ``closure.py`` lists it in
+INERT_EXCEPT, ``tests/closures.json`` puts it in that script's closure, and
+editing it selects ``doc_claims.py``. (A generator under ``tools/`` would be an
+orphan until ``closure.py`` named it, and ``closure.py`` is a GATE_FILE.)
 
     python3 tests/plan_view.py                       # writes the plan payload
     PYTHONPATH=tests/hastub:tests:custom_components \
@@ -436,10 +437,10 @@ def store_decay():
 
     The heat is injected as ``dhw_power_thermal`` because the claim is about a
     kWh *delivered into the tank*. ``simulate_dhw_only`` would be the shorter
-    call and the wrong one: ``extend_dhw_temps`` multiplies its schedule by
-    ``compute_cop_dhw`` first, so its input is electricity and the curve would
-    carry the COP at whatever outdoor temperature was chosen -- 2.16x here, an
-    entirely invented feature of the plot.
+    call and the wrong one. ``extend_dhw_temps`` multiplies its schedule by
+    ``compute_cop_dhw`` first, so its input is electricity, and the curve
+    would carry the COP at whatever outdoor temperature was chosen: 2.16x
+    here, an entirely invented feature of the plot.
     """
     _, p = params()
     m = ThermalModel(p)
diff --git a/docs/img/readme/mermaid-one-interval-dark.png b/docs/img/readme/mermaid-one-interval-dark.png
deleted file mode 100644
index 7d62805d7d..0000000000
Binary files a/docs/img/readme/mermaid-one-interval-dark.png and /dev/null differ
diff --git a/docs/img/readme/mermaid-one-interval.png b/docs/img/readme/mermaid-one-interval.png
deleted file mode 100644
index d69985147c..0000000000
Binary files a/docs/img/readme/mermaid-one-interval.png and /dev/null differ
diff --git a/docs/img/readme/mermaid_figures.json b/docs/img/readme/mermaid_figures.json
index 2163081bba..da48d4ec02 100644
--- a/docs/img/readme/mermaid_figures.json
+++ b/docs/img/readme/mermaid_figures.json
@@ -16,13 +16,6 @@
    "block_sha256": "e14dda04c9aa932ef2255be95c1220aacb2475423f59db71972a7d84d51e0e64",
    "png_sha256": "57b03429cdbed126c15494b4a1515517447730685f9a418ac03fee39a47b43b4",
    "png_dark_sha256": "3fd4a950793a122073d89662333d1dfb016a7317bbad47077ece1a0041e482d5"
-  },
-  {
-   "png": "docs/img/readme/mermaid-one-interval.png",
-   "png_dark": "docs/img/readme/mermaid-one-interval-dark.png",
-   "block_sha256": "a9e8fdb9d6f7956aff52a9a123766d95cdbdce1764536b2edf050447f088429a",
-   "png_sha256": "5efa80ae8c2358b86510bc67f9b1d3f3603a8c5a1adf9b8ad3bafa53afd10b84",
-   "png_dark_sha256": "e3cefd8a1dbd3b885586cc07b3444a9b2180ec778c8853a6636233bde308537e"
   }
  ]
 }
diff --git a/docs/img/readme/render_mermaid.mjs b/docs/img/readme/render_mermaid.mjs
index 03e92d680a..250af05632 100644
--- a/docs/img/readme/render_mermaid.mjs
+++ b/docs/img/readme/render_mermaid.mjs
@@ -25,7 +25,7 @@ const OUT = 'docs/img/readme';
 const MANIFEST = path.join(ROOT, OUT, 'mermaid_figures.json');
 const MERMAID_JS = process.env.MERMAID_JS || path.join(ROOT, 'tools/site/node_modules/mermaid/dist/mermaid.min.js');
 // one entry per block, in README order; the count is checked against the README below
-const NAMES = ['mermaid-how-the-pieces-fit', 'mermaid-setup-flow', 'mermaid-one-interval'];
+const NAMES = ['mermaid-how-the-pieces-fit', 'mermaid-setup-flow'];
 const sha = (b) => crypto.createHash('sha256').update(b).digest('hex');
 
 // the block body is what tests/doc_claims.py hashes: the text between the fence lines, trailing newline included
diff --git a/docs/index.html b/docs/index.html
index 57e0771219..59060614e1 100644
--- a/docs/index.html
+++ b/docs/index.html
@@ -399,13 +399,13 @@ footer a { padding-block: 9px }
       <p class="fine" data-copy>An illustrative day drawn by a toy planner on this page. It is not a recording of the integration, and no number is read off it.</p>
     </div></div>
     <ol class="steps-a" id="steps" style="list-style:none;margin:0;padding:0">
-      <li class="st" data-step="1"><div class="in" data-src="README.md#how-it-works">
+      <li class="st" data-step="1"><div class="in" data-src="docs/how-it-works.md#the-planning-cycle">
         <h3 data-copy><span class="n" aria-hidden="true">1</span>Read</h3>
         <ul><li>Published hourly prices</li><li>Temperature, wind, rain, forecast irradiance</li><li>Indoor/outdoor temps, tank temps, power</li></ul>
       </div></li>
       <li class="st" data-step="2"><div class="in">
         <h3 data-copy><span class="n" aria-hidden="true">2</span>Plan</h3>
-        <p class="q" data-src="README.md#how-it-works">Solve: minimize cost + comfort penalty subject to comfort floor, tank limits, legionella clock, fuse and peak caps</p>
+        <p class="q" data-src="docs/how-it-works.md#the-planning-cycle">Solve: minimize cost + comfort penalty subject to comfort floor, tank limits, legionella clock, fuse and peak caps</p>
         <p data-src="README.md#what-it-does">A 24-hour model-predictive plan is re-solved on every interval against the full forecast trajectory, not against the weather right now.</p>
       </div></li>
       <li class="st" data-step="3"><div class="in" data-src="README.md#what-it-does">
@@ -415,12 +415,12 @@ footer a { padding-block: 9px }
       </div></li>
       <li class="st" data-step="4"><div class="in">
         <h3 data-copy><span class="n" aria-hidden="true">4</span>Act</h3>
-        <p class="q" data-src="README.md#how-it-works">Publish plan sensors, switch the heat pump, heat-curve displace / frequency advice</p>
+        <p class="q" data-src="docs/how-it-works.md#the-planning-cycle">Publish plan sensors, switch the heat pump, heat-curve displace / frequency advice</p>
         <p data-src="README.md#known-limitations">The plan is re-solved once per optimization interval — 30 minutes by default — and holds until the next solve.</p>
       </div></li>
       <li class="st" data-step="5"><div class="in">
         <h3 data-copy><span class="n" aria-hidden="true">5</span>Learn</h3>
-        <p class="q" data-src="README.md#how-it-works">Afterwards: compare prediction against reality, nudge the learned parameters</p>
+        <p class="q" data-src="docs/how-it-works.md#the-planning-cycle">Afterwards: compare prediction against reality, nudge the learned parameters</p>
         <p data-src="README.md#what-it-does">Every learner is snapshotted weekly (the last eight are kept), and a drift watchdog can roll them back to the last healthy snapshot.</p>
         <p data-copy>The full theory: <a href="how-it-works.html">how it works</a></p>
       </div></li>
@@ -531,7 +531,7 @@ footer a { padding-block: 9px }
       <div class="pp p4"><h3 class="pph">Heat curve, offset entity</h3><div><span class="eyebrow">You provide</span><p>a controller whose volatile whole-curve offset is a number entity (for example a Luxtronik SHI heating offset)</p></div><div><span class="eyebrow">The optimizer writes</span><p>the same displace as a temperature difference via number.set_value, bounded to ±3 K by default; 0 again when the optimizer is turned off or unloaded</p></div></div>
       <div class="pp p5"><h3 class="pph">Heat curve, stored parameter</h3><div><span class="eyebrow">You provide</span><p>a controller with no volatile offset, whose stored curve setting is a number entity (kind persistent)</p></div><div><span class="eyebrow">The optimizer writes</span><p>its value before the first write plus the displace, within ±3 K and at most 12 writes a day by default; that value written back when the optimizer is turned off or unloaded</p></div></div>
       <div class="pp p3"><h3 class="pph">Compressor frequency</h3><div><span class="eyebrow">You provide</span><p>the compressor frequency exposed as a number entity (typically from Modbus or ESPHome)</p></div><div><span class="eyebrow">The optimizer writes</span><p>the recommended frequency via number.set_value — but only once you switch the mode to Control</p></div></div>
-      <div class="pp p0"><h3 class="pph" data-copy>None of these</h3><div class="one"><span class="eyebrow" data-copy>With none of them</span><p>Each path is optional, the three are independent of each other, and with none of them configured “the plan is published on sensors for your own automations to act on”</p></div></div>
+      <div class="pp p0"><h3 class="pph" data-copy>None of these</h3><div class="one"><span class="eyebrow" data-copy>With none of them</span><p>Each kind is optional, the three kinds are independent of each other, and with none of them configured “the plan is published on sensors for your own automations to act on”</p></div></div>
     </div>
   </div>
 </section>
diff --git a/docs/setup.md b/docs/setup.md
index b7baa69456..49c7fc99a4 100644
--- a/docs/setup.md
+++ b/docs/setup.md
@@ -112,30 +112,8 @@ HACS before it, or a manual install; see the
 
 The first two screens are the only required answers in the whole flow. After
 them, the flow asks how you want to finish, and each of the three answers
-still ends with a working entry. The whole flow, as the integration walks it:
-
-```mermaid
-flowchart TD
-    A["1 · Basics<br/>name, price source (Tibber token or price entity),<br/>weather entity"] --> B["2 · Optional sensors<br/>temperatures, on/off switch, solar,<br/>tank probes, pump signals"]
-    B --> M{"3 · Finish setup now? A menu:<br/>Quick setup (recommended) ·<br/>Continue setup · Finish setup now"}
-    B -. "only if another entry turned the pre-fill<br/>offer on and a device qualifies" .-> P0["Heat pump entities<br/>read from a device<br/>(leave the pick empty to skip)"]
-    P0 --> M
-    M -- "Quick setup (recommended)" --> Q["Quick setup<br/>five house toggles and<br/>the building questionnaire"]
-    Q --> P["Heat pump entities<br/>read from a device<br/>(leave the pick empty to skip)"]
-    P -- "back to the menu,<br/>without Quick setup" --> M
-    M -- "Finish setup now" --> R["Review and confirm<br/>(read-only summary)"]
-    M -- "Continue setup" --> T["4 · Temperatures<br/>target, band, day and night comfort,<br/>day hours"]
-    T --> C{"5 · How do you want to<br/>describe your building?"}
-    C -- "Describe my building<br/>(recommended)" --> E["Questionnaire<br/>structure, era, foundation,<br/>heated area, emitters"]
-    E --> F["Heat pump basics<br/>nominal COP,<br/>max power, min power"]
-    C -- "Enter thermal values<br/>directly" --> G["Thermal model<br/>masses, loss coefficient,<br/>COP, power limits"]
-    G --> H["Two-zone and solar<br/>per-floor masses, buffer tank,<br/>windows, orientation"]
-    F --> I["6 · Hot water<br/>tank, setpoint, time frames,<br/>anti-legionella"]
-    H --> I
-    I --> K["7 · Weather sensitivity<br/>wind and rain"]
-    K --> R
-    R --> J(["Confirming creates the entry:<br/>the first plan is solved within<br/>one optimization interval"])
-```
+still ends with a working entry. The whole flow, as the integration walks it,
+is drawn under the [README's Quick start](../README.md#quick-start--the-first-30-minutes).
 
 Every route ends on the same read-only review screen, and confirming there is
 what creates the entry.
@@ -189,8 +167,8 @@ Two things worth knowing about this menu:
 - **It belongs to adding a new entry, and Quick setup also to changing one.**
   The menu itself appears only while setting the integration up, but the
   Quick setup questions are also reachable afterwards: open the integration
-  and choose **Configure**, where **Quick setup** is the last entry on the
-  first menu. It asks the same questions over the entry's existing settings,
+  and choose **Configure**, where **Quick setup** is the last of the eight
+  pages on the first menu, just above **Advanced settings**. It asks the same questions over the entry's existing settings,
   each pre-filled with the entry's own recorded answer: change an answer and
   submit, and the thermal model is re-derived from the questionnaire;
   submit without changing anything and nothing is written. The device
@@ -219,7 +197,7 @@ sensible value you can refine later in Options.
 | Buffer tank | off | A tank between the heat pump and the heating circuits, large enough to store heat. "Yes" records a store-sized tank (500 litres; the shipped default of 35 litres models a small hydraulic separator, which cannot store a night's heat). The tank is only treated as a store — holding cheap heat and releasing it during expensive hours — if your heating system page also has a throttling mixing valve. |
 | Hot water tank | **on** | A tank the heat pump keeps full of domestic hot water. Leave it on if your heat pump makes hot water; turning it off removes hot water from the plan entirely. |
 | Wood furnace | off | A wood furnace heating the same water loop. The optimizer factors its heat in and stands the pump down while the fire is lit. |
-| Wood buffer tank | off | A second tank the wood furnace heats, separate from the heat pump's buffer. "Yes" records the tank's volume — and together with a throttling mixing valve, the two probes below it switch the two-tank physics on. |
+| Wood buffer tank | off | A second tank the wood furnace heats, separate from the heat pump's buffer. "Yes" records the tank's volume — and with a throttling mixing valve and the two-zone model, either probe below it switches the two-tank physics on. |
 
 The two probe pickers under the wood questions are the wood buffer's own
 gate — the volume alone changes nothing the model reads:
diff --git a/tests/backtest.py b/tests/backtest.py
index f8e7dd128c..295c08a0c1 100644
--- a/tests/backtest.py
+++ b/tests/backtest.py
@@ -235,12 +235,10 @@ for label, two_zone, price_key, weather_key in SCENARIOS:
     # spends 3.35 against the optimizer's 4.02 but ends 4.3 kWh colder, which
     # settles at 1.01 SEK. Its true cost is 4.36.
     caps = optimizer._settlement_caps(outdoor)
-    opt_end = optimizer._replay_end_state(
-        state, optimized, outdoor, wind, rain, solar, DT
-    )
-    greedy_end = optimizer._replay_end_state(
-        state, candidates["greedy cheapest"], outdoor, wind, rain, solar, DT
-    )
+    day = WeatherSeries(
+        outdoor_temps=outdoor, wind_speeds=wind, precipitation=rain, solar_radiation=solar)
+    opt_end = optimizer._replay_end_state(state, optimized, day, DT)
+    greedy_end = optimizer._replay_end_state(state, candidates["greedy cheapest"], day, DT)
     greedy_settled = greedy["cost"] + optimizer._deferred_energy_cost(
         opt_end, greedy_end, price_series, outdoor, caps=caps
     )
diff --git a/tests/closure.py b/tests/closure.py
index 38fce60859..6b96e3546a 100644
--- a/tests/closure.py
+++ b/tests/closure.py
@@ -657,6 +657,11 @@ INERT_EXCEPT = (
     # owed_unactioned's reader (the cap line, the design-review line), so that self-test reads it;
     # ci_predict's self-test-reads arm names it UNDER-SCOPED. Same route as owed_watch.py.
     "tools/audit/seat/owed_unactioned.py",
+    # R11-HOTFIX-CLOSURES-VERIFY-EIGHT: tests/entities.py parses verify_eight.py's `worker`
+    # to pin that it mutates early_cutoff.py only through source_swapped (0cd09e404c), so
+    # every run reads it. inert_reads alone left it UNDER-SCOPED: `check` compares a
+    # recording against the closure list only. Same route as owed_watch.py.
+    "tools/audit/seat/verify_eight.py",
     # R11-INSTR-head-readiness part E: the tick imports open_driver.py at load (`odrv`), so that
     # self-test reads it; ci_predict's self-test-reads arm names it UNDER-SCOPED, at the merge base
     # too. Same route as owed_watch.py.
@@ -821,14 +826,12 @@ INERT_EXCEPT = (
     "docs/img/brand/coffee.svg",
     # R10-README-GRAPHICS: the Marketplace arm of tests/doc_claims.py opens the manifest and hashes each mermaid
     # figure it names, light and dark, to refuse a block or a PNG that moved without the other. Same route as coffee.svg above:
-    # the docs/ prefix stays INERT, and the eight files move to doc_claims.py's recorded closure.
+    # the docs/ prefix stays INERT, and the six files move to doc_claims.py's recorded closure.
     "docs/img/readme/mermaid_figures.json",
     "docs/img/readme/mermaid-how-the-pieces-fit.png",
     "docs/img/readme/mermaid-setup-flow.png",
-    "docs/img/readme/mermaid-one-interval.png",
     "docs/img/readme/mermaid-how-the-pieces-fit-dark.png",
     "docs/img/readme/mermaid-setup-flow-dark.png",
-    "docs/img/readme/mermaid-one-interval-dark.png",
     "docs/img/readme/how-it-works-dark.png",
     "dev/programme/rosters/wave-r10-groups.json",
     # R10-ARCH-DOCS-WIRING: the card-figure arm opens the page-figure record and
diff --git a/tests/closures.json b/tests/closures.json
index b27654b074..d464099833 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -1883,8 +1883,6 @@
    "docs/img/readme/how-it-works.png",
    "docs/img/readme/mermaid-how-the-pieces-fit-dark.png",
    "docs/img/readme/mermaid-how-the-pieces-fit.png",
-   "docs/img/readme/mermaid-one-interval-dark.png",
-   "docs/img/readme/mermaid-one-interval.png",
    "docs/img/readme/mermaid-setup-flow-dark.png",
    "docs/img/readme/mermaid-setup-flow.png",
    "docs/img/readme/mermaid_figures.json",
@@ -2681,6 +2679,7 @@
    "tools/audit/seat/state_docs.py",
    "tools/audit/seat/tmp_paths.py",
    "tools/audit/seat/topic_grammar.py",
+   "tools/audit/seat/verify_eight.py",
    "tools/audit/text_ledger.py",
    "tools/ci/alert_list.py",
    "tools/ci/codescan_wait.py",
@@ -6110,7 +6109,6 @@
    "tools/audit/seat/topic_grammar.py",
    "tools/audit/seat/unread.py",
    "tools/audit/seat/verdict_audit.py",
-   "tools/audit/seat/verify_eight.py",
    "tools/policy/budget_raise_gate.py",
    "tools/policy/figure_lint.mjs",
    "tools/policy/fixtures/policy-rot/prepr/raise/bare-payments.md",
@@ -6148,6 +6146,7 @@
    "dev/audit/harnesses/classify_busy_domain.py",
    "dev/audit/harnesses/climate_native_alias_realcore.py",
    "dev/audit/harnesses/closing_keyword_ownership.py",
+   "dev/audit/harnesses/coil_wood_pairing.py",
    "dev/audit/harnesses/cop_dither_fabric.py",
    "dev/audit/harnesses/cop_duty_floor.py",
    "dev/audit/harnesses/cop_scale_probe_sweep.py",
@@ -6493,6 +6492,13 @@
    "dev/audit/harnesses/r11_recut_dhw_step0_residual.py",
    "dev/audit/harnesses/r11_relay_3358_skip.py",
    "dev/audit/harnesses/r11_seam_config_silent_prefill.py",
+   "dev/audit/harnesses/r11_seam_docs/carry1_valve_target.py",
+   "dev/audit/harnesses/r11_seam_docs/comment_texts.py",
+   "dev/audit/harnesses/r11_seam_docs/contributing_table.py",
+   "dev/audit/harnesses/r11_seam_docs/d5s1_texts.py",
+   "dev/audit/harnesses/r11_seam_docs/mutants.py",
+   "dev/audit/harnesses/r11_seam_docs/png_content.py",
+   "dev/audit/harnesses/r11_seam_docs/ports.py",
    "dev/audit/harnesses/r11_selftest_static_edge.py",
    "dev/audit/harnesses/r11_shared_files_p2_mutants.sh",
    "dev/audit/harnesses/r11_slot_floor_null.mjs",
@@ -7850,7 +7856,7 @@
   },
   "tests/boost_duration.py": {
    "rc": 0,
-   "seconds": 2.0
+   "seconds": 0.7
   },
   "tests/card.mjs": {
    "rc": 0,
@@ -7870,7 +7876,7 @@
   },
   "tests/debug_collect.py": {
    "rc": 0,
-   "seconds": 3.2
+   "seconds": 1.4
   },
   "tests/deployment_shape.py": {
    "rc": 0,
@@ -7889,7 +7895,7 @@
    "seconds": 67.5
   },
   "tests/entities.py": {
-   "rc": 1,
+   "rc": 0,
    "seconds": 2481.5
   },
   "tests/env_drift.py": {
@@ -7906,7 +7912,7 @@
   },
   "tests/features_cycle.py": {
    "rc": 0,
-   "seconds": 1.5
+   "seconds": 0.7
   },
   "tests/features_inputs.py": {
    "rc": 0,
@@ -7914,7 +7920,7 @@
   },
   "tests/features_model.py": {
    "rc": 0,
-   "seconds": 2.9
+   "seconds": 6.9
   },
   "tests/features_plan.py": {
    "rc": 0,
@@ -7934,7 +7940,7 @@
   },
   "tests/golden.py": {
    "rc": 0,
-   "seconds": 1.1
+   "seconds": 0.5
   },
   "tests/guard_pins.py": {
    "rc": 0,
@@ -7946,7 +7952,7 @@
   },
   "tests/harness_headers.py": {
    "rc": 0,
-   "seconds": 444.8
+   "seconds": 178.1
   },
   "tests/layout.py": {
    "rc": 0,
@@ -7970,7 +7976,7 @@
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 0.8
+   "seconds": 1.1
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -7978,7 +7984,7 @@
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 1843.7
+   "seconds": 771.1
   },
   "tests/structure.py": {
    "rc": 0,
@@ -7986,7 +7992,7 @@
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 30.1
+   "seconds": 0.3
   },
   "tests/validate.py": {
    "rc": 0,
diff --git a/tests/doc_claims.py b/tests/doc_claims.py
index 3be79d053e..c736f9e0cf 100644
--- a/tests/doc_claims.py
+++ b/tests/doc_claims.py
@@ -2871,6 +2871,17 @@ def site_findings(src: str | None, root: pathlib.Path = ROOT,
     return errs, st
 
 
+def setup_flow_homes(corpus: dict[str, str]) -> list[str]:
+    """Every corpus document holding a setup-flow diagram (a mermaid flowchart naming Quick setup), once per block."""
+    return sorted(doc for doc, text in corpus.items()
+                  for block in re.findall(r"```mermaid\n(flowchart TD\n.*?)```", text, re.S) if "Quick setup" in block)
+
+
+def setup_flow_home_is_readme(corpus: dict[str, str]) -> bool:
+    """The R9-WEB-4 rule: the setup flow is drawn exactly once, in README.md."""
+    return setup_flow_homes(corpus) == ["README.md"]
+
+
 def check_product_page() -> None:
     R.section("product page pinned to the reader documents (R9-WEB-1)")
     built = docs_build()
@@ -2903,17 +2914,13 @@ def check_product_page() -> None:
     planted = page.replace("The heat-loss scale", "The heat-loss scale \u2026 the heat-loss scale", 1)
     R.check("an ellipsis planted in a claim is refused (null control)",
             planted != page and any(k == "ellipsis" for k, _ in site_findings(planted, pages=built["pages"])[0]))
-    # One setup flow, three documents: the diagram is the same text in each, so
-    # the three cannot drift into three different flows again (R9-WEB-4).
-    flows = {}
-    for doc in ("README.md", "docs/configuration.md", "docs/setup.md"):
-        text = (ROOT / doc).read_text()
-        blocks = [b for b in re.findall(r"```mermaid\n(flowchart TD\n.*?)```", text, re.S) if "Quick setup" in b]
-        flows[doc] = blocks
-    R.check("each of README, configuration.md and setup.md carries exactly one setup-flow diagram (anchor)",
-            all(len(v) == 1 for v in flows.values()), str({k: len(v) for k, v in flows.items()}))
-    R.check("the three setup-flow diagrams are identical",
-            len({v[0] for v in flows.values() if v}) == 1)
+    # One setup flow, one home: the diagram is drawn once, in README's Quick start, and configuration.md and
+    # setup.md link to it, so no copy can drift into a different flow (R9-WEB-4, D5-s2-01).
+    R.check("exactly one setup-flow diagram in the corpus, in README.md", setup_flow_home_is_readme(CORPUS),
+            repr(setup_flow_homes(CORPUS)))
+    planted = {**CORPUS, "setup.md": CORPUS["setup.md"] + "\n```mermaid\nflowchart TD\n    M[Quick setup]\n```\n"}
+    R.check("null control: a copy planted in docs/setup.md is a second home, refused",
+            setup_flow_homes(planted) == ["README.md", "setup.md"] and not setup_flow_home_is_readme(planted))
 
 
 # ---------------------------------------------------------------------------
@@ -4446,7 +4453,7 @@ def check_readme_marketplace() -> None:
     planted("the figure deleted", picture.sub("", README, count=1), "directly above")
     planted("a light-only figure (no dark <source>)", re.sub(r"<picture>\n<source [^\n]*mermaid-setup-flow-dark\.png\">\n(<img [^\n]*\n)</picture>", r"\1", README, count=1),
             "directly above")
-    planted("a dark <source> pointing at the light PNG", README.replace("mermaid-one-interval-dark.png", "mermaid-one-interval.png", 1), "directly above")
+    planted("a dark <source> pointing at the light PNG", README.replace("mermaid-setup-flow-dark.png", "mermaid-setup-flow.png", 1), "directly above")
     planted("the how-it-works figure light-only (no dark <source>)",
             re.sub(r"<source [^\n]*how-it-works-dark\.png\">\n", "", README, count=1), "how-it-works.png with the dark source")
     planted("the how-it-works dark PNG missing", README, "how-it-works-dark.png is not a tracked file",
@@ -5692,6 +5699,197 @@ def check_comment_length() -> None:
         R.check(name, passed, detail)
 
 
+# ---------------------------------------------------------------------------
+# Mechanism-prose numbers against production (I5, D5-s2-08; R11-SEAM-docs)
+# ---------------------------------------------------------------------------
+#
+# Each pair is (document, regex with one number group, production reference, what). The document's number is read
+# from its text and the production one from the live object, so an edit on either side moves the pair. Ported from
+# dev/audit/rounds/round11/D5/s2/defaults.py to the names the tree now holds. A reference is `params:<field>` (a fresh
+# ThermalParameters), `age:<slot>` (const.INPUT_MAX_AGE_MINUTES), `const:<NAME>`, or `<kind>:<module>.<NAME>` where kind
+# converts the value: mod as is, td a timedelta in minutes, pct a share in percent, s2m seconds in minutes.
+_WORD_NUMBERS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "eight": 8, "ten": 10}
+MECHANISM_DEFAULTS: tuple[tuple[str, str, str, str], ...] = (
+    ("README.md", r"Anti-legionella is on by default at 60 °C every (\d+) days", "params:dhw_legionella_interval_days", "legionella interval"),
+    ("docs/how-it-works.md", r"is enabled by default: every (\d+) days the tank is heated", "params:dhw_legionella_interval_days", "legionella interval"),
+    ("docs/configuration.md", r"\| Anti-legionella interval \| (\d+) days \| 1–30 \| As on \[Hot water\]", "params:dhw_legionella_interval_days", "legionella interval (setup)"),
+    ("docs/configuration.md", r"\| Anti-legionella interval \| (\d+) days \| 1–30 \| Placed in the cheapest hour before each deadline\. \|\n\n### Savings", "params:dhw_legionella_interval_days", "legionella interval (options)"),
+    ("README.md", r"Anti-legionella is on by default at (\d+) °C", "params:dhw_legionella_temp", "legionella temperature"),
+    ("docs/how-it-works.md", r"the tank is heated to (\d+) °C, scheduled at", "params:dhw_legionella_temp", "legionella temperature"),
+    ("docs/how-it-works.md", r"\*\*Wind\*\* \(default ([\d.]+),", "params:wind_sensitivity", "wind sensitivity"),
+    ("docs/how-it-works.md", r"\*\*Rain\*\* \(default ([\d.]+),", "params:rain_heat_loss_multiplier", "rain multiplier"),
+    ("docs/how-it-works.md", r"minimum\n  temperature \(default (\d+) °C\)", "params:dhw_min_temp", "DHW minimum"),
+    ("docs/how-it-works.md", r"\(default ([\d.]+) °C/h\) and converted", "params:dhw_cooling_rate", "tank cooling rate"),
+    ("docs/how-it-works.md", r"The default inlet reference is ([\d.]+) °C", "params:dhw_inlet_temp", "inlet"),
+    ("docs/how-it-works.md", r"Defaults, for orientation: upper mass (\d+) kWh/°C", "params:upper_floor_thermal_mass", "upper mass"),
+    ("docs/how-it-works.md", r"lower (\d+) kWh/°C, upper loss", "params:lower_floor_thermal_mass", "lower mass"),
+    ("docs/how-it-works.md", r"upper loss\n([\d.]+) kW/°C", "params:upper_floor_heat_loss", "upper loss"),
+    ("docs/how-it-works.md", r"lower ([\d.]+) kW/°C, inter-zone", "params:lower_floor_heat_loss", "lower loss"),
+    ("docs/how-it-works.md", r"inter-zone transfer ([\d.]+) kW/°C", "params:inter_zone_transfer", "inter-zone"),
+    ("docs/how-it-works.md", r"radiator share\n([\d.]+), buffer", "params:radiator_power_fraction", "radiator share"),
+    ("docs/how-it-works.md", r"buffer tank (\d+) L\. Single-zone", "params:buffer_tank_volume", "buffer volume"),
+    ("docs/how-it-works.md", r"Single-zone defaults are a (\d+) kWh/°C house", "params:room_thermal_mass", "house mass"),
+    ("docs/how-it-works.md", r"house at\n([\d.]+) kW/°C", "params:heat_loss_coefficient", "house loss"),
+    ("docs/how-it-works.md", r"Defaults: (\d+) m² glazing", "params:window_area", "glazing"),
+    ("docs/how-it-works.md", r"\((\w+) hours for the indoor, tank, floor-return and\nlower-floor", "hours:age:indoor_temp_entity", "indoor max age"),
+    ("docs/how-it-works.md", r"\((\w+) hours for the indoor, tank, floor-return and\nlower-floor", "hours:age:dhw_temp_entity", "tank max age"),
+    ("docs/how-it-works.md", r"\((\w+) hours for the indoor, tank, floor-return and\nlower-floor", "hours:age:floor_return_temp_entity", "floor-return max age"),
+    ("docs/how-it-works.md", r"\((\w+) hours for the indoor, tank, floor-return and\nlower-floor", "hours:age:lower_floor_temp_entity", "lower-floor max age"),
+    ("docs/how-it-works.md", r"through a calm night; (\d+) minutes for outdoor", "age:outdoor_temp_entity", "outdoor max age"),
+    ("docs/how-it-works.md", r"(\d+) for a power meter that polls", "age:heat_pump_power_entity", "power meter max age"),
+    ("docs/how-it-works.md", r"(\d+)\nfor the valve outlet and the wood tank", "age:valve_outlet_temp_entity", "valve outlet max age"),
+    ("docs/how-it-works.md", r"(\d+)\nfor the valve outlet and the wood tank", "age:wood_tank_top_entity", "wood tank max age"),
+    ("docs/how-it-works.md", r"bounded to \[([\d.]+), [\d.]+\] so a mis-scaled", "const:COP_SCALE_MIN", "cop_scale min"),
+    ("docs/how-it-works.md", r"bounded to \[[\d.]+, ([\d.]+)\] so a mis-scaled", "const:COP_SCALE_MAX", "cop_scale max"),
+    ("docs/how-it-works.md", r"A gap of more than (\d+)\nminutes", "const:OUTAGE_GAP_MINUTES", "outage gap"),
+    ("docs/how-it-works.md", r"hot water queues (\d+) minutes behind", "const:OUTAGE_DHW_DELAY_MINUTES", "outage DHW delay"),
+    ("docs/how-it-works.md", r"held only at its away minimum \((\d+) °C", "const:DEFAULT_AWAY_DHW_MIN_TEMP", "away DHW minimum"),
+    ("docs/how-it-works.md", r"against a \*\*(\d+) °C\nmixed-use reference\*\*", "const:DHW_MIXED_USE_TEMP", "mixed-use reference"),
+    ("docs/how-it-works.md", r"held the\n  disinfection temperature for (\d+) minutes", "const:DHW_LEGIONELLA_HOLD_MINUTES", "disinfection hold"),
+    ("docs/how-it-works.md", r"no sooner than a configurable minimum, default (\d+) days", "const:DEFAULT_DHW_LEGIONELLA_MIN_INTERVAL_DAYS", "elastic legionella minimum"),
+    ("docs/how-it-works.md", r"Every optimization interval \((\d+) minutes by default\)", "const:DEFAULT_OPTIMIZATION_INTERVAL", "optimization interval"),
+    ("docs/how-it-works.md", r"`comfort_weight`\n\(default (\d+)\)", "const:DEFAULT_COMFORT_WEIGHT", "comfort weight"),
+    ("docs/configuration.md", r"At full power it is (\d+) °C \(the `flow_heat_c`", "mod:pump_arbiter.FLOW_HEAT_C", "pump duty flow ceiling"),
+    ("docs/configuration.md", r"or toward (\d+) °C when no return\s+sensor is configured", "mod:pump_arbiter.FLOW_HOLD_C", "pump duty no-return floor"),
+    ("docs/configuration.md", r"The space gate is the entity's minimum, never\s+below (\d+) °C", "mod:pump_arbiter.FLOW_GATE_C", "pump duty space gate"),
+    ("docs/configuration.md", r"The hold value, for when the plan is not in charge, is (\d+) °C", "mod:pump_arbiter.FLOW_HOLD_C", "pump duty hold"),
+    ("docs/configuration.md", r"are written (\d+) K lower \(the rated", "mod:pump_arbiter.RETURN_SUPPLY_OFFSET_K", "return spread"),
+    ("docs/configuration.md", r"The lift at the lowest level is (\d+) K over the inlet", "const:DEFAULT_FLOW_MIN_LIFT_K", "flow lift"),
+    ("docs/configuration.md", r"value for the first (\d+) minutes of a run", "td:pump_arbiter.FEEDBACK_START_HOLD", "feedback start hold"),
+    ("docs/configuration.md", r"nudges the heating value ([\d.]+) K per minute", "mod:pump_arbiter.FEEDBACK_RATE_K_PER_MIN", "feedback rate"),
+    ("docs/configuration.md", r"averaged over (\d+) minutes", "td:pump_arbiter.FEEDBACK_WINDOW", "feedback window"),
+    ("docs/configuration.md", r"within (\d+) % of the planned level", "pct:pump_arbiter.FEEDBACK_DEADBAND_SHARE", "feedback deadband"),
+    ("docs/configuration.md", r"It goes no lower than ([\d.]+) K below the inlet", "mod:pump_arbiter.FEEDBACK_DOWN_K", "feedback floor"),
+    ("docs/configuration.md", r"minimum \(never below (\d+) °C\) on hot-water-only steps", "mod:pump_arbiter.FLOW_GATE_C", "GCHV space gate"),
+    ("docs/configuration.md", r"to its minimum \(never below (\d+) °C\)\s+on space-only steps", "mod:pump_arbiter.DHW_GATE_C", "GCHV DHW gate"),
+    ("docs/configuration.md", r"a stop within (\d+) minutes of a counted switch", "s2m:duty_switch.STOP_WINDOW_S", "duty switch stop window"),
+    ("docs/configuration.md", r"weighted (\d+) or more switches", "mod:duty_switch.N_ON", "duty switch count"),
+    ("docs/configuration.md", r"\(a switch weighs half after (\d+) days\)", "mod:duty_switch.HALF_LIFE_DAYS", "duty switch half-life"),
+    ("docs/configuration.md", r"A hot-water-only stretch lasts at most (\d+) minutes", "mod:pump_arbiter.LEASE_MINUTES", "rail"),
+    ("docs/configuration.md", r"\((\d+) below\s+-10 °C outdoors\)", "mod:pump_arbiter.COLD_LEASE_MINUTES", "cold rail"),
+    ("docs/configuration.md", r"A boost\s+lasts the length chosen for it \((\w+) hours from the switch", "mod:boost.BOOST_HOURS", "boost duration"),
+    ("docs/configuration.md", r"Readings in the first\s+(\d+) seconds after a write are not counted", "mod:pump_arbiter.ECHO_GRACE_S", "hold echo grace"),
+    ("docs/configuration.md", r"the value is sent\s+again every (\d+) minutes", "mod:pump_arbiter.RETRY_MINUTES", "retry"),
+    ("docs/configuration.md", r"\(a rise of ([\d.]+) °C over the step counts as hot water\)", "mod:duty_ledger.TANK_RISE_C", "ledger tank rise"),
+)
+
+
+def mechanism_default_value(ref: str) -> float:
+    """The production number a MECHANISM_DEFAULTS reference names, in the unit the prose states it in."""
+    from heatpump_optimizer import const, thermal_model
+
+    kind, _, rest = ref.partition(":")
+    if kind == "hours":
+        return mechanism_default_value(rest) / 60.0
+    if kind == "params":
+        return float(getattr(thermal_model.ThermalParameters(), rest))
+    if kind == "age":
+        return float(const.INPUT_MAX_AGE_MINUTES[rest])
+    if kind == "const":
+        return float(getattr(const, rest))
+    module, name = rest.rsplit(".", 1)
+    value = getattr(importlib.import_module("heatpump_optimizer." + module), name)
+    return {"td": lambda v: v.total_seconds() / 60.0, "pct": lambda v: float(v) * 100.0,
+            "s2m": lambda v: float(v) / 60.0}.get(kind, float)(value)
+
+
+def mechanism_default_findings(corpus: dict[str, str]) -> tuple[int, list[str]]:
+    """(pairs read, `doc:line what: doc X vs code Y` per mismatch, `doc what: unmatched` per pair the text lost)."""
+    read, bad = 0, []
+    for doc, pattern, ref, what in MECHANISM_DEFAULTS:
+        m = re.search(pattern, corpus[doc])
+        if not m:
+            bad.append(f"{doc} {what}: unmatched")
+            continue
+        read += 1
+        stated = float(_WORD_NUMBERS.get(m.group(1), m.group(1)))
+        have = mechanism_default_value(ref)
+        if abs(stated - have) > 1e-9:
+            bad.append(f"{doc}:{corpus[doc].count(chr(10), 0, m.start()) + 1} {what}: doc {stated:g} vs code {have:g}")
+    return read, bad
+
+
+def check_mechanism_defaults() -> None:
+    R.section("every mechanism number the prose states is the one production holds (I5, D5-s2-08)")
+    corpus = {"README.md": README, **{"docs/" + k: v for k, v in DOCS.items()}}
+    read, bad = mechanism_default_findings(corpus)
+    R.check(f"each of the {len(MECHANISM_DEFAULTS)} pairs is read from the text and states the production value",
+            not bad, f"{read} read; " + "; ".join(bad[:4]))
+    hiw = corpus["docs/how-it-works.md"]
+    for what, new, mark in (("planted back to one hour are four mismatches", "(one hours for the indoor", "doc 1 vs code 6"),
+                            ("reworded are four unmatched pairs, not four skipped ones", "(six hourly for the indoor", "unmatched")):
+        planted = {**corpus, "docs/how-it-works.md": hiw.replace("(six hours for the indoor", new, 1)}
+        lost = mechanism_default_findings(planted)[1]
+        R.check(f"null control: the four report-on-change probe ages {what}",
+                sum("max age" in b and mark in b for b in lost) == 4, "; ".join(lost[:4]))
+
+
+# ---------------------------------------------------------------------------
+# One home per fact (I5, D5-s2-01, D5-s2-02; R11-SEAM-docs)
+# ---------------------------------------------------------------------------
+#
+# The corpus is README.md and docs/*.md. No paragraph or table row of 12 words or more stands in two places. No
+# fenced block of five lines or more shares 60 % of its lines with a block in another document. Every document but
+# README is linked from another one, bar a MOVED_PAGES stub. The rules are dev/audit/rounds/round11/D5/s2/structure.py's.
+from text_ledger import BLOCK_START as _BLOCK_START, WORDS as _WORDS  # noqa: E402  one grammar, one home
+
+
+def one_home_findings(corpus: dict[str, str]) -> list[str]:
+    """`dup_paragraph`, `dup_fence` and `orphan_doc` findings over `corpus` ({path: text})."""
+    seen: dict[str, list[str]] = {}
+    fences: list[tuple[str, int, set[str]]] = []
+    inbound: dict[str, set[str]] = {doc: set() for doc in corpus}
+    for doc, text in corpus.items():
+        block, fence, fence_lines, fence_at = [], False, [], 0
+        for n, line in enumerate(text.splitlines() + [""], 1):
+            if line.strip().startswith("```"):
+                if fence and len(fence_lines) >= 5:
+                    fences.append((doc, fence_at, set(fence_lines)))
+                fence, fence_lines, fence_at = not fence, [], n
+                continue
+            if fence:
+                if line.strip():
+                    fence_lines.append(" ".join(line.split()))
+                continue
+            if (not line.strip() or _BLOCK_START.match(line)) and block:
+                para = " ".join(" ".join(t for _, t in block).split())
+                if len(_WORDS.findall(para)) >= 12:
+                    seen.setdefault(para, []).append(f"{doc}:{block[0][0]}")
+                block = []
+            if line.strip():
+                block.append((n, line))
+        for target in re.findall(r"\]\(([^)#\s]+\.md)(?:#[^)\s]*)?\)", text):
+            path = os.path.normpath(os.path.join(os.path.dirname(doc), target))
+            if path in inbound and path != doc:
+                inbound[path].add(doc)
+    out = [f"dup_paragraph: {' '.join(locs)}" for locs in seen.values() if len(locs) > 1]
+    for i, (d1, l1, a) in enumerate(fences):
+        out += [f"dup_fence: {d1}:{l1} ~ {d2}:{l2}" for d2, l2, b in fences[i + 1:]
+                if d1 != d2 and len(a & b) / min(len(a), len(b)) >= 0.6]
+    out += [f"orphan_doc: {doc}" for doc, links in inbound.items()
+            if doc != "README.md" and doc not in MOVED_PAGES and not links]
+    return out
+
+
+def check_one_home() -> None:
+    R.section("each reader fact has one home: no repeated paragraph or diagram, no unlinked document (I5, D5-s2-01)")
+    corpus = {"README.md": README, **{"docs/" + k: v for k, v in DOCS.items()}}
+    R.check("the corpus is README.md and every docs/*.md (anchor)",
+            sorted(corpus) == ["README.md"] + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "docs").glob("*.md")))
+    found = one_home_findings(corpus)
+    R.check("no paragraph, fenced block or document breaks the one-home rule", not found, "; ".join(found[:4]))
+    para = next(p for p in corpus["docs/setup.md"].split("\n\n") if len(p.split()) >= 30 and not p.startswith(("#", "|", "`")))
+    fence = re.search(r"```mermaid\n.*?```\n", corpus["docs/how-it-works.md"], re.S).group(0)
+    for what, planted, kind in (
+            ("a setup.md paragraph repeated in README", {**corpus, "README.md": README + "\n" + para + "\n"}, "dup_paragraph"),
+            ("how-it-works.md's sequence diagram copied into README", {**corpus, "README.md": README + "\n" + fence}, "dup_fence"),
+            ("CONTRIBUTING.md's one inbound link removed",
+             {**corpus, "docs/architecture.md": corpus["docs/architecture.md"].replace("(CONTRIBUTING.md)", "(how-it-works.md)")},
+             "orphan_doc")):
+        R.check(f"null control: {what} is a {kind} finding",
+                any(f.startswith(kind) for f in one_home_findings(planted)), kind)
+
+
 # ---------------------------------------------------------------------------
 # Arm -- the supported-installs table is the code's own gates (R11-DOCS-SUPPORTED-INSTALLS)
 # ---------------------------------------------------------------------------
@@ -5884,6 +6082,10 @@ def main() -> int:
     check_ha_free_imports()
     check_comment_length()
     check_prefill_fault_hold()
+    check_mechanism_defaults()
+    check_one_home()
+
+
     check_supported_installs()
     return R.close("checks")
 
diff --git a/tests/entities.py b/tests/entities.py
index fe784a181f..52b2ae6cb5 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -746,9 +746,16 @@ R.check(
     f"_OPTION_PAGES has {len(config_flow._OPTION_PAGES)}, "
     f"strings name {len(_page_labels)}",
 )
-_missing_labels = [label for label in _page_labels if label not in readme]
-R.check(
-    "the README names every options page by its real menu label",
+# The page-by-page table has one home, docs/configuration.md's "Changing
+# settings later" section, which the README links (R11-SEAM-docs, one home
+# per fact); the labels are read there, table rows only.
+_cfg_text = Path("docs/configuration.md").read_text()
+_cfg_later = _cfg_text.split("\n## Changing settings later", 1)[-1].split("\n## ", 1)[0]
+_cfg_rows = {_row.split("|")[1].strip() for _row in _cfg_later.splitlines() if _row.startswith("| ")}
+_missing_labels = [label for label in _page_labels if label not in _cfg_rows]
+R.check(
+    "the README links the options-page table, and it names every options page by its real menu label",
+    "./docs/configuration.md#changing-settings-later" in readme and
     not _missing_labels,
     ", ".join(_missing_labels[:8]),
 )
@@ -4238,7 +4245,13 @@ def _p2_registry(sources):
                  lambda n: getattr(n.func, "id", getattr(n.func, "attr", None))
                  == "normalize_power_kw"),
              owners=["inputs.py::state_power_kw", "inputs.py::InputReader.read_power_kw"],
-             dispositions={}),
+             dispositions={
+                 "external_heat.py::reading_of":
+                     "the external-heat slot's reading, already read, finite and "
+                     "staleness-gated by InputReader.read, converted by its own unit "
+                     "only to test the 100 W on threshold (#4001); a slot that may "
+                     "hold a temperature cannot go through read_power_kw",
+             }),
         # D8-s1-01 (R10-ARCH-SHAPES): the draw above which a channel counts as
         # heating is thermal_model.CHANNEL_ACTIVE_KW, and whether a channel heats
         # at a step is channel_heating_steps (its own draw above the line, on
diff --git a/tests/features.py b/tests/features.py
index fb94a739b9..a1a2376f87 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -17633,132 +17633,6 @@ R.check(
     "refused heat stays on _step_dhw_refused for the step that booked it",
 )
 
-# The wood temperatures the DHW planner prices the coil at must be the ones the
-# published plan's coil reads. The planner re-derived the coil's drain step by
-# step beside the physics that already couples it (RCA coil-drain): it credited
-# later steps at a tank the coil had not cooled (+2.1 K on this fixture), then a
-# drain carried forward open-loop over-cooled it (-3.5 K), because a colder
-# tank also gives the buffer less. Read against the plan, not re-derived. The
-# read is mid-step -- after the space update, before the coil's drain -- so it
-# is compared against what the physics reads, not against the published
-# trajectory's step-start wood[i], which this check once took and so passed a
-# 0.67 K over-credit that breached the DHW floor at a low cop_scale.
-import heatpump_optimizer.optimizer as _wf_mod  # noqa: E402
-from heatpump_optimizer.thermal_model import ThermalModel as _WfModel  # noqa: E402
-import heatpump_optimizer.thermal_model as _wf_tm  # noqa: E402
-from golden import make as _wf_mk, START as _WF_START, SCENARIOS as _WF_SC  # noqa: E402
-
-_wf_real = DhwPlanner._dhw_coil_wood_forecast
-_wf_real_sim = _WfModel.simulate_trajectory_with_dhw
-_wf_seen: list = []
-_wf_reads: list = []
-
-
-def _wf_spy(self, h, space_power=None, dhw_power=None):
-    out = _wf_real(self, h, space_power, dhw_power)
-    _wf_seen.append((space_power is not None, out))
-    return out
-
-
-def _wf_sim_spy(self, *a, **k):
-    if k.get("coil_wood_read") is None:
-        n = len(k["space_power_schedule"] if "space_power_schedule" in k else a[1])
-        k["coil_wood_read"] = np.full(n, np.nan)
-    _wf_applied.clear()
-    out = _wf_real_sim(self, *a, **k)
-    _wf_reads.append(
-        (np.array(out[4], dtype=float), k["coil_wood_read"], list(_wf_applied))
-    )
-    return out
-
-
-# The draw the physics' coil leaves the tank to cover, per step, spied where the
-# physics calls it -- not re-read through coil_wood_read, the channel the check
-# above verifies, so a read taken at the wrong instant cannot agree with itself.
-_wf_real_red = _wf_tm.dhw_coil_draw_reduction
-_wf_real_pd = DhwPlanner._dhw_planner_draws
-_wf_real_build = DhwPlanner._build_dhw_requirements
-_wf_applied: list = []
-_wf_credited: list = []
-_wf_builds: list = []
-
-
-def _wf_red_spy(*a, **k):
-    out = _wf_real_red(*a, **k)
-    _wf_applied.append(out[0])
-    return out
-
-
-def _wf_pd_spy(self, raw, wood):
-    out = _wf_real_pd(self, raw, wood)
-    _wf_credited.append(np.array(out, dtype=float, copy=True))
-    return out
-
-
-def _wf_build_spy(self, *a, **k):
-    out = _wf_real_build(self, *a, **k)
-    _wf_builds.append((np.asarray(out[0].schedule, dtype=float), _wf_credited[-1]))
-    return out
-
-
-_wf_b = _wf_mk(**_WF_SC["wood_coil"])
-_wf_ext = np.zeros(len(_wf_b["prices"]))
-_wf_ext[:96] = 8.0 * (1.0 - np.arange(min(96, _wf_ext.size)) / 96.0)
-DhwPlanner._dhw_coil_wood_forecast = _wf_spy
-_WfModel.simulate_trajectory_with_dhw = _wf_sim_spy
-_wf_tm.dhw_coil_draw_reduction = _wf_red_spy
-DhwPlanner._dhw_planner_draws = _wf_pd_spy
-DhwPlanner._build_dhw_requirements = _wf_build_spy
-try:
-    _wf_res = _wf_b["optimizer"].optimize(inputs=solve_inputs(
-        initial_state=_wf_b["state"],
-        prices=_wf_b["prices"],
-        outdoor_temps=_wf_b["outdoor"],
-        wind_speeds=_wf_b["wind"],
-        precipitation=_wf_b["rain"],
-        solar_radiation=_wf_b["solar"],
-        start_time=_WF_START,
-        external_heat_kw=_wf_ext,
-    ))
-finally:
-    DhwPlanner._dhw_coil_wood_forecast = _wf_real
-    _WfModel.simulate_trajectory_with_dhw = _wf_real_sim
-    _wf_tm.dhw_coil_draw_reduction = _wf_real_red
-    DhwPlanner._dhw_planner_draws = _wf_real_pd
-    DhwPlanner._build_dhw_requirements = _wf_real_build
-_wf_priced = [np.asarray(f, dtype=float) for s, f in _wf_seen if s and f is not None]
-_wf_dhw = np.asarray(_wf_res.dhw_temp_trajectory, dtype=float)
-_wf_pubrun = [
-    (r, ap) for d, r, ap in _wf_reads
-    if d.shape == _wf_dhw.shape and np.array_equal(d, _wf_dhw)
-]
-_wf_pub = [r for r, _ in _wf_pubrun]
-_wf_m = min(len(_wf_priced[-1]), _wf_pub[-1].size) if _wf_priced and _wf_pub else 0
-_wf_gap = (
-    float(np.max(np.abs(_wf_priced[-1][:_wf_m] - _wf_pub[-1][:_wf_m])))
-    if _wf_m else float("nan")
-)
-R.check(
-    "the wood temps the DHW planner prices the coil at are the published plan's",
-    _wf_m > 1 and _wf_gap <= 0.05,
-    f"max |priced - published coil read| {_wf_gap:.4f} K over {_wf_m} steps "
-    f"({len(_wf_priced)} solved-space forecasts; none means the check ran on nothing)",
-)
-_wf_sched = np.asarray(_wf_res.dhw_power_schedule, dtype=float)
-_wf_cred = [c for sch, c in _wf_builds if sch.shape == _wf_sched.shape and np.array_equal(sch, _wf_sched)]
-_wf_app = np.asarray(_wf_pubrun[-1][1] if _wf_pubrun else [], dtype=float)
-_wf_dm = min(len(_wf_cred[-1]), _wf_app.size) if _wf_cred else 0
-_wf_dgap = (
-    float(np.max(np.abs(_wf_cred[-1][:_wf_dm] - _wf_app[:_wf_dm])))
-    if _wf_dm else float("nan")
-)
-R.check(
-    "and the draws it credits are the draws the published plan's coil applies, step by step",
-    _wf_dm > 1 and _wf_app.size == _wf_sched.size and _wf_dgap <= 2e-4,
-    f"max |credited - applied| {_wf_dgap:.6f} kW over {_wf_dm} steps "
-    f"({len(_wf_cred)} matching builds, {_wf_app.size} coil calls)",
-)
-
 # #400: the planner must credit the coil, not only the reporting simulation.
 # optimize() is the witness — a re-implemented reduction would pin nothing.
 from golden import (
@@ -19474,10 +19348,10 @@ R.check(
     "a wrong-shape 'meta' field is quarantined too",
     "2025-03" not in _bad_meta.months,
 )
-# #1518 (R8-D1-s2-01): structure is not enough. A decimal-comma hand edit
-# ("12,5") in one line's leaf loaded, and every refresh then raised in
-# line(). A month with any leaf that is not a finite number is quarantined
-# whole, as the accuracy, price and wear loaders drop their bad entry.
+# #1518 (R8-D1-s2-01): a decimal-comma hand edit ("12,5") in one leaf loaded,
+# and every refresh then raised in line(). A line or meta mean with a leaf
+# that is no finite number is quarantined alone and the month's others stand
+# (R11-SEAM-store-cells-loaders-P2); a month that is no mapping goes whole.
 for _leaf_name, _bad_leaf in (
     ("decimal comma", "12,5"), ("list", [1.0]), ("NaN", float("nan")), ("bool", True),
 ):
@@ -19495,8 +19369,10 @@ for _leaf_name, _bad_leaf in (
         }
     )
     R.check(
-        f"a {_leaf_name} line or meta leaf quarantines its month, the healthy month survives (#1518)",
-        sorted(_leafy.months) == ["2025-07"]
+        f"a {_leaf_name} leaf quarantines its own line or mean; the rest survives (#1518)",
+        sorted(_leafy.months) == ["2025-05", "2025-06", "2025-07"]
+        and _leafy.months["2025-05"] == {"lines": {}, "meta": {}}
+        and _leafy.months["2025-06"] == {"lines": {"spot": {"kwh": 1.0, "sek": 2.0}}, "meta": {}}
         and _leafy.line("2025-07", "spot") == {"kwh": 3.0, "sek": 4.5},
         f"months kept: {sorted(_leafy.months)}",
     )
@@ -54568,15 +54444,13 @@ _t3_pm_good = _t3_load_price_model(
     {"model": None, "days_seen": ["2026-01-01", 2], "quarter_days_seen": ["2026-01-02"]}
 )
 R.check(
-    "a stored price model restores both seen-sets, coercing each entry to text",
-    _t3_pm_good._price_learner.days_seen == {"2026-01-01", "2"}
+    "a stored price model restores both seen-sets, dropping an entry that is no ISO day",
+    _t3_pm_good._price_learner.days_seen == {"2026-01-01"}
     and _t3_pm_good._price_learner.quarter_days_seen == {"2026-01-02"}
     and _t3_pm_good._t3_escaped is None,
     f"days {sorted(_t3_pm_good._price_learner.days_seen, key=repr)} "
     f"qdays {sorted(_t3_pm_good._price_learner.quarter_days_seen, key=repr)} -- the integer "
-    "2 arrives "
-    "as '2', so a payload written by an older version cannot make the "
-    "membership test in the learner miss and re-fold a day it already has",
+    "2 is no day: as '2' it sorted after every ISO day and evicted a real one",
 )
 _t3_pm_bare = _t3_load_price_model({"model": None})
 _t3_pm_str = _t3_load_price_model({"model": None, "days_seen": "2026-01-01"})
@@ -55103,8 +54977,8 @@ _t3_lg_junk = _t3_load_ledger(
     )
 )
 R.check(
-    "a non-numeric field drops the day book and keeps the rest of the payload",
-    _t3_lg_junk._score_day == {}
+    "a non-numeric field zeroes its own day-book pair; the day and the rest survive",
+    _t3_lg_junk._score_day == dict(_T3_LEDGER_GOOD["score_day"], kwh=0.0, sek=0.0)
     and _t3_lg_junk._operation_score == 77.0
     and _t3_lg_junk._t3_escaped is None,
     f"score_day {_t3_lg_junk._score_day!r} score "
@@ -55121,8 +54995,9 @@ _t3_lg_noday = _t3_load_ledger(
     dict(_T3_LEDGER_GOOD, score_day=dict(_T3_LEDGER_GOOD["score_day"], day=""))
 )
 R.check(
-    "a non-finite number and an unnamed day are both refused, not clipped",
-    _t3_lg_inf._score_day == {} and _t3_lg_noday._score_day == {},
+    "a non-finite number or an unnamed day is refused, not clipped (pair zeroed, streak kept)",
+    _t3_lg_inf._score_day == dict(_T3_LEDGER_GOOD["score_day"], kwh=0.0, sek=0.0)
+    and _t3_lg_noday._score_day == {"free_streak": 0.0},
     f"infinite kwh -> {_t3_lg_inf._score_day!r}, empty day -> "
     f"{_t3_lg_noday._score_day!r} -- `float('inf')` parses, so the finite "
     "test is a separate arm from the parse",
@@ -100833,7 +100708,6 @@ R.check(
 # ``grid`` and ``defaults``). The rule: the default replaces a configured
 # price of zero on a clamped install and nothing else. Nulls: a priced install
 # keeps its price below and above the default, an unclamped one keeps zero.
-import inspect as _hsr_inspect  # noqa: E402
 import re as _hsr_re  # noqa: E402
 
 _hsr_sp = {
diff --git a/tests/features_frozen_budgets.json b/tests/features_frozen_budgets.json
index 0e5aaee0ed..876ae079c6 100644
--- a/tests/features_frozen_budgets.json
+++ b/tests/features_frozen_budgets.json
@@ -1,5 +1,5 @@
 {
- "lines": 106372,
+ "lines": 106244,
  "seam_pins": {},
  "spans": [
   "Input staleness watchdog (item 12)",
diff --git a/tests/features_inputs.py b/tests/features_inputs.py
index acb70e388c..3358fc3d7d 100644
--- a/tests/features_inputs.py
+++ b/tests/features_inputs.py
@@ -1053,4 +1053,98 @@ R.check(
 )
 
 
+R.section("R11-OUTSIDE-HYBRID-SOURCE-P2 part E (#4001, Markus8510): the external-heat slot read by its unit")
+# A boiler power sensor in the slot is a reading, not a flue code. The D12
+# rows: a temperature (degC, degF, padded unit), power (W, kW), energy (kWh),
+# unitless (0/1 and any other number), absent or unavailable.
+from heatpump_optimizer import inputs as _pe_inputs  # noqa: E402
+from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _PeCoord  # noqa: E402
+
+_PE_NOW = datetime(2026, 1, 10, 12, 0, tzinfo=UTC)
+
+
+class _PeHost:
+    _external_heat_override = _PeCoord._external_heat_override
+
+    def __init__(self) -> None:
+        self._external_probe_stale_warned = False
+
+
+def _pe_at(value, unit):
+    states = {} if value is None else {
+        "sensor.boiler": FakeState(value, last_updated=_PE_NOW, unit=unit)}
+    return _PeHost()._external_heat_override(
+        _InReader(FakeHass(states), {"external_heat_entity": "sensor.boiler"}, now=lambda: _PE_NOW))
+
+
+def _pe_read(value, unit):
+    return _InReader(
+        FakeHass({"sensor.boiler": FakeState(value, last_updated=_PE_NOW, unit=unit)}),
+        {"external_heat_entity": "sensor.boiler"}, now=lambda: _PE_NOW,
+    ).read("external_heat_entity")
+
+
+_pe_w = _pe_read("12000", "W")
+_pe_kw = _pe_read("12", "kW")
+R.check(
+    "part E: a W or kW power reading in the external-heat slot is accepted, "
+    "unit carried, not range-gated as a flue temperature (#4001)",
+    _pe_w.ok and _pe_w.value == 12000.0 and _pe_w.unit == "W"
+    and _pe_kw.ok and _pe_kw.unit == "kW",
+    f"W {_pe_w} kW {_pe_kw}",
+)
+R.check(
+    "part E: a temperature reading is still gated at FLUE_RANGE_C, in degC "
+    "and in degF converted (#4001)",
+    _pe_read("1500", "°C").problem == "implausible"
+    and _pe_read("-200", "°F").problem == "implausible"
+    and _pe_read("900", "°C").ok,
+)
+R.check(
+    "part E null control: a unitless reading is gated at FLUE_RANGE_C as "
+    "before (#4001)",
+    _pe_read("1500", None).problem == "implausible"
+    and _pe_read("-127", None).problem == "implausible"
+    and _pe_read("900", None).ok and _pe_read("-70", None).ok
+    and _pe_at("1500", None) is None
+    and _pe_inputs.plausible_c("power_entity", 1e6, "W")
+    and _pe_inputs.InputReading(key="k", entity_id=None).unit is None,
+)
+R.check(
+    "part E: FLUE_RANGE_C's upper end is inside the window, a hair above it "
+    "is not (#4202)",
+    _pe_read(str(_in_const.FLUE_RANGE_C[1]), None).ok
+    and _pe_read(str(_in_const.FLUE_RANGE_C[1] + 0.5), None).problem
+    == "implausible",
+)
+R.check(
+    "part E: a power sensor reads on above 100 W: 12 kW and 12000 W on, "
+    "31 W and 0.031 kW of standby off (#4001)",
+    _pe_at("12", "kW") is True and _pe_at("12000", "W") is True
+    and _pe_at("31", "W") is False and _pe_at("0.031", "kW") is False
+    and _pe_at("0.2", "kW") is True and _pe_at("100", "W") is False
+    and _pe_at("100", " W ") is False and _pe_at("101", " W ") is True,
+)
+R.check(
+    "part E: a unitless 0/1 reads off/on; any other unitless number is a "
+    "flue probe exactly as before (12 off, 45 and 900 on) (#4001)",
+    _pe_at("0", None) is False and _pe_at("1", None) is True
+    and _pe_at("12", None) is False and _pe_at("45", None) is True
+    and _pe_at("900", None) is True and _pe_at("30", None) is False
+    and _pe_at("30.5", None) is True,
+)
+R.check(
+    "part E: a degC flue probe reads as before, a degF one converted once, "
+    "and an energy unit reads nothing (#4001)",
+    _pe_at("45", "°C") is True and _pe_at("20", "°C") is False
+    and _pe_at("113", "°F") is True and _pe_at("68", "°F") is False
+    and _pe_at("30", "°C") is False and _pe_at("31", " °C ") is True
+    and _pe_at("5", "kWh") is None,
+)
+R.check(
+    "part E null control: an absent or unavailable slot reads nothing, as before (#4001)",
+    _pe_at(None, None) is None and _pe_at("unavailable", None) is None,
+)
+
+
 sys.exit(R.close("FEATURE CHECKS (inputs)"))
diff --git a/tests/features_model.py b/tests/features_model.py
index 9b725ec2d0..c4080d5c13 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -1806,6 +1806,259 @@ R.check(
     f"{_dg_rows}",
 )
 
+R.section("The DHW planner prices the coil at the published plan's wood (R11-NIGHTLY-COLD-RANK P1)")
+# The wood temperatures the DHW planner prices the coil at must be the ones the
+# published plan's coil reads, and the draws it credits the ones that coil
+# applies. The planner once re-derived the coil's drain beside the physics
+# (RCA coil-drain: +2.1 K, then -3.5 K on this fixture). A check reading the
+# step-start wood passed a 0.67 K over-credit that breached the DHW floor at a
+# low cop_scale, so the read compared is the physics' own mid-step one.
+#
+# Object identity, never value or recording order, decides which build priced
+# the published schedule. Equal schedules from two arms are distinct objects,
+# and so are an entry's and a replan's in one arm. _wf_pair takes three records.
+# The published walk is the walk whose output `is shipped.walk`. The published
+# build B is the build whose schedule `is` the hot-water input of the
+# _realize_joint call whose output `is shipped.dhw`. The requirement build Q is
+# the build whose requirement `is shipped.kept[1]`, which _lowest_arm restores.
+# The pricing build P is Q when Q's schedule is within production's own
+# adoption tolerance of B's, else B. That tolerance is _co_optimize's
+# `np.allclose(replanned, dhw_power, atol=1e-4)`. A published schedule priced
+# at zero space power is not filtered out: these checks exist to catch it.
+import heatpump_optimizer.optimizer as _wf_mod  # noqa: E402
+import heatpump_optimizer.thermal_model as _wf_tm  # noqa: E402
+from golden import make as _wf_mk, START as _WF_START, SCENARIOS as _WF_SC  # noqa: E402
+from heatpump_optimizer.dhw_planner import DhwPlanner as _WfPlanner  # noqa: E402
+from profiles import solve_inputs  # noqa: E402
+
+_WF_ADOPT_ATOL = 1e-4  # _co_optimize's adoption tolerance, the replan vs the entry schedule
+_WF_WOOD_CAP_K = 0.05
+_WF_DRAW_CAP_KW = 2e-4
+
+
+def _wf_window(calls, start, end):
+    """The credited draws of one build: the one _dhw_planner_draws call made
+    between its start and end, else None (no call, or several)."""
+    inside = calls[start:end]
+    return inside[0] if len(inside) == 1 else None
+
+
+def _wf_one(found, what):
+    """The single member of ``found`` (by identity), or the refusal naming it."""
+    uniq = list({id(x): x for x in found}.values())
+    if len(uniq) != 1:
+        return None, f"{len(uniq)} {what} (ran on nothing / ambiguous)"
+    return uniq[0], None
+
+
+def _wf_pair(builds, joints, walks, shipped):
+    """(P, walk, B, Q, refusal): the build that priced the published plan."""
+    walk, why = _wf_one([w for w in walks if w.out is shipped.walk], "published walks")
+    if why:
+        return None, None, None, None, why
+    dhw_in, why = _wf_one([d for d, out in joints if out[1] is shipped.dhw], "published joint inputs")
+    if why:
+        return None, walk, None, None, why
+    b, why = _wf_one([x for x in builds if x.schedule is dhw_in], "published builds")
+    if why:
+        return None, walk, None, None, why
+    q = [x for x in builds if x.requirement is shipped.kept[1]]
+    q = q[0] if len(q) == 1 else None
+    p = b
+    if (q is not None and np.shape(q.schedule) == np.shape(b.schedule)
+            and np.allclose(q.schedule, b.schedule, atol=_WF_ADOPT_ATOL)):
+        p = q
+    return p, walk, b, q, None
+
+
+def _wf_verdict(builds, joints, walks, shipped, n):
+    """(wood ok, draws ok, detail) of the two checks over one solve's records."""
+    p, walk, b, q, why = _wf_pair(builds, joints, walks, shipped)
+    if why:
+        return False, False, why
+    wood = None if p.wood is None else np.asarray(p.wood, dtype=float)
+    read = np.asarray(walk.read, dtype=float)
+    m = min(wood.size, read.size) if wood is not None else 0
+    gap = float(np.max(np.abs(wood[:m] - read[:m]))) if m else float("nan")
+    applied = np.asarray(walk.applied, dtype=float)
+    cred = None if p.credited is None else np.asarray(p.credited, dtype=float)
+    dm = min(cred.size, applied.size) if cred is not None else 0
+    dgap = float(np.max(np.abs(cred[:dm] - applied[:dm]))) if dm else float("nan")
+    site = f"P={p.site} B={b.site} Q={q.site if q is not None else None}"
+    return (
+        m > 1 and gap <= _WF_WOOD_CAP_K,
+        dm > 1 and applied.size == n and dgap <= _WF_DRAW_CAP_KW,
+        f"max |priced - published coil read| {gap:.4f} K over {m} steps; "
+        f"max |credited - applied| {dgap:.6f} kW over {dm} steps ({applied.size} coil calls); {site}",
+    )
+
+
+# The live solve: the tests/golden.py wood_coil scenario with a fading external
+# heat, every record spied where production makes it.
+_wf_real_sim = _wf_tm.ThermalModel.simulate_trajectory_with_dhw
+_wf_real_red = _wf_tm.dhw_coil_draw_reduction
+_wf_real_pd = _WfPlanner._dhw_planner_draws
+_wf_real_build = _WfPlanner._build_dhw_requirements
+_wf_real_joint = _wf_mod._realize_joint
+_wf_real_lowest = _wf_mod._lowest_arm
+_wf_applied: list = []
+_wf_pd: list = []
+_wf_builds: list = []
+_wf_joints: list = []
+_wf_walks: list = []
+_wf_shipped: list = []
+
+
+def _wf_sim_spy(self, *a, **k):
+    if k.get("coil_wood_read") is None:
+        n = len(k["space_power_schedule"] if "space_power_schedule" in k else a[1])
+        k["coil_wood_read"] = np.full(n, np.nan)
+    _wf_applied.clear()
+    out = _wf_real_sim(self, *a, **k)
+    _wf_walks.append(SimpleNamespace(out=out, read=k["coil_wood_read"], applied=list(_wf_applied)))
+    return out
+
+
+def _wf_red_spy(*a, **k):
+    out = _wf_real_red(*a, **k)
+    _wf_applied.append(out[0])
+    return out
+
+
+def _wf_pd_spy(self, raw, wood):
+    out = _wf_real_pd(self, raw, wood)
+    _wf_pd.append(np.array(out, dtype=float, copy=True))
+    return out
+
+
+def _wf_build_spy(self, *a, **k):
+    start = len(_wf_pd)
+    out = _wf_real_build(self, *a, **k)
+    caller = sys._getframe(2).f_code.co_name  # _dhw_build's caller: the build site
+    _wf_builds.append(SimpleNamespace(
+        schedule=out[0].schedule, requirement=out[1], wood=k.get("wood_temps"),
+        credited=_wf_window(_wf_pd, start, len(_wf_pd)), site=caller))
+    return out
+
+
+def _wf_joint_spy(*a, **k):
+    out = _wf_real_joint(*a, **k)
+    _wf_joints.append((k["dhw"] if "dhw" in k else a[2], out))
+    return out
+
+
+def _wf_lowest_spy(*a, **k):
+    out = _wf_real_lowest(*a, **k)
+    _wf_shipped.append(out)
+    return out
+
+
+_wf_b = _wf_mk(**_WF_SC["wood_coil"])
+_wf_ext = np.zeros(len(_wf_b["prices"]))
+_wf_ext[:96] = 8.0 * (1.0 - np.arange(min(96, _wf_ext.size)) / 96.0)
+_wf_tm.ThermalModel.simulate_trajectory_with_dhw = _wf_sim_spy
+_wf_tm.dhw_coil_draw_reduction = _wf_red_spy
+_WfPlanner._dhw_planner_draws = _wf_pd_spy
+_WfPlanner._build_dhw_requirements = _wf_build_spy
+_wf_mod._realize_joint = _wf_joint_spy
+_wf_mod._lowest_arm = _wf_lowest_spy
+try:
+    _wf_res = _wf_b["optimizer"].optimize(inputs=solve_inputs(
+        initial_state=_wf_b["state"],
+        prices=_wf_b["prices"],
+        outdoor_temps=_wf_b["outdoor"],
+        wind_speeds=_wf_b["wind"],
+        precipitation=_wf_b["rain"],
+        solar_radiation=_wf_b["solar"],
+        start_time=_WF_START,
+        external_heat_kw=_wf_ext,
+    ))
+finally:
+    _wf_tm.ThermalModel.simulate_trajectory_with_dhw = _wf_real_sim
+    _wf_tm.dhw_coil_draw_reduction = _wf_real_red
+    _WfPlanner._dhw_planner_draws = _wf_real_pd
+    _WfPlanner._build_dhw_requirements = _wf_real_build
+    _wf_mod._realize_joint = _wf_real_joint
+    _wf_mod._lowest_arm = _wf_real_lowest
+_wf_ok1, _wf_ok2, _wf_why = (
+    _wf_verdict(_wf_builds, _wf_joints, _wf_walks, _wf_shipped[-1],
+                len(np.asarray(_wf_res.dhw_power_schedule)))
+    if len(_wf_shipped) == 1 else (False, False, f"{len(_wf_shipped)} shipped arms")
+)
+R.check(
+    "the wood temps the DHW planner prices the coil at are the published plan's",
+    _wf_ok1,
+    f"{_wf_why} ({len(_wf_builds)} builds, {len(_wf_walks)} walks)",
+)
+R.check(
+    "and the draws it credits are the draws the published plan's coil applies, step by step",
+    _wf_ok2,
+    _wf_why,
+)
+
+
+# The pairing over hand-built records, each isolating one way a pairing by
+# value or by order takes the wrong build. Every record keeps its own arrays,
+# so equal values are distinct objects, as production's builds are.
+def _wf_rec(read, applied, sched, wood, credited, site, req=None):
+    walk = SimpleNamespace(out=object(), read=np.asarray(read, float), applied=list(applied))
+    build = SimpleNamespace(schedule=np.array(sched, float), requirement=np.zeros(4) if req is None else req,
+                            wood=np.asarray(wood, float), credited=credited, site=site)
+    return walk, build
+
+
+def _wf_ship(walk, dhw, requirement):
+    out = (np.zeros(4), dhw)
+    return out, SimpleNamespace(walk=walk.out, dhw=dhw, kept=(None, requirement, None))
+
+
+_wf_r = np.array([60.0, 59.0, 58.0, 57.0])
+_wf_ap = np.array([0.10, 0.20, 0.30, 0.40])
+_wf_s = np.array([0.0, 2.0, 2.0, 0.0])
+
+# R1: two arms, equal schedules, woods 1 K and draws 1e-3 kW apart; the first
+# arm ships, the second runs last.
+_r1_w1, _r1_b1 = _wf_rec(_wf_r, _wf_ap, _wf_s, _wf_r, _wf_ap.copy(), "arm1")
+_r1_w2, _r1_b2 = _wf_rec(_wf_r + 1.0, _wf_ap + 1e-3, _wf_s, _wf_r + 1.0, _wf_ap + 1e-3, "arm2")
+_r1_j1, _r1_ship = _wf_ship(_r1_w1, _r1_b1.schedule, _r1_b1.requirement)
+_r1_j2, _ = _wf_ship(_r1_w2, _r1_b2.schedule, _r1_b2.requirement)
+_r1 = _wf_verdict([_r1_b1, _r1_b2], [(_r1_b1.schedule, _r1_j1), (_r1_b2.schedule, _r1_j2)],
+                  [_r1_w1, _r1_w2], _r1_ship, 4)
+
+# R2: one arm; the entry is published, the replan within the adoption
+# tolerance is the requirement kept, its wood the walk's; the entry's is 3.5 K off.
+_r2_w, _r2_e = _wf_rec(_wf_r, _wf_ap, _wf_s, _wf_r + 3.5, _wf_ap + 0.05, "entry")
+_, _r2_q = _wf_rec(_wf_r, _wf_ap, _wf_s + 5e-5, _wf_r, _wf_ap.copy(), "replan", req=np.ones(4))
+_r2_j, _r2_ship = _wf_ship(_r2_w, _r2_e.schedule, _r2_q.requirement)
+_r2 = _wf_verdict([_r2_e, _r2_q], [(_r2_e.schedule, _r2_j)], [_r2_w], _r2_ship, 4)
+
+# R2b: R2 with the credited draws taken through the build window, the replan
+# making no _dhw_planner_draws call of its own: it has no credited draws.
+_r2b_calls = [_wf_ap.copy()]
+_r2b_e = SimpleNamespace(**{**vars(_r2_e), "credited": _wf_window(_r2b_calls, 0, 1)})
+_r2b_q = SimpleNamespace(**{**vars(_r2_q), "credited": _wf_window(_r2b_calls, 1, 1)})
+_r2b = _wf_verdict([_r2b_e, _r2b_q], [(_r2b_e.schedule, _r2_j)], [_r2_w], _r2_ship, 4)
+
+# R3: the entry is published and the replan's schedule lies outside the
+# tolerance (the replan lost on score; its requirement stays assigned).
+_r3_w, _r3_e = _wf_rec(_wf_r, _wf_ap, _wf_s, _wf_r + 3.5, _wf_ap.copy(), "entry")
+_, _r3_q = _wf_rec(_wf_r, _wf_ap, _wf_s + 1e-2, _wf_r, _wf_ap.copy(), "replan", req=np.ones(4))
+_r3_j, _r3_ship = _wf_ship(_r3_w, _r3_e.schedule, _r3_q.requirement)
+_r3 = _wf_verdict([_r3_e, _r3_q], [(_r3_e.schedule, _r3_j)], [_r3_w], _r3_ship, 4)
+
+# R4: a priced-switch build is published, priced at a wood 2 K off the walk's.
+_r4_w, _r4_s = _wf_rec(_wf_r, _wf_ap, _wf_s, _wf_r + 2.0, _wf_ap.copy(), "_avoid_priced_switches")
+_r4_j, _r4_ship = _wf_ship(_r4_w, _r4_s.schedule, _r4_s.requirement)
+_r4 = _wf_verdict([_r4_s], [(_r4_s.schedule, _r4_j)], [_r4_w], _r4_ship, 4)
+
+for _wf_name, _wf_row, _wf_want in (
+    ("R1: among equal schedules from two arms, the shipped arm's build is priced", _r1, (True, True)),
+    ("R2: the kept replan within the adoption tolerance prices a published entry schedule", _r2, (True, True)),
+    ("R2b: a replan with no draws call of its own has no credited draws", _r2b, (True, False)),
+    ("R3: a published entry priced off the walk, its replan outside the tolerance, is refused", _r3, (False, True)),
+    ("R4: a published priced-switch build priced off the walk is refused", _r4, (False, True)),
+):
+    R.check(f"the coil-wood pairing, {_wf_name}", _wf_row[:2] == _wf_want, str(_wf_row))
 
 # ===========================================================================
 R.section("R11-OWNER-FLOW-METER-HEAT-P2: the house circuit's meter at the emitter node")
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 558728d528..097ebf7b21 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -4122,6 +4122,248 @@ R.check(
     f"_best_runs {_orr_best_calls}, re-solve None {_orr_rr_none}",
 )
 
+R.section("R11-OUTSIDE-HYBRID-SOURCE-P2 part 2 (#4001, Markus8510): the priced source in the objective")
+# -- R11-OUTSIDE-HYBRID-SOURCE-P2 part 2 (#4001, Markus8510): the priced source
+# inside the objective. A source with a cost prices its heat in both objective
+# twins, caps the terminal refill and is replayed; the reference never sees it.
+import math as _hs_math  # noqa: E402
+from dataclasses import replace as _hs_replace  # noqa: E402
+
+# Read through the optimizer, which imports each: the span's seam is the plan's.
+_hs_WS, _hs_Src = _dsp_om.WeatherSeries, _dsp_om.SecondSource
+_hs_vs = SimpleNamespace(priced_source=_dsp_om.priced_source, end_price=_dsp_om.end_price)
+
+_HS_N = 48
+# A fuel price inside the pump's own heat-price range on this forecast, so the
+# plan mixes the two. At 0.3 the plan leaves the source idle and its fuel is
+# solver residue, 2e-6 on one BLAS kernel and 0.0 on another (#4202).
+_HS_MID_COST = 0.1
+_hs_steps = np.arange(_HS_N)
+_hs_out = -5.0 + 3.0 * np.sin(2 * np.pi * _hs_steps / 96.0)
+_hs_prices = 1.0 + 0.8 * np.sin(2 * np.pi * (_hs_steps - 30) / 96.0)
+
+
+def _hs_opt():
+    p = _dsp_om.ThermalParameters(mixing_valve_mode="manual", buffer_tank_volume=750.0)
+    p.mixing_valve_target = 21.0
+    return _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(p), _dsp_om.OptimizationConfig())
+
+
+def _hs_state():
+    return _dsp_om.ThermalState(
+        room_temperature=20.5, slab_temperature=21.0, upper_floor_temperature=20.5,
+        lower_floor_temperature=20.5, outdoor_temperature=-5.0, buffer_tank_temperature=35.0)
+
+
+def _hs_series(cost, cap=_hs_math.inf):
+    return _dsp_om.ForecastSeries(
+        prices=_hs_prices, outdoor_temps=_hs_out,
+        second_source=None if cap is None else _hs_Src(
+            capacity_kw=np.full(_HS_N, cap), design_spread_k=5.0),
+        source_cost=None if cost is None else np.full(_HS_N, cost))
+
+
+def _hs_solve(cost, cap=_hs_math.inf):
+    return _hs_opt().optimize(inputs=_dsp_om.SolveInputs(
+        state=_hs_state(), forecast=_hs_series(cost, cap),
+        start_time=datetime(2026, 1, 10, tzinfo=UTC)))
+
+
+_hs_off = _hs_solve(None, None)
+_hs_free = _hs_solve(0.0)
+_hs_dear = _hs_solve(50.0)
+R.check(
+    "part 2: the source's fuel is priced inside the objective: free fuel runs the pump zero kWh, "
+    "fuel dearer than any pump heat leaves the source idle and the pump running (#4001)",
+    sum(_hs_free.power_schedule) == 0.0 and sum(_hs_free.source_kw_schedule) > 0.0
+    and sum(_hs_dear.power_schedule) > 0.0 and _hs_dear.source_fuel_cost < 0.01,
+    f"free pump {sum(_hs_free.power_schedule)} source {sum(_hs_free.source_kw_schedule or [0])}; "
+    f"dear pump {sum(_hs_dear.power_schedule)} fuel {_hs_dear.source_fuel_cost}",
+)
+_hs_nocost = _hs_solve(None)
+R.check(
+    "part 2 null control: no source, or a source with no cost, is the solve without one: "
+    "same plan bit for bit, no fuel and no source schedule (#4001)",
+    _hs_nocost.power_schedule == _hs_off.power_schedule
+    and _hs_nocost.objective_value == _hs_off.objective_value
+    and _hs_off.source_kw_schedule is None and _hs_off.source_fuel_cost is None
+    and _hs_nocost.source_fuel_cost is None
+    and _hs_vs.priced_source(_hs_Src(capacity_kw=np.zeros(_HS_N), design_spread_k=5.0), np.ones(_HS_N), _HS_N) == (None, None),
+)
+
+# The scalar objective and its batch twin, captured on the solve's own horizon.
+_hs_h = []
+_hs_real_space_only = _dsp_om.HeatPumpOptimizer._optimize_space_only
+
+
+def _hs_capture(self, h):
+    _hs_h.append(h)
+    return _hs_real_space_only(self, h)
+
+
+_dsp_om.HeatPumpOptimizer._optimize_space_only = _hs_capture
+try:
+    _hs_cap_opt = _hs_opt()
+    _hs_mid = _hs_cap_opt.optimize(inputs=_dsp_om.SolveInputs(
+        state=_hs_state(), forecast=_hs_series(_HS_MID_COST), start_time=datetime(2026, 1, 10, tzinfo=UTC)))
+finally:
+    _dsp_om.HeatPumpOptimizer._optimize_space_only = _hs_real_space_only
+_hs_hz = _hs_h[0]
+_, _hs_obj, _hs_objb, _hs_paid = _hs_cap_opt._solve_objectives(_hs_hz)
+R.check(
+    "part 2: the fuel is never in predicted_cost, which stays the electricity the plan buys (#4001)",
+    sum(_hs_mid.power_schedule) > 0.0 and _hs_mid.source_fuel_cost > 0.1
+    and _hs_mid.predicted_cost == float(_hs_paid(np.asarray(_hs_mid.power_schedule)))
+    and _hs_free.predicted_cost == 0.0
+    and abs(_hs_mid.source_fuel_cost - _HS_MID_COST * 0.25 * _hs_math.fsum(_hs_mid.source_kw_schedule)) < 1e-9,
+    f"pump {sum(_hs_mid.power_schedule)} fuel {_hs_mid.source_fuel_cost} predicted {_hs_mid.predicted_cost}",
+)
+_hs_rng = np.random.default_rng(4001)
+_hs_mat = _hs_rng.uniform(0.0, 3.0, size=(6, _HS_N))
+_hs_mat[0] = 0.0
+_hs_rows = [_hs_obj(row) for row in _hs_mat]
+_hs_batch = _hs_objb(_hs_mat)
+_hs_hz_off = _hs_replace(_hs_hz, second_source=None, source_cost=None)
+_, _hs_obj_off, _, _ = _hs_cap_opt._solve_objectives(_hs_hz_off)
+R.check(
+    "part 2: the batch twin equals the scalar objective bit for bit per row with the source priced, "
+    "and the source moves the objective of a schedule that leaves heat to it (#4001)",
+    all(a == b for a, b in zip(_hs_rows, _hs_batch.tolist()))
+    and _hs_obj(_hs_mat[0]) != _hs_obj_off(_hs_mat[0]),
+    f"scalar {_hs_rows} batch {_hs_batch.tolist()}",
+)
+
+# The terminal cap: a deficit is bought back at most at the source's price.
+_hs_tc_opt = _hs_opt()
+_hs_tc_args = (_hs_prices, _hs_out)
+_hs_tc_plain = _hs_tc_opt._terminal_cost(*_hs_tc_args)[0]
+_hs_tc_cheap = _hs_tc_opt._terminal_cost(*_hs_tc_args, source_price=0.01)[0]
+_hs_tc_dear = _hs_tc_opt._terminal_cost(*_hs_tc_args, source_price=1e6)[0]
+_hs_cold = [np.full(3, 15.0)] * 5
+R.check(
+    "part 2: the terminal refill is capped at the source's price where it is cheaper, "
+    "and unchanged where it is dearer (#4001)",
+    0.0 < _hs_tc_cheap(*_hs_cold) < _hs_tc_plain(*_hs_cold)
+    and _hs_tc_dear(*_hs_cold) == _hs_tc_plain(*_hs_cold)
+    and _hs_vs.end_price(_hs_hz.second_source, _hs_hz.source_cost) == _HS_MID_COST
+    and _hs_vs.end_price(None, None) is None,
+    f"cheap {_hs_tc_cheap(*_hs_cold)} plain {_hs_tc_plain(*_hs_cold)}",
+)
+
+# The replay and the reference.
+_hs_zero = np.zeros(_HS_N)
+_hs_rp = [
+    _hs_tc_opt._replay_end_state(_hs_state(), _hs_zero, _hs_WS.from_horizon(hz), 0.25)
+    for hz in (_hs_hz_off, _hs_hz)]
+_hs_ws_on = _hs_WS.from_horizon(_hs_hz)
+_hs_ws_off = _hs_WS.from_horizon(_hs_hz_off)
+_hs_bl_on = _hs_tc_opt._compute_baseline_power(_hs_ws_on, _hs_state(), 0.25)
+_hs_bl_off = _hs_tc_opt._compute_baseline_power(_hs_ws_off, _hs_state(), 0.25)
+R.check(
+    "part 2: the plan's end state is replayed with the source's heat, and the savings reference "
+    "is the pump alone: no reference path reads the source (#4001)",
+    _hs_rp[1].room_temperature > _hs_rp[0].room_temperature
+    and _hs_ws_on.second_source is _hs_hz.second_source
+    and np.array_equal(_hs_bl_on[0], _hs_bl_off[0])
+    and _hs_bl_on[1].room_temperature == _hs_bl_off[1].room_temperature,
+    f"replay {_hs_rp[0].room_temperature} -> {_hs_rp[1].room_temperature}",
+)
+_hs_ps_cost = np.full(_HS_N, 0.4)
+_hs_ps_cost[0] = np.nan
+_hs_ps_cost[-1] = 0.7
+_hs_ps, _hs_pc = _hs_vs.priced_source(
+    _hs_Src(capacity_kw=np.full(_HS_N - 2, 0.5), design_spread_k=5.0), _hs_ps_cost[:-3], _HS_N)
+_hs_end_cap = np.full(_HS_N, 2.0)
+_hs_end_cap[-1] = 0.0
+# A capacity reading below zero is a source that is off on that step, published as 0 kW.
+_hs_neg_cap = np.full(_HS_N, 1.5)
+_hs_neg_cap[2] = -3.0
+_hs_neg = _hs_vs.priced_source(_hs_Src(capacity_kw=_hs_neg_cap, design_spread_k=5.0), np.full(_HS_N, 0.4), _HS_N)[0]
+# A cost below zero is no price: that step carries no capacity and no fuel, and
+# a source priced below zero on every step is no source.
+_hs_negc_cost = np.full(_HS_N, 0.4)
+_hs_negc_cost[4] = -1.0
+_hs_negc, _hs_negc_c = _hs_vs.priced_source(
+    _hs_Src(capacity_kw=np.full(_HS_N, 1.5), design_spread_k=5.0), _hs_negc_cost, _HS_N)
+_hs_negc_all = _hs_vs.priced_source(
+    _hs_Src(capacity_kw=np.full(_HS_N, 1.5), design_spread_k=5.0), np.full(_HS_N, -1.0), _HS_N)
+R.check(
+    "part 2: a step with no cost, or past the forecast, carries no source capacity and no cost; "
+    "a capacity below zero is published as none, a cost below zero carries no capacity and no fuel; "
+    "the terminal cap reads the last step's cost, and only where the source is on there (#4001)",
+    _hs_ps is not None and _hs_ps.capacity_kw[0] == 0.0 and _hs_pc[0] == 0.0
+    and _hs_neg.capacity_kw[2] == 0.0 and _hs_neg.capacity_kw[3] == 1.5
+    and _hs_negc.capacity_kw[4] == 0.0 and _hs_negc_c[4] == 0.0
+    and _hs_negc.capacity_kw[5] == 1.5 and _hs_negc_c[5] == 0.4
+    and _hs_negc_all == (None, None)
+    and _hs_ps.capacity_kw[1] == 0.5 and _hs_pc[1] == 0.4
+    and not _hs_ps.capacity_kw[_HS_N - 3:].any() and not _hs_pc[_HS_N - 3:].any()
+    and _hs_vs.end_price(_hs_Src(capacity_kw=np.full(_HS_N, 2.0), design_spread_k=5.0), _hs_ps_cost) == 0.7
+    and _hs_vs.end_price(_hs_Src(capacity_kw=_hs_end_cap, design_spread_k=5.0), _hs_ps_cost) is None,
+    f"capacity {_hs_ps and _hs_ps.capacity_kw[:3]} cost {_hs_pc}",
+)
+
+# The hot-water path publishes the source's schedule and fuel like the space path.
+_hs_dp = _dsp_om.ThermalParameters(
+    mixing_valve_mode="manual", buffer_tank_volume=750.0, dhw_enabled=True, dhw_tank_volume=200.0)
+_hs_dp.mixing_valve_target = 21.0
+_hs_dhw = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_hs_dp), _dsp_om.OptimizationConfig()).optimize(
+    inputs=_dsp_om.SolveInputs(
+        state=_dsp_om.ThermalState(
+            room_temperature=20.5, slab_temperature=21.0, upper_floor_temperature=20.5,
+            lower_floor_temperature=20.5, outdoor_temperature=-5.0, buffer_tank_temperature=35.0,
+            dhw_temperature=48.0, dhw_hours_since_legionella=20.0),
+        forecast=_hs_series(0.0), start_time=datetime(2026, 1, 10, tzinfo=UTC)))
+R.check(
+    "part 2: the hot-water solve path publishes the source's kW schedule and its fuel (#4001)",
+    _hs_dhw.dhw_power_schedule != [] and _hs_dhw.source_kw_schedule is not None
+    and sum(_hs_dhw.source_kw_schedule) > 0.0 and _hs_dhw.source_fuel_cost == 0.0,
+    f"dhw {sum(_hs_dhw.dhw_power_schedule)} source {_hs_dhw.source_kw_schedule and sum(_hs_dhw.source_kw_schedule)}",
+)
+# D12 matrix over the plant axes part 2 reaches (owner order 2026-12-04/05):
+# layout (one zone / two zones), valve mode, tank volume at its range, emitter
+# spread, and PV surplus. Per row: a zero-capacity source is the solve without
+# one bit for bit (the null), and free fuel never plans more pump kWh than off.
+_hs_mx = {}
+for _hs_tz in (False, True):
+    for _hs_mode in ("manual", "smart_write"):
+        for _hs_l in (100.0, 750.0, 3000.0):
+            for _hs_pv in (None, np.full(24, 1.0)):
+                _hs_mp = _dsp_om.ThermalParameters(
+                    mixing_valve_mode=_hs_mode, buffer_tank_volume=_hs_l, two_zone_enabled=_hs_tz,
+                    emitter_design_delta_t=15.0 if _hs_tz else 5.0)
+                _hs_mp.mixing_valve_target = 21.0
+                _hs_mcfg = _dsp_om.OptimizationConfig()
+
+                def _hs_m(cap, cost, _p=_hs_mp, _c=_hs_mcfg, _pv=_hs_pv):
+                    return _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_p), _c).optimize(
+                        inputs=_dsp_om.SolveInputs(
+                            state=_hs_state(), start_time=datetime(2026, 1, 10, tzinfo=UTC),
+                            forecast=_dsp_om.ForecastSeries(
+                                prices=_hs_prices[:24], outdoor_temps=_hs_out[:24], pv_surplus=_pv,
+                                second_source=None if cap is None else _hs_Src(
+                                    capacity_kw=np.full(24, cap), design_spread_k=5.0),
+                                source_cost=None if cost is None else np.full(24, cost))))
+                _hs_m_off, _hs_m_zero, _hs_m_free = _hs_m(None, None), _hs_m(0.0, 0.0), _hs_m(_hs_math.inf, 0.0)
+                _hs_mx[(_hs_tz, _hs_mode, _hs_l, _hs_pv is not None)] = (
+                    _hs_m_zero.power_schedule == _hs_m_off.power_schedule
+                    and _hs_m_zero.objective_value == _hs_m_off.objective_value
+                    and _hs_m_zero.source_kw_schedule is None,
+                    sum(_hs_m_free.power_schedule) <= sum(_hs_m_off.power_schedule) + 1e-9,
+                )
+R.check(
+    "part 2 D12 matrix: on every layout, valve mode, tank volume and PV row a zero-capacity source "
+    "is the solve without one bit for bit, and free fuel never plans more pump kWh (#4001)",
+    len(_hs_mx) == 24 and all(a and b for a, b in _hs_mx.values()),
+    f"{ {k: v for k, v in _hs_mx.items() if not all(v)} }",
+)
+import subprocess as _hs_sp  # noqa: E402
+R.check(
+    "part 2: the hot-water planner reads no source (pricing pump hot water against it is part 5) (#4001)",
+    _hs_sp.run(["git", "grep", "-n", "second_source", "--",
+                "custom_components/heatpump_optimizer/dhw_planner.py"],
+               capture_output=True, text=True).stdout == "",
+)
 
 R.section("hot-water approach learned per install (R11-OUTSIDE-DHW-APPROACH-LEARNER, Bankaifan #3529)")
 # Bankaifan's 60 s series (#3529, comment 7556716141), cut by dev/audit/harnesses/dhw_short_charge.py.
@@ -4843,4 +5085,51 @@ R.check(
     "",
 )
 
+R.section("R11-MUTPIN-silent-mode: silent_mode.caps's first guard returns before the step walk")
+
+# caps's first guard is an early-out: on each of its boundaries the walk would
+# find nothing below nameplate and return None anyway, so the None alone cannot
+# see a moved bound (`>` for `>=`, `<` for `<=`). The guard owns that the step
+# grid is never built, so spy on `utc_step_starts`; a negative horizon, which
+# the walk would refuse (np.full), must be None as well.
+from zoneinfo import ZoneInfo as _SmbZone  # noqa: E402
+
+from heatpump_optimizer import silent_mode as _smb_sm  # noqa: E402
+from heatpump_optimizer.dhw_schedule import parse_windows as _smb_parse  # noqa: E402
+
+_smb_eve = datetime(2026, 1, 15, 20, 0, tzinfo=_SmbZone("Europe/Stockholm"))
+_smb_grid_seen: list[int] = []
+_smb_grid_real = _smb_sm.utc_step_starts
+
+
+def _smb_grid_spy(*args, **kwargs):
+    _smb_grid_seen.append(1)
+    return _smb_grid_real(*args, **kwargs)
+
+
+_smb_bound_cases = {
+    "fraction exactly 1.0": (96, 1.0, 5.0),
+    "nameplate exactly 0.0": (96, 0.7, 0.0),
+    "horizon exactly 0 steps": (0, 0.7, 5.0),
+    "horizon of -1 steps": (-1, 0.7, 5.0),
+}
+_smb_bound_out: dict[str, str] = {}
+_smb_sm.utc_step_starts = _smb_grid_spy
+try:
+    for _smb_bk, (_smb_bn, _smb_bf, _smb_bp) in _smb_bound_cases.items():
+        _smb_grid_seen.clear()
+        try:
+            _smb_br = repr(_smb_sm.caps(_smb_eve, _smb_bn, 0.25,
+                                        _smb_parse("22:00-06:00"), _smb_bf, _smb_bp))
+        except Exception as _smb_be:  # noqa: BLE001 -- the mutant's raise is the reading
+            _smb_br = type(_smb_be).__name__
+        _smb_bound_out[_smb_bk] = f"{_smb_br}, grids built {len(_smb_grid_seen)}"
+finally:
+    _smb_sm.utc_step_starts = _smb_grid_real
+R.check(
+    "on each bound of the first guard caps returns None before building the step grid",
+    all(v == "None, grids built 0" for v in _smb_bound_out.values()),
+    f"{_smb_bound_out}",
+)
+
 sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))
diff --git a/tests/features_surface.py b/tests/features_surface.py
index e4bb13d8ba..0ee87ad98f 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -3665,6 +3665,68 @@ R.check(
     f"{_pt_buf_bad[:4]} stores={sorted(_pt_stores)}",
 )
 
+# Every published row naming a slot names it as the setup diagram does: the
+# sensor advisor's candidates and the gap ranking's rows carry a label the
+# card shows (R11-D12-BUFFER-LABEL-P2). The census drives each publisher over
+# buffer size x valve x zones x lower emitter answer x language. A slot the
+# diagram does not draw (one zone's floor-loop return) keeps its _SLOTS title.
+# Preconditions: every row reached both role-named probes in both answers, so
+# a publisher that stops offering one refuses here. The functions reading a
+# title out of _SLOTS are the ones this census drives (rank_sensor_advisor
+# through _slot_labels), so a new reader refuses here too.
+import ast as _pt_ast  # noqa: E402
+_pt_title_readers = sorted(
+    _f.name for _f in _pt_ast.walk(_pt_ast.parse(open(_pt_topo.__file__, encoding="utf-8").read()))
+    if isinstance(_f, _pt_ast.FunctionDef) and any(
+        isinstance(_c, _pt_ast.comprehension) and getattr(_c.iter, "id", None) == "_SLOTS"
+        and isinstance(_c.target, _pt_ast.Tuple) and not _c.target.elts[2].id.startswith("_")
+        for _c in _pt_ast.walk(_f)))
+R.check("slot names: the functions reading a slot title from _SLOTS are the census's",
+        _pt_title_readers == ["_slot_labels", "describe_setup", "rank_sensor_gaps"],
+        str(_pt_title_readers))
+_pt_role_keys = (_pt_const.CONF_BUFFER_TANK_TEMP_ENTITY, _pt_const.CONF_FLOOR_RETURN_TEMP_ENTITY)
+_pt_loop_want = {
+    "en": ("Floor loop return", "Radiator loop return"),
+    "sv": ("Golvslingans retur", "Radiatorkretsens retur"),
+    "de": ("Fußbodenkreis-Rücklauf", "Heizkörperkreis-Rücklauf"),
+}
+_pt_pub_bad, _pt_pub_n, _pt_pub_seen = [], 0, set()
+for _pt_vol in (20.0, 750.0):
+    for _pt_valve in ("none", "manual"):
+        for _pt_two in ("off", "on"):
+            for _pt_lo in (None, "floor", "radiators"):
+                for _pt_lang, _pt_w in _pt_buf_want.items():
+                    _pt_cfg = {"buffer_tank_volume": _pt_vol, "mixing_valve_mode": _pt_valve,
+                               _pt_const.CONF_TWO_ZONE_MODE: _pt_two}
+                    if _pt_lo is not None:
+                        _pt_cfg[_pt_const.CONF_LOWER_EMITTER] = _pt_lo
+                    _pt_d = _pt_topo.describe_setup(_pt_cfg, _pt_lang)
+                    _pt_store = _pt_d["buffer"]["is_store"]
+                    _pt_radiator = _pt_two == "on" and _pt_lo == "radiators"
+                    _pt_want = {k: _pt_topo._tr(lab, _pt_lang) for k, _p, lab, _dm, _c in _pt_topo._SLOTS}
+                    _pt_want.update({s["key"]: s["label"] for s in _pt_d["slots"]})
+                    _pt_rows = [("advisor", r) for r in
+                                _pt_topo.rank_sensor_advisor(_pt_cfg, language=_pt_lang)["candidates"]]
+                    _pt_rows += [("gaps", r) for r in _pt_d["sensor_gaps"]]
+                    _pt_pub_n += 1
+                    for _pt_src, _pt_r in _pt_rows:
+                        if _pt_r["label"] != _pt_want.get(_pt_r["key"], _pt_r["key"]):
+                            _pt_pub_bad.append((_pt_src, _pt_r["key"], _pt_r["label"], _pt_vol,
+                                                _pt_valve, _pt_two, _pt_lo, _pt_lang))
+                        if _pt_r["key"] == _pt_role_keys[0]:
+                            _pt_pub_seen.add(("buffer", _pt_store, _pt_r["label"]
+                                              == _pt_w[0 if not _pt_store else 1]))
+                        if _pt_r["key"] == _pt_role_keys[1]:
+                            _pt_pub_seen.add(("loop", _pt_radiator, _pt_r["label"]
+                                              == _pt_loop_want[_pt_lang][_pt_radiator]))
+R.check(
+    f"slot names: the advisor and gap rows name each slot as the diagram does ({_pt_pub_n} rows)",
+    _pt_pub_n == 72 and not _pt_pub_bad
+    and _pt_pub_seen == {("buffer", False, True), ("buffer", True, True),
+                         ("loop", False, True), ("loop", True, True)},
+    f"{_pt_pub_bad[:4]} seen={sorted(_pt_pub_seen)}",
+)
+
 
 R.section("Setup text in every language over the D12 setup rows (R11-OWNER-LANGUAGES)")
 
diff --git a/tests/finite_boundary.py b/tests/finite_boundary.py
index f68425f385..72805870a4 100644
--- a/tests/finite_boundary.py
+++ b/tests/finite_boundary.py
@@ -93,6 +93,7 @@ from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa:
 from heatpump_optimizer import coordinator as _coord_mod  # noqa: E402
 from heatpump_optimizer import store as _store  # noqa: E402
 from heatpump_optimizer import price_tiles as _price_tiles_mod  # noqa: E402
+from heatpump_optimizer import price_model as _price_model  # noqa: E402
 from heatpump_optimizer.store import QuarantiningStore, _sanitize  # noqa: E402
 from homeassistant.util import dt as _dt_util  # noqa: E402
 from homeassistant.helpers import storage as _storage  # noqa: E402
@@ -638,6 +639,8 @@ def _kinds_arm() -> None:
         ("day refuses a ten-character value that does not parse",
          dom("day"), "2026-13-45", False),
         ("day refuses a compact date of another length", dom("day"), "20260101", False),
+        ("day refuses a non-padded date strptime reads", dom("day"), "2026-1-5", False),
+        ("day refuses an ISO week date of ten characters", dom("day"), "2026-W01-1", False),
         ("day admits an ISO day", dom("day"), "2026-01-31", True),
         ("month refuses a seven-character value that does not parse",
          dom("month"), "2026-13", False),
@@ -657,6 +660,33 @@ def _kinds_arm() -> None:
     ]
     R.check("each kind's shape and parse conjuncts decide alone", not bad, f"{bad}")
 
+    # The day rule's domain (R11-SEAM-store-cells-loaders-P2 block): a generated
+    # corpus of every day 2000..2030 as the writer stores it (date.isoformat),
+    # and of each seventh day spelt every other way a parse may read it. The
+    # rule admits a value exactly when it is a writer's day.
+    writer, day = set(), _dt.date(2000, 1, 1)
+    while day.year < 2031:
+        writer.add(day.isoformat())
+        day += _dt.timedelta(days=1)
+    corpus = sorted(writer)
+    for text in corpus[::7]:
+        y, m, d = text.split("-")
+        when = _dt.date.fromisoformat(text)
+        iy, iw, wd = when.isocalendar()
+        corpus += [f"{y}-{int(m)}-{int(d)}", f"{y}-{m}-{int(d)}", f"{y}-{int(m)}-{d}", f"{y}{m}{d}",
+                   f"{y}/{m}/{d}", f" {text}", f"{text} ", f"{text}T00:00", f"+{text}", f"{text}\n",
+                   f"{iy}-W{iw:02d}-{wd}", f"{iy}W{iw:02d}{wd}", f"{y}-{when.timetuple().tm_yday:03d}",
+                   "".join(chr(0xFF10 + int(c)) if c.isdigit() else c for c in text)]
+    corpus += ["", "x", "2026-02-30", None, 2, True, b"2026-01-01", ["2026-01-01"]]
+    day_rule = _price_model.is_iso_day
+    wrong = [v for v in corpus if day_rule(v) != (isinstance(v, str) and v in writer)]
+    shared = [v for v in corpus if _store.in_domain(dom("day"), v) != (v is not None and v != "" and day_rule(v))]
+    print(f"RESULT day_rule_corpus={len(corpus)} count")
+    R.check(
+        "the day rule admits exactly the writer's days, and the store's day domain is that rule",
+        len(writer) == 11323 and not wrong and not shared, f"wrong={wrong[:5]} shared={shared[:5]}",
+    )
+
     # The debug row's accuracy-sample declarations are the sample's own fields,
     # read off the production row (AccuracySample.as_dict), never another
     # accuracy-store path (lead_sigma, draw, promises) re-keyed under it.
@@ -1962,7 +1992,7 @@ def _a6_enrich(coord, t0) -> None:
     coord._ledger.add(t0 - _dt.timedelta(days=40), "spot", kwh=3.0, sek=4.0)
     coord._month_reports["2025-12"] = coord._freeze_month_report("2025-12")
     coord._score_day = {"day": ld, "kwh": 2.0, "sek": 3.0, "spot_sum": 4.0, "spot_h": 2.0,
-                        "free_streak": 1.0}
+                        "kwh_lo": 1.0, "sek_lo": 1.0, "free_streak": 1.0}
     coord._operation_score = 72.0
     coord._start_counter.months["2026-01"] = 3
     coord._start_counter.lifetime = 9
@@ -2135,95 +2165,13 @@ def _a6_sampled(seed, path) -> bool:
 _A6_WRONG = (None, "x", [1])
 _A6_GONE = object()  # a leaf the load dropped
 
-#: The cell-only declarations whose bad value already cost other leaves when the
-#: cell half of the cost sweep landed (R11-OUTSIDE-HONEST-METERED-FLOOR p2, at
-#: head 2469c526), each with the most other leaves it cost. Each owes a
-#: ``whole=`` reason or a loader that keeps its neighbours (Carry:
-#: R11-INTAKE-R10-RESIDUE). The sweep refuses a cell-only field missing here
-#: that costs any other leaf, one listed here whose cost grew past its entry,
-#: and an entry whose field no longer costs one (stale: delete it).
-_A6_CELL_SPENT = {
-    "accuracy:accuracy/draw/idle/#": 1,
-    "accuracy:accuracy/lead_pending/#/#": 2,
-    "accuracy:accuracy/samples/#/t": 11,
-    "accuracy:comfort/configured_weight": 8,
-    "accuracy:comfort/evidence": 7,
-    "accuracy:comfort/history/#/delta_c": 1,
-    "accuracy:comfort/history/#/indoor_temp": 1,
-    "accuracy:comfort/history/#/planned_setpoint": 1,
-    "accuracy:comfort/history/#/relative_price": 1,
-    "accuracy:comfort/history/#/t": 1,
-    "accuracy:comfort/learned_weight": 8,
-    "accuracy:comfort/overrides": 7,
-    "accuracy:defrost/counts/#/#": 1,
-    "accuracy:defrost/duty/#/#": 2,
-    "accuracy:defrost/duty_counts/#/#": 2,
-    "accuracy:defrost/factors/#/#": 1,
-    "accuracy:dhw_accuracy/lead_pending/#/#": 2,
-    "accuracy:dhw_accuracy/samples/#/t": 11,
-    "accuracy:peaks/peaks/#": 3,
-    "accuracy:peaks/window_factor": 3,
-    "accuracy:peaks/window_samples": 2,
-    "accuracy:peaks/window_sum": 2,
-    "accuracy:peaks/window_weight": 3,
-    "accuracy:peaks/window_wsum": 3,
-    "away:migrated_helpers": 2,
-    "debug:snapshots/#/cycle": 2,
-    "debug:snapshots/#/data": 2,
-    "debug:snapshots/#/t": 2,
-    "dhw_draws:reservoirs/evening/#": 2,
-    "dhw_draws:reservoirs/morning/#": 1,
-    "ledger:fuse_advisor/candidate_fuse_a": 8,
-    "ledger:fuse_advisor/candidate_kw": 8,
-    "ledger:fuse_advisor/comfort_shortfall_c": 8,
-    "ledger:fuse_advisor/cost_delta_sek_month": 8,
-    "ledger:fuse_advisor/current_fuse_a": 8,
-    "ledger:fuse_advisor/feasible": 8,
-    "ledger:fuse_advisor/month": 8,
-    "ledger:fuse_advisor/worst_margin_kw": 8,
-    "ledger:ledger/months/2025-12/lines/spot/kwh": 1,
-    "ledger:ledger/months/2025-12/lines/spot/sek": 1,
-    "ledger:ledger/months/2026-01/lines/savings_baseline/kwh": 3,
-    "ledger:ledger/months/2026-01/lines/savings_baseline/sek": 3,
-    "ledger:ledger/months/2026-01/meta/spot_price/count": 3,
-    "ledger:ledger/months/2026-01/meta/spot_price/sum": 3,
-    "ledger:month_reports/2025-12/basis/#": 10,
-    "ledger:month_reports/2025-12/compressor_starts": 10,
-    "ledger:month_reports/2025-12/contract_comparison/hourly_spot_sek": 10,
-    "ledger:month_reports/2025-12/contract_comparison/kwh": 10,
-    "ledger:month_reports/2025-12/contract_comparison/month": 10,
-    "ledger:month_reports/2025-12/lines/spot/kwh": 10,
-    "ledger:month_reports/2025-12/lines/spot/sek": 10,
-    "ledger:month_reports/2025-12/month": 10,
-    "ledger:month_reports/2025-12/reasons_reconcile": 10,
-    "ledger:month_reports/2025-12/total_kwh": 10,
-    "ledger:month_reports/2025-12/total_sek": 10,
-    "ledger:price_tiles/target_plus_1/days/#/count": 5,
-    "ledger:price_tiles/target_plus_1/days/#/day": 5,
-    "ledger:price_tiles/target_plus_1/days/#/sum": 5,
-    "ledger:price_tiles/target_plus_1/overrides/comfort_temp_day": 1,
-    "ledger:price_tiles/target_plus_1/overrides/target_temp": 1,
-    "ledger:score_day/day": 5,
-    "ledger:score_day/free_streak": 5,
-    "ledger:score_day/kwh": 5,
-    "ledger:score_day/sek": 5,
-    "ledger:score_day/spot_h": 5,
-    "ledger:score_day/spot_sum": 5,
-    "price_model:days_seen/#": 1,
-    "thermal_learning:capacity_envelope/-1/#": 1,
-    "thermal_learning:capacity_envelope/3/#": 1,
-    "thermal_learning:cop_baseline_measured/4/#": 1,
-    "thermal_learning:cop_baseline_measured/4:dhw/#": 1,
-    "thermal_learning:flow_bias/bias_k": 1,
-    "thermal_learning:flow_bias/samples": 1,
-    "thermal_learning:freq_map/2/#": 1,
-    "thermal_learning:freq_map/3/#": 1,
-    "thermal_learning:freq_map/4/#": 1,
-    "thermal_learning:freq_map/6/#": 1,
-    "thermal_learning:measured_cop/at": 3,
-    "thermal_learning:measured_cop/cop": 3,
-    "thermal_learning:measured_cop/dhw_temp": 3,
-}
+#: The cell-only declarations whose bad value costs other leaves, each with the
+#: most other leaves it costs. Empty since R11-SEAM-store-cells-loaders-P2 gave
+#: each entry the cell half of the sweep recorded at #3714 a ``whole=`` reason
+#: or a loader that keeps its neighbours. The sweep refuses a cell-only field
+#: missing here that costs any other leaf, one listed here whose cost grew past
+#: its entry, and an entry whose field no longer costs one (stale: delete it).
+_A6_CELL_SPENT: dict[str, int] = {}
 
 
 def _a6_cell_refusals(cell: dict) -> list[str]:
@@ -2597,6 +2545,100 @@ def _a6_order_free_checks(of) -> None:
     )
 
 
+#: Each subtree :func:`_a6_kept_arm` removes, as the load at the base wrote it back.
+_A6_ABSENT = {
+    "away override": {"active": False, "migrated_helpers": True, "return_time": None},
+    "comfort": {"configured_weight": 5.0, "evidence": 0.0, "history": [], "last_update": None,
+                "learned_weight": 5.0, "overrides": 0},
+    "days seen": [], "fuse advice": {}, "ledger months": {}, "month reports": {}, "score day": {},
+    "tile overrides": None,
+}
+
+
+#: Days that parse as a date but are not the ISO day the writer stores, each
+#: sorting after every real day: non-padded, and an ISO week date, which
+#: ``date.fromisoformat`` reads from Python 3.11.
+_A6_LOOSE_DAYS = ["2026-1-5", "2026-W01-1"]
+#: A seen-set at its retention.
+_A6_FULL_DAYS = [(_dt.date(2025, 1, 1) + _dt.timedelta(days=i)).isoformat()
+                 for i in range(_price_model.DAYS_SEEN_RETENTION)]
+
+
+def _a6_kept_arm(seeds, savers) -> dict:
+    """Each loader R11-SEAM-store-cells-loaders-P2 changed, through the real
+    loader and saver. A present row plants one bad leaf in a populated
+    subtree: its record goes and every other record stays. An absent row
+    removes the subtree: the load is what it was before the change (the D12
+    null control, its values held as literals)."""
+    def back(store, change):
+        mutant = json.loads(json.dumps(seeds[store]))
+        change(mutant)
+        return _a6_roundtrip(store, mutant, savers)[0] or {}
+
+    def without(d, *keys):
+        return {k: v for k, v in d.items() if k not in keys}
+
+    led, acc, away = seeds["ledger"], seeds["accuracy"], seeds["away"]
+    month, report = led["ledger"]["months"]["2026-01"], led["month_reports"]["2025-12"]
+    book, tile, comfort = led["score_day"], led["price_tiles"]["target_plus_1"], acc["comfort"]
+    reset = {**comfort, "learned_weight": comfort["configured_weight"], "evidence": 0.0, "overrides": 0}
+    row = {"t": "x", **{k: 1.0 for k in ("delta_c", "indoor_temp", "planned_setpoint", "relative_price")}}
+    present = {
+        "ledger: a bad line costs its line only": (back("ledger", lambda m: m["ledger"]["months"]["2026-01"][
+            "lines"].update(grid={"kwh": "x", "sek": 1.0}))["ledger"]["months"].get("2026-01"), month),
+        "ledger: a bad meta mean costs its mean only": (back("ledger", lambda m: m["ledger"]["months"]["2026-01"][
+            "meta"].update(bad={"sum": 1.0, "count": "x"}))["ledger"]["months"].get("2026-01"), month),
+        "receipt: a bad start count costs itself": (back("ledger", lambda m: m["month_reports"]["2025-12"].update(
+            compressor_starts="x"))["month_reports"].get("2025-12"), without(report, "compressor_starts")),
+        "receipt: a bad comparison costs the comparison": (back("ledger", lambda m: m["month_reports"]["2025-12"][
+            "contract_comparison"].update(kwh="x"))["month_reports"].get("2025-12"),
+            without(report, "contract_comparison")),
+        "receipt: a stored receipt that is no mapping is dropped alone": (back("ledger", lambda m: m[
+            "month_reports"].update({"2025-11": [1]}))["month_reports"], led["month_reports"]),
+        "receipt: a bad reconciling line drops the receipt": (back("ledger", lambda m: m["month_reports"]["2025-12"][
+            "lines"]["spot"].update(kwh="x"))["month_reports"].get("2025-12"), None),
+        "book: a bad energy cell zeroes its pair, and the cheap share it splits goes with it": (back(
+            "ledger", lambda m: m["score_day"].update(kwh="x"))["score_day"],
+            {**without(book, "kwh_lo", "sek_lo"), "kwh": 0.0, "sek": 0.0}),
+        "book: a bad cheap-share cell drops that pair only": (back("ledger", lambda m: m["score_day"].update(
+            sek_lo="x"))["score_day"], without(book, "kwh_lo", "sek_lo")),
+        "book: a bad day keeps the free-day streak": (back("ledger", lambda m: m["score_day"].update(day="x"))[
+            "score_day"], {"free_streak": book["free_streak"]}),
+        "tiles: a bad override keeps its sibling": (back("ledger", lambda m: m["price_tiles"]["target_plus_1"][
+            "overrides"].update(target_temp="x"))["price_tiles"]["target_plus_1"].get("overrides"),
+            without(tile["overrides"], "target_temp")),
+        "price model: an unparseable day is dropped alone from either seen-set": (
+            (lambda after: [after["days_seen"], after["quarter_days_seen"]])(back("price_model", lambda m: (
+                m["days_seen"].append("x"), m["quarter_days_seen"].append(2)))),
+            [seeds["price_model"]["days_seen"], seeds["price_model"]["quarter_days_seen"]]),
+        "price model: a day the store's day domain refuses is dropped alone from either seen-set": (
+            (lambda after: [after["days_seen"], after["quarter_days_seen"]])(back("price_model", lambda m: (
+                m["days_seen"].extend(_A6_LOOSE_DAYS), m["quarter_days_seen"].extend(_A6_LOOSE_DAYS)))),
+            [seeds["price_model"]["days_seen"], seeds["price_model"]["quarter_days_seen"]]),
+        "price model: a refused day evicts no real day from a full seen-set": (
+            back("price_model", lambda m: m.update(days_seen=_A6_FULL_DAYS + _A6_LOOSE_DAYS))["days_seen"],
+            _A6_FULL_DAYS),
+        "comfort: an estimator reset keeps the history and its clock": (back("accuracy", lambda m: m["comfort"].update(
+            evidence="x"))["comfort"], reset),
+        "comfort: a bad history row is dropped alone": (back("accuracy", lambda m: m["comfort"]["history"].append(
+            row))["comfort"], comfort),
+        "away: an unreadable migration flag keeps the override": (without(back("away", lambda m: m.update(
+            migrated_helpers=None)), "migrated_helpers"), without(away, "migrated_helpers")),
+    }
+    absent = {
+        "ledger months": back("ledger", lambda m: m["ledger"].pop("months"))["ledger"].get("months"),
+        "month reports": back("ledger", lambda m: m.pop("month_reports")).get("month_reports"),
+        "score day": back("ledger", lambda m: m.pop("score_day")).get("score_day"),
+        "tile overrides": back("ledger", lambda m: m["price_tiles"]["target_plus_1"].pop("overrides"))[
+            "price_tiles"]["target_plus_1"].get("overrides"),
+        "fuse advice": back("ledger", lambda m: m.pop("fuse_advisor")).get("fuse_advisor"),
+        "days seen": back("price_model", lambda m: m.pop("days_seen")).get("days_seen"),
+        "comfort": back("accuracy", lambda m: m.pop("comfort")).get("comfort"),
+        "away override": back("away", lambda m: m.clear()),
+    }
+    return {"present": present, "absent": absent}
+
+
 def _domain_arm() -> None:
     import time
     from zoneinfo import ZoneInfo
@@ -2668,6 +2710,7 @@ def _domain_arm() -> None:
         cell_control = [r for r in _a6_cell_refusals(cell_out["cell"])
                         if r.startswith("accuracy:accuracy/draw/config/# ")]
         order_free = _a6_order_free_arm(seeds, savers)
+        kept = _a6_kept_arm(seeds, savers)
     finally:
         _dt_util.freeze(None)
         _dt_util.DEFAULT_TIME_ZONE = zone_before
@@ -2759,6 +2802,20 @@ def _domain_arm() -> None:
         f"refused={cell_control}",
     )
     _a6_order_free_checks(order_free)
+    wrong = {k: f"{got!r} != {want!r}" for k, (got, want) in kept["present"].items() if got != want}
+    R.check(
+        "a bad leaf in a populated store subtree costs only its own record through the real "
+        "loader: a ledger line or mean, a receipt field, a day-book pair, a tile override, a "
+        "seen day, the comfort estimator or a history row, the away flag (R11-SEAM-store-cells P2)",
+        len(kept["present"]) == 16 and not wrong,
+        f"wrong={wrong}",
+    )
+    print(f"  KEPT_ABSENT {kept['absent']}")
+    R.check(
+        "with each such subtree absent the load is what it was before the change (D12 null control)",
+        kept["absent"] == _A6_ABSENT,
+        f"absent={kept['absent']}",
+    )
     R.check(
         "every in-domain probe reaches live state (the out-probes are not vacuous)",
         not out["unreached"],
diff --git a/tests/golden/card_claimed_drift.txt b/tests/golden/card_claimed_drift.txt
index 9f42162c60..93b404bdbb 100644
--- a/tests/golden/card_claimed_drift.txt
+++ b/tests/golden/card_claimed_drift.txt
@@ -19,9 +19,9 @@
 #
 # The state names are the ones `node tests/card_drift.mjs --list` prints.
 #
-# claims-for: 10.3.0
+# claims-for: 10.3.1
 #
-# v10.3.0: Heat price per plan step, house-circuit flow meter, wood cost in the saving. The stamp empties the list; the
+# v10.3.1: Translations fi/nb/da, per-record store loaders, buffer naming, lower-floor learner gate. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index f82c340f53..9da76bf3ec 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -62,9 +62,9 @@
 # about one release's diff, it does not expire with the stamp and is not part
 # of the inherited-claims comparison.
 #
-# claims-for: 10.3.0
+# claims-for: 10.3.1
 #
-# v10.3.0: Heat price per plan step, house-circuit flow meter, wood cost in the saving. The stamp empties the list; the
+# v10.3.1: Translations fi/nb/da, per-record store loaders, buffer naming, lower-floor learner gate. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index f85c8ba2ae..6761861e78 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -6044,7 +6044,8 @@ class _MsvOverrideHost:
 
 
 def _msv_probe(value):
-    return _MsvOverrideHost().read(SimpleNamespace(ok=True, value=value, stale=False, problem=None))
+    # A unitless probe: InputReading carries the state's unit (#4001), absent here.
+    return _MsvOverrideHost().read(SimpleNamespace(ok=True, value=value, stale=False, problem=None, unit=None))
 
 
 def _pin_msv_03186ecd():
diff --git a/tests/mutation_ledger/killed_by/away.py/restore_override.BOOLOP.ad35d4d6.json b/tests/mutation_ledger/killed_by/away.py/restore_override.BOOLOP.ad35d4d6.json
new file mode 100644
index 0000000000..b97754a67e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/away.py/restore_override.BOOLOP.ad35d4d6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/away.py:restore_override BOOLOP ad35d4d6",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "    unreadable = raw is not None and not isinstance(raw.get(\"migrated_helpers\", False), bool)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`unreadable = raw is not None or not isinstance(raw.get(\"migrated_helpers\", False), bool)`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/away.py/restore_override.GUARD_OFF.d95508ca.json b/tests/mutation_ledger/killed_by/away.py/restore_override.GUARD_OFF.d95508ca.json
new file mode 100644
index 0000000000..a573b672b7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/away.py/restore_override.GUARD_OFF.d95508ca.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/away.py:restore_override GUARD_OFF d95508ca",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "        if unreadable:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_learning.py/ComfortLearner.from_dict.CLAMP_DROP.a5c13a1f.json b/tests/mutation_ledger/killed_by/comfort_learning.py/ComfortLearner.from_dict.CLAMP_DROP.a5c13a1f.json
new file mode 100644
index 0000000000..09fc25e6b9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_learning.py/ComfortLearner.from_dict.CLAMP_DROP.a5c13a1f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner.from_dict CLAMP_DROP a5c13a1f",
+  "killed_by": "tests/features.py",
+  "old": "            overrides = max(0, int(data.get(\"overrides\", 0)))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`overrides = (0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_learning.py/ComfortLearner.from_dict.CLAMP_DROP.aab481b6.json b/tests/mutation_ledger/killed_by/comfort_learning.py/ComfortLearner.from_dict.CLAMP_DROP.aab481b6.json
deleted file mode 100644
index 4456200ece..0000000000
--- a/tests/mutation_ledger/killed_by/comfort_learning.py/ComfortLearner.from_dict.CLAMP_DROP.aab481b6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner.from_dict CLAMP_DROP aab481b6",
-  "killed_by": "tests/features.py",
-  "old": "            learner.overrides = max(0, int(data.get(\"overrides\", 0)))",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against a15e3e33507bde9e566858ce32b2ded840edfa02: CLAMP_DROP (`learner.overrides = (0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/comfort_learning.py/_readable_row.GUARD_OFF.c7c718f4.json b/tests/mutation_ledger/killed_by/comfort_learning.py/_readable_row.GUARD_OFF.c7c718f4.json
new file mode 100644
index 0000000000..4f061113e7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_learning.py/_readable_row.GUARD_OFF.c7c718f4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_learning.py:_readable_row GUARD_OFF c7c718f4",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "    if not isinstance(row, dict) or stored_instant(row.get(\"t\")) is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_load_ledger.BOOLOP.ac113772.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_load_ledger.BOOLOP.ac113772.json
deleted file mode 100644
index 9d50440539..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_load_ledger.BOOLOP.ac113772.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_load_ledger BOOLOP ac113772",
-  "killed_by": "tests/finite_boundary.py",
-  "old": "                    if isinstance(value, dict) and admitted(\"ledger\", {\"month_reports\": {key: value}})",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if isinstance(value, dict) or admitted(\"ledger\", {\"month_reports\": {key: value}})`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_load_ledger.GUARD_OFF.0389241b.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_load_ledger.GUARD_OFF.0389241b.json
new file mode 100644
index 0000000000..d48587d34c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_load_ledger.GUARD_OFF.0389241b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_load_ledger GUARD_OFF 0389241b",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "            if book is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_load_ledger.GUARD_OFF.3d8e3d21.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_load_ledger.GUARD_OFF.3d8e3d21.json
deleted file mode 100644
index 1c095fbba6..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_load_ledger.GUARD_OFF.3d8e3d21.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_load_ledger GUARD_OFF 3d8e3d21",
-  "killed_by": "tests/features.py",
-  "old": "                    if admitted(\"ledger\", {\"score_day\": cleaned}):  # finite, and in its domain",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:  # finite, and in its domain`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_load_ledger.GUARD_OFF.4af8029d.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_load_ledger.GUARD_OFF.4af8029d.json
deleted file mode 100644
index 9f3d81efec..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._async_load_ledger.GUARD_OFF.4af8029d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_load_ledger GUARD_OFF 4af8029d",
-  "killed_by": "tests/features.py",
-  "old": "            if isinstance(day, dict):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.CMP_BOUND.03186ecd.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.CMP_BOUND.03186ecd.json
deleted file mode 100644
index 57b847d5fb..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.CMP_BOUND.03186ecd.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override CMP_BOUND 03186ecd",
-  "killed_by": "tests/guard_pins.py",
-  "old": "            return probe.value > 30.0",
-  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`return probe.value >= 30.0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.03186ecd.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.03186ecd.json
deleted file mode 100644
index 7f1424a60a..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.03186ecd.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override RETURN_DEL 03186ecd",
-  "killed_by": "tests/features.py",
-  "old": "            return probe.value > 30.0",
-  "reason": "Recorded by `mutation_table.py --drain` against 1005e27a6fe2b60ded9fa530e03513c5c35c4ead: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.37e57468.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.37e57468.json
new file mode 100644
index 0000000000..1a14da4e74
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._external_heat_override.RETURN_DEL.37e57468.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._external_heat_override RETURN_DEL 37e57468",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            return extheat.reading_of(probe.value, probe.unit)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/driving_grade.py/stored_book.GUARD_OFF.4c4e1ce4.json b/tests/mutation_ledger/killed_by/driving_grade.py/stored_book.GUARD_OFF.4c4e1ce4.json
new file mode 100644
index 0000000000..e156839fcc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/driving_grade.py/stored_book.GUARD_OFF.4c4e1ce4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/driving_grade.py:stored_book GUARD_OFF 4c4e1ce4",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "    if \"day\" not in day or not admit(stamp := {\"day\": str(day[\"day\"])}):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/driving_grade.py/stored_book.GUARD_OFF.4f119e66.json b/tests/mutation_ledger/killed_by/driving_grade.py/stored_book.GUARD_OFF.4f119e66.json
new file mode 100644
index 0000000000..55bcded948
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/driving_grade.py/stored_book.GUARD_OFF.4f119e66.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/driving_grade.py:stored_book GUARD_OFF 4f119e66",
+  "killed_by": "tests/features.py",
+  "old": "    if not isinstance(day, Mapping):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/driving_grade.py/stored_book.record.RETURN_DEL.3c631d16.json b/tests/mutation_ledger/killed_by/driving_grade.py/stored_book.record.RETURN_DEL.3c631d16.json
new file mode 100644
index 0000000000..0f476132ba
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/driving_grade.py/stored_book.record.RETURN_DEL.3c631d16.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/driving_grade.py:stored_book.record RETURN_DEL 3c631d16",
+  "killed_by": "tests/features.py",
+  "old": "        return part if admit(part) else absent  # finite, and in its domain",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/@module.CONST.906f4225.json b/tests/mutation_ledger/killed_by/external_heat.py/@module.CONST.906f4225.json
new file mode 100644
index 0000000000..6ee198bc87
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/@module.CONST.906f4225.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:<module> CONST 906f4225",
+  "killed_by": "tests/features_inputs.py",
+  "old": "EXTERNAL_HEAT_POWER_ON_KW = 0.1",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`EXTERNAL_HEAT_POWER_ON_KW = 0.2`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/@module.CONST.def04d54.json b/tests/mutation_ledger/killed_by/external_heat.py/@module.CONST.def04d54.json
new file mode 100644
index 0000000000..1f4f904023
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/@module.CONST.def04d54.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:<module> CONST def04d54",
+  "killed_by": "tests/features_inputs.py",
+  "old": "EXTERNAL_HEAT_FLUE_ON_C = 30.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`EXTERNAL_HEAT_FLUE_ON_C = 60.0`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.3fc6034a.json b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.3fc6034a.json
new file mode 100644
index 0000000000..e5a1c8dcf2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.3fc6034a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:reading_of CMP_BOUND 3fc6034a",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return None if kw is None else kw > EXTERNAL_HEAT_POWER_ON_KW",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return None if kw is None else kw >= EXTERNAL_HEAT_POWER_ON_KW`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.4781c238.json b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.4781c238.json
new file mode 100644
index 0000000000..de6e2a1f10
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.4781c238.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:reading_of CMP_BOUND 4781c238",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return value > EXTERNAL_HEAT_FLUE_ON_C",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return value >= EXTERNAL_HEAT_FLUE_ON_C`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.4e800cb5.json b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.4e800cb5.json
new file mode 100644
index 0000000000..d02285903d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.CMP_BOUND.4e800cb5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:reading_of CMP_BOUND 4e800cb5",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return value == 1.0 or value > EXTERNAL_HEAT_FLUE_ON_C",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return value == 1.0 or value >= EXTERNAL_HEAT_FLUE_ON_C`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/reading_of.GUARD_OFF.42c522d6.json b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.GUARD_OFF.42c522d6.json
new file mode 100644
index 0000000000..02a8cfd42e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.GUARD_OFF.42c522d6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:reading_of GUARD_OFF 42c522d6",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if (unit := str(unit).strip()) in TEMPERATURE_UNIT_TO_C:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/reading_of.GUARD_OFF.b46fca00.json b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.GUARD_OFF.b46fca00.json
new file mode 100644
index 0000000000..f162764fe6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.GUARD_OFF.b46fca00.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:reading_of GUARD_OFF b46fca00",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if unit is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/reading_of.RETURN_DEL.3fc6034a.json b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.RETURN_DEL.3fc6034a.json
new file mode 100644
index 0000000000..af9f15689c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/reading_of.RETURN_DEL.3fc6034a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:reading_of RETURN_DEL 3fc6034a",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return None if kw is None else kw > EXTERNAL_HEAT_POWER_ON_KW",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read.GUARD_OFF.8dc5d39f.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read.GUARD_OFF.8dc5d39f.json
new file mode 100644
index 0000000000..9d926e5a63
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read.GUARD_OFF.8dc5d39f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader.read GUARD_OFF 8dc5d39f",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if not plausible_c(key, value, reading.unit):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read.GUARD_OFF.b6cd6584.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read.GUARD_OFF.b6cd6584.json
deleted file mode 100644
index bb60905242..0000000000
--- a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read.GUARD_OFF.b6cd6584.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader.read GUARD_OFF b6cd6584",
-  "killed_by": "tests/features.py",
-  "old": "        if not plausible_c(key, value):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 48b696c19761a7f5f0a440891a932c87fa509515: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/plausible_c.CMP_BOUND.d91c5456.json b/tests/mutation_ledger/killed_by/inputs.py/plausible_c.CMP_BOUND.d91c5456.json
new file mode 100644
index 0000000000..2931e1f9e0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/plausible_c.CMP_BOUND.d91c5456.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:plausible_c CMP_BOUND d91c5456",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return window[0] <= value_c <= window[1]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return window[0] < value_c <= window[1]`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/plausible_c.GUARD_OFF.efb48170.json b/tests/mutation_ledger/killed_by/inputs.py/plausible_c.GUARD_OFF.efb48170.json
new file mode 100644
index 0000000000..38561f8386
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/plausible_c.GUARD_OFF.efb48170.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:plausible_c GUARD_OFF efb48170",
+  "killed_by": "tests/debug_collect.py",
+  "old": "    if window is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/plausible_c.RETURN_DEL.a1129fb0.json b/tests/mutation_ledger/killed_by/inputs.py/plausible_c.RETURN_DEL.a1129fb0.json
deleted file mode 100644
index c328154c1e..0000000000
--- a/tests/mutation_ledger/killed_by/inputs.py/plausible_c.RETURN_DEL.a1129fb0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:plausible_c RETURN_DEL a1129fb0",
-  "killed_by": "tests/features.py",
-  "old": "    return window is None or window[0] <= value_c <= window[1]",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 48b696c19761a7f5f0a440891a932c87fa509515: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=16."
-}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/plausible_c.RETURN_DEL.d91c5456.json b/tests/mutation_ledger/killed_by/inputs.py/plausible_c.RETURN_DEL.d91c5456.json
new file mode 100644
index 0000000000..ddcb6f2aa1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/plausible_c.RETURN_DEL.d91c5456.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:plausible_c RETURN_DEL d91c5456",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return window[0] <= value_c <= window[1]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/_clean_month.CMP_BOUND.06dc2fd2.json b/tests/mutation_ledger/killed_by/ledger.py/_clean_month.CMP_BOUND.06dc2fd2.json
deleted file mode 100644
index 2fa770b593..0000000000
--- a/tests/mutation_ledger/killed_by/ledger.py/_clean_month.CMP_BOUND.06dc2fd2.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/ledger.py:_clean_month CMP_BOUND 06dc2fd2",
-  "killed_by": "tests/features.py",
-  "old": "                for name, e in meta.items() if int(_leaf(e[\"count\"])) >= 1  # the first fold writes 1",
-  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`for name, e in meta.items() if int(_leaf(e[\"count\"])) > 1  # the first fold writes 1`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
-}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/_clean_month.RETURN_DEL.5bd29ec4.json b/tests/mutation_ledger/killed_by/ledger.py/_clean_month.RETURN_DEL.5bd29ec4.json
new file mode 100644
index 0000000000..b1afc09663
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/_clean_month.RETURN_DEL.5bd29ec4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:_clean_month RETURN_DEL 5bd29ec4",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "    return {\"lines\": kept_lines, \"meta\": kept_meta}, dropped",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/_mean.CMP_BOUND.a9af2d38.json b/tests/mutation_ledger/killed_by/ledger.py/_mean.CMP_BOUND.a9af2d38.json
new file mode 100644
index 0000000000..4007b23289
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/_mean.CMP_BOUND.a9af2d38.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:_mean CMP_BOUND a9af2d38",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "    return mean if mean[\"count\"] >= 1 else None  # the first fold writes 1",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return mean if mean[\"count\"] > 1 else None  # the first fold writes 1`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/_mean.RETURN_DEL.a9af2d38.json b/tests/mutation_ledger/killed_by/ledger.py/_mean.RETURN_DEL.a9af2d38.json
new file mode 100644
index 0000000000..098cb4b0b6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/_mean.RETURN_DEL.a9af2d38.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:_mean RETURN_DEL a9af2d38",
+  "killed_by": "tests/features.py",
+  "old": "    return mean if mean[\"count\"] >= 1 else None  # the first fold writes 1",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/stored_reports.BOOLOP.fa021cfa.json b/tests/mutation_ledger/killed_by/ledger.py/stored_reports.BOOLOP.fa021cfa.json
new file mode 100644
index 0000000000..be2a9561d9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/stored_reports.BOOLOP.fa021cfa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:stored_reports BOOLOP fa021cfa",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "            rest = {k: v for k, v in report.items() if k not in core and admit(key, {k: v})}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`rest = {k: v for k, v in report.items() if k not in core or admit(key, {k: v})}`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/stored_reports.GUARD_OFF.b579c0db.json b/tests/mutation_ledger/killed_by/ledger.py/stored_reports.GUARD_OFF.b579c0db.json
new file mode 100644
index 0000000000..a0a94d3bd9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/stored_reports.GUARD_OFF.b579c0db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:stored_reports GUARD_OFF b579c0db",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "        if not isinstance(report, dict):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/stored_reports.GUARD_OFF.de0c6d1e.json b/tests/mutation_ledger/killed_by/ledger.py/stored_reports.GUARD_OFF.de0c6d1e.json
new file mode 100644
index 0000000000..f6537c62df
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/stored_reports.GUARD_OFF.de0c6d1e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:stored_reports GUARD_OFF de0c6d1e",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "        if admit(key, core):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/stored_reports.RETURN_DEL.a8227ccf.json b/tests/mutation_ledger/killed_by/ledger.py/stored_reports.RETURN_DEL.a8227ccf.json
new file mode 100644
index 0000000000..cc31095683
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/stored_reports.RETURN_DEL.a8227ccf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:stored_reports RETURN_DEL a8227ccf",
+  "killed_by": "tests/features.py",
+  "old": "    return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._cost_terms_batch.GUARD_OFF.563cd0fa.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._cost_terms_batch.GUARD_OFF.563cd0fa.json
new file mode 100644
index 0000000000..a51739a290
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._cost_terms_batch.GUARD_OFF.563cd0fa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._cost_terms_batch GUARD_OFF 563cd0fa",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if fuel_cost_of is not None:  # per row, the scalar objective's own function (#4001)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:  # per row, the scalar objective's own function (#4001)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_objectives.objective.GUARD_OFF.8cee9784.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_objectives.objective.GUARD_OFF.8cee9784.json
new file mode 100644
index 0000000000..a26f931922
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._solve_objectives.objective.GUARD_OFF.8cee9784.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._solve_objectives.objective GUARD_OFF 8cee9784",
+  "killed_by": "tests/features_plan.py",
+  "old": "            if fuel_cost_of is not None:  # inside the objective both arms score (#4001)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:  # inside the objective both arms score (#4001)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._terminal_cost.GUARD_OFF.6173e994.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._terminal_cost.GUARD_OFF.6173e994.json
new file mode 100644
index 0000000000..1d97368df2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._terminal_cost.GUARD_OFF.6173e994.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._terminal_cost GUARD_OFF 6173e994",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if source_price is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_source_capped.CLAMP_DROP.0ebbb5cf.json b/tests/mutation_ledger/killed_by/optimizer.py/_source_capped.CLAMP_DROP.0ebbb5cf.json
new file mode 100644
index 0000000000..b1b89a77b2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_source_capped.CLAMP_DROP.0ebbb5cf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_source_capped CLAMP_DROP 0ebbb5cf",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return min(row_cost(values), source_price * sum(values))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (row_cost(values))`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_source_capped.RETURN_DEL.0ebbb5cf.json b/tests/mutation_ledger/killed_by/optimizer.py/_source_capped.RETURN_DEL.0ebbb5cf.json
new file mode 100644
index 0000000000..16bc2982ba
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_source_capped.RETURN_DEL.0ebbb5cf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_source_capped RETURN_DEL 0ebbb5cf",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return min(row_cost(values), source_price * sum(values))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/price_model.py/is_iso_day.BOOLOP.1e8fe7c8.json b/tests/mutation_ledger/killed_by/price_model.py/is_iso_day.BOOLOP.1e8fe7c8.json
new file mode 100644
index 0000000000..27a23f9200
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_model.py/is_iso_day.BOOLOP.1e8fe7c8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_model.py:is_iso_day BOOLOP 1e8fe7c8",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return isinstance(value, str) or date.fromisoformat(value).isoformat() == value`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/price_tiles.py/_overrides.GUARD_OFF.5dfb6351.json b/tests/mutation_ledger/killed_by/price_tiles.py/_overrides.GUARD_OFF.5dfb6351.json
new file mode 100644
index 0000000000..6ab4be5b26
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_tiles.py/_overrides.GUARD_OFF.5dfb6351.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_tiles.py:_overrides GUARD_OFF 5dfb6351",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "    if not isinstance(raw, Mapping):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/price_tiles.py/_overrides.RETURN_DEL.07c15a8b.json b/tests/mutation_ledger/killed_by/price_tiles.py/_overrides.RETURN_DEL.07c15a8b.json
new file mode 100644
index 0000000000..8f124fc966
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_tiles.py/_overrides.RETURN_DEL.07c15a8b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_tiles.py:_overrides RETURN_DEL 07c15a8b",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "    return {\"overrides\": {k: v for k, v in raw.items() if admit(name, {\"overrides\": {k: v}})}}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/price_tiles.py/restore.BOOLOP.0d35eccc.json b/tests/mutation_ledger/killed_by/price_tiles.py/restore.BOOLOP.0d35eccc.json
deleted file mode 100644
index a3256364b4..0000000000
--- a/tests/mutation_ledger/killed_by/price_tiles.py/restore.BOOLOP.0d35eccc.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/price_tiles.py:restore BOOLOP 0d35eccc",
-  "killed_by": "tests/features.py",
-  "old": "        kept = {k: v for k, v in tile.items() if k != \"days\" and admit(name, {k: v})}",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against e7c664856776542bf60bd770c98aba1eaadb4041: BOOLOP (`kept = {k: v for k, v in tile.items() if k != \"days\" or admit(name, {k: v})}`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/price_tiles.py/restore.BOOLOP.727b6b12.json b/tests/mutation_ledger/killed_by/price_tiles.py/restore.BOOLOP.727b6b12.json
new file mode 100644
index 0000000000..61eb87fdb9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/price_tiles.py/restore.BOOLOP.727b6b12.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/price_tiles.py:restore BOOLOP 727b6b12",
+  "killed_by": "tests/features.py",
+  "old": "        kept = {k: v for k, v in tile.items() if k not in (\"days\", \"overrides\") and admit(name, {k: v})}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`kept = {k: v for k, v in tile.items() if k not in (\"days\", \"overrides\") or admit(name, {k: v})}`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/silent_mode.py/caps.CMP_BOUND.c6a6886c.json b/tests/mutation_ledger/killed_by/silent_mode.py/caps.CMP_BOUND.c6a6886c.json
new file mode 100644
index 0000000000..3af0281faa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/silent_mode.py/caps.CMP_BOUND.c6a6886c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/silent_mode.py:caps CMP_BOUND c6a6886c",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if fraction >= 1.0 or p_max <= 0.0 or n_steps <= 0:",
+  "reason": "Pinned by hand (R11-MUTPIN-silent-mode): each moved bound (`fraction > 1.0`, `p_max < 0.0`, `n_steps < 0`) builds the step grid on its boundary case, where the guard returns first. Proof: tools/audit/seat/mutant_run.py --probe with tests/features_plan.py as the killing command: killed by its check 'on each bound of the first guard caps returns None before building the step grid' (section R11-MUTPIN-silent-mode), which spies on utc_step_starts; the same check passes unmutated."
+}
diff --git a/tests/mutation_ledger/killed_by/silent_mode.py/caps.GUARD_OFF.c6a6886c.json b/tests/mutation_ledger/killed_by/silent_mode.py/caps.GUARD_OFF.c6a6886c.json
new file mode 100644
index 0000000000..154dfccbd5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/silent_mode.py/caps.GUARD_OFF.c6a6886c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/silent_mode.py:caps GUARD_OFF c6a6886c",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if fraction >= 1.0 or p_max <= 0.0 or n_steps <= 0:",
+  "reason": "Pinned by hand (R11-MUTPIN-silent-mode): `if False:` builds the step grid on every boundary case and raises ValueError from np.full on the -1-step horizon. Proof: tools/audit/seat/mutant_run.py --probe with tests/features_plan.py as the killing command: killed by its check 'on each bound of the first guard caps returns None before building the step grid' (section R11-MUTPIN-silent-mode), which spies on utc_step_starts; the same check passes unmutated."
+}
diff --git a/tests/mutation_ledger/killed_by/store.py/@module.BOOLOP.5a80543e.json b/tests/mutation_ledger/killed_by/store.py/@module.BOOLOP.5a80543e.json
deleted file mode 100644
index 9f5fc1a781..0000000000
--- a/tests/mutation_ledger/killed_by/store.py/@module.BOOLOP.5a80543e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/store.py:<module> BOOLOP 5a80543e",
-  "killed_by": "tests/finite_boundary.py",
-  "old": "    \"day\": lambda v, d: len(str(v)) == 10 and _parses(v, date.fromisoformat, 10),",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against a15e3e33507bde9e566858ce32b2ded840edfa02: BOOLOP (`\"day\": lambda v, d: len(str(v)) == 10 or _parses(v, date.fromisoformat, 10),`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/end_price.CMP_BOUND.710d3d6c.json b/tests/mutation_ledger/killed_by/valve_store.py/end_price.CMP_BOUND.710d3d6c.json
new file mode 100644
index 0000000000..e8d6e5d074
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/end_price.CMP_BOUND.710d3d6c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:end_price CMP_BOUND 710d3d6c",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if series is None or cost is None or not series.capacity_kw[-1] > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if series is None or cost is None or not series.capacity_kw[-1] >= 0.0:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/end_price.GUARD_OFF.710d3d6c.json b/tests/mutation_ledger/killed_by/valve_store.py/end_price.GUARD_OFF.710d3d6c.json
new file mode 100644
index 0000000000..a6a768e8da
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/end_price.GUARD_OFF.710d3d6c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:end_price GUARD_OFF 710d3d6c",
+  "killed_by": "tests/stress.py",
+  "old": "    if series is None or cost is None or not series.capacity_kw[-1] > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/stress.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/end_price.RETURN_DEL.05abe6bc.json b/tests/mutation_ledger/killed_by/valve_store.py/end_price.RETURN_DEL.05abe6bc.json
new file mode 100644
index 0000000000..a57b66fe8d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/end_price.RETURN_DEL.05abe6bc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:end_price RETURN_DEL 05abe6bc",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return float(cost[-1])",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/fuel_cost.RETURN_DEL.bb9bf013.json b/tests/mutation_ledger/killed_by/valve_store.py/fuel_cost.RETURN_DEL.bb9bf013.json
new file mode 100644
index 0000000000..8fed5af026
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/fuel_cost.RETURN_DEL.bb9bf013.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:fuel_cost RETURN_DEL bb9bf013",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return math.fsum((cost * source_kw).tolist()) * dt",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/fuel_report.GUARD_OFF.93075538.json b/tests/mutation_ledger/killed_by/valve_store.py/fuel_report.GUARD_OFF.93075538.json
new file mode 100644
index 0000000000..4e6d2045c4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/fuel_report.GUARD_OFF.93075538.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:fuel_report GUARD_OFF 93075538",
+  "killed_by": "tests/plan_view.py",
+  "old": "    if cost is None or source_kw is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/fuel_report.RETURN_DEL.04693fa0.json b/tests/mutation_ledger/killed_by/valve_store.py/fuel_report.RETURN_DEL.04693fa0.json
new file mode 100644
index 0000000000..e86e39cdbd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/fuel_report.RETURN_DEL.04693fa0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:fuel_report RETURN_DEL 04693fa0",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return source_kw.tolist(), fuel_cost(cost, source_kw, dt)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CLAMP_DROP.01e53016.json b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CLAMP_DROP.01e53016.json
new file mode 100644
index 0000000000..5d0a12b1da
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CLAMP_DROP.01e53016.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:priced_source CLAMP_DROP 01e53016",
+  "killed_by": "tests/features_plan.py",
+  "old": "    cap = np.clip(np.asarray(series.capacity_kw, dtype=float), 0.0, None)[:n_steps]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`cap = (np.asarray(series.capacity_kw, dtype=float))[:n_steps]`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CMP_BOUND.4821f141.json b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CMP_BOUND.4821f141.json
new file mode 100644
index 0000000000..a9f1999418
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CMP_BOUND.4821f141.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:priced_source CMP_BOUND 4821f141",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not np.any(capacity > 0.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not np.any(capacity >= 0.0):`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CMP_BOUND.9eed542e.json b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CMP_BOUND.9eed542e.json
new file mode 100644
index 0000000000..55d94ce6ce
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.CMP_BOUND.9eed542e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:priced_source CMP_BOUND 9eed542e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    priced = np.isfinite(cost) & (cost >= 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`priced = np.isfinite(cost) & (cost > 0.0)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/priced_source.GUARD_OFF.4821f141.json b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.GUARD_OFF.4821f141.json
new file mode 100644
index 0000000000..96a99f6a44
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.GUARD_OFF.4821f141.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:priced_source GUARD_OFF 4821f141",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not np.any(capacity > 0.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/priced_source.GUARD_OFF.9d68c696.json b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.GUARD_OFF.9d68c696.json
new file mode 100644
index 0000000000..b5a29beb7c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.GUARD_OFF.9d68c696.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:priced_source GUARD_OFF 9d68c696",
+  "killed_by": "tests/stress.py",
+  "old": "    if series is None or cost is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/stress.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/priced_source.RETURN_DEL.45c7cf37.json b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.RETURN_DEL.45c7cf37.json
new file mode 100644
index 0000000000..3982434bda
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/priced_source.RETURN_DEL.45c7cf37.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:priced_source RETURN_DEL 45c7cf37",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return replace(series, capacity_kw=capacity), np.where(priced, cost, 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 4750580db5..3210ba44a8 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -12,11 +12,11 @@
  "import_cycle_modules": 0,
  "in_function_copies": 10,
  "max_cc": 44,
- "max_class_loc": 7582,
+ "max_class_loc": 7568,
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21547,
+ "module_excess_loc": 21584,
  "name_kept_members": 38,
  "recorded_at": "187d6b2cd1452ae5ebdc946817aab4b64d195fdd",
  "seam_cut_total": 415,

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
