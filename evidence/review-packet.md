# Review packet #4224
head: 72390eed4829a132586aa1f0c901f0d9cd72f9eb
base: 513331e0b9f0bf7a4113aa37904115286b43f188

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=149460624178 success
arch-score / arch-score id=149460180668 success
budget-raise-gate / budget-raise-gate id=149460181330 success
cancel-superseded id=149459357311 success
codeql id=149460123436 skipped
codeql / Analyze (actions) id=149460181242 success
codeql / Analyze (javascript-typescript) id=149460181151 success
codeql / Analyze (python) id=149460181217 success
gate id=149461501973 failure
governance id=149460122937 skipped
governance / env-matrix id=149460181407 in_progress
governance / instrument-self-tests id=149460181123 in_progress
governance / policy-docs id=149460181240 in_progress
governance / record id=149460184420 skipped
governance / wave-script id=149460181067 success
hassfest id=149460122613 skipped
hassfest / hassfest id=149460180831 success
kernel-points id=149460184484 skipped
pr-contract id=149461504296 skipped
prelude id=149459356660 success
sweep-self id=149464341036 skipped
tests id=149460122878 skipped
tests / arch-instrument id=149460854535 in_progress
tests / briefs id=149460181071 success
tests / browser id=149460854486 in_progress
tests / closure-scope id=149460181119 success
tests / closures id=149460854834 queued
tests / coverage id=149460854403 in_progress
tests / fast (3.14, 1/4) id=149460854637 in_progress
tests / fast (3.14, 2/4) id=149460854658 in_progress
tests / fast (3.14, 3/4) id=149460854499 queued
tests / fast (3.14, 4/4) id=149460854482 in_progress
tests / mutation id=149460180938 in_progress
tests / nightly-ha id=149460858289 skipped
tests / nightly-status id=149460180861 failure
tests / replay id=149460854593 in_progress
tests / typing id=149460854633 in_progress
validate id=149460125013 skipped
validate / validate-hacs id=149460181191 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4224's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
structure: tests/structure.py refuses the head merged with main: head does not merge cleanly with origin/main: ['100644 5c0efc5bfa9d0bb7c52c8d83ff6dfd43aca14f97 1\ttests/closure.py', '100644 e1e29af7028f2b96f83e215fb9350507b83986da 2\ttests/closure.py']
required-red: required context `gate` concluded failure at 72390eed4829a132586aa1f0c901f0d9cd72f9eb (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4224's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 149460181123: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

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


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/dhw_approach.py b/custom_components/heatpump_optimizer/dhw_approach.py
new file mode 100644
index 0000000000..c3139fc5af
--- /dev/null
+++ b/custom_components/heatpump_optimizer/dhw_approach.py
@@ -0,0 +1,165 @@
+"""The hot-water approach learned per install: minutes from a hot-water entry to supply above the tank.
+
+R11-OUTSIDE-DHW-APPROACH-LEARNER (design note d3 of the hot-water short-charge
+group; Bankaifan's 60 s series, #3529). On a pump entering hot water with its
+supply below the tank, the charge heats the tank sensor only once the supply
+passes it, so a hot-water leg served for the configured minimum can end
+before it does. The learned approach **raises** the hot-water leg minimum
+(``duty_legs.entry_rule``), never lowers it, and is capped at one plan step.
+It measures the approach to the tank sensor, not to delivered heat.
+
+Pure: no Home Assistant object. ``duty_switch`` hears the mode writes and
+passes, opens an :class:`Episode` and books its :class:`Approach` sample.
+
+**Estimate.** The product-limit (Kaplan-Meier) median over the last
+:data:`WINDOW` kept samples. A passed leg is an event at its approach. A leg
+left before the pass is right-censored at its duration. It is kept only where
+it ran at least the minimum served at its entry; a shorter one ended for
+another reason, and is tallied. The estimate needs :data:`GATE_KEPT` kept
+samples, and one pass until the install has once raised
+(:attr:`Approach.raised`, persisted). So censored evidence alone never raises
+a fresh install. Once raised, a window of legs cut at the learned minimum
+before the pass is the evidence the learner exists for. The window adapts: evicting a long pass lowers the
+estimate, so it is not monotone over time. A supply sensor that stops
+reporting below the tank reads as a long approach, bounded by the cap.
+"""
+from __future__ import annotations
+
+import math
+from dataclasses import dataclass
+from fractions import Fraction
+from datetime import datetime, timedelta
+from typing import Any, NamedTuple
+
+from .duty_legs import LEG_MIN_MAX_MINUTES
+
+#: Kept samples the estimate reads: the newest, the oldest evicted first.
+WINDOW = 10
+#: Kept samples below which the estimate is 0.
+GATE_KEPT = 3
+#: Load bounds: a duration or a tally past these was not written here.
+_MINUTES_MAX = 1440.0
+_TALLY_MAX = 10**9
+
+
+class Sample(NamedTuple):
+    """One kept leg: its minutes, whether the supply passed the tank, whether it was entered from a stop."""
+
+    minutes: float
+    passed: bool
+    from_stop: bool
+
+
+def km_median(samples: tuple[Sample, ...]) -> float:
+    """The product-limit median of ``samples``, passes as events, the rest right-censored.
+
+    The first pass time with survival below 0.5; at exactly 0.5 with a later
+    pass, the midpoint of the two; where survival never falls below 0.5, the
+    largest kept duration, a lower bound. No sample reads 0.
+    """
+    times = sorted({s.minutes for s in samples if s.passed})
+    survival, half = Fraction(1), Fraction(1, 2)  # exact: a count ratio meets 0.5 without rounding
+    for i, t in enumerate(times):
+        events = sum(1 for s in samples if s.passed and s.minutes == t)
+        survival *= 1 - Fraction(events, sum(1 for s in samples if s.minutes >= t))
+        if survival < half:
+            return t
+        if survival == half and i + 1 < len(times):
+            return (t + times[i + 1]) / 2.0
+    return max((s.minutes for s in samples), default=0.0)
+
+
+def estimate(samples: tuple[Sample, ...], raised: bool) -> float:
+    """The learned approach in ``[0, LEG_MIN_MAX_MINUTES]``; 0 below the gate."""
+    if len(samples) < GATE_KEPT or not (raised or any(s.passed for s in samples)):
+        return 0.0
+    return float(min(km_median(samples), LEG_MIN_MAX_MINUTES))
+
+
+@dataclass
+class Approach:
+    """One install's kept samples, its raised flag and the tally of legs ended short of their minimum."""
+
+    samples: tuple[Sample, ...] = ()
+    raised: bool = False
+    short: int = 0
+
+    @property
+    def minutes(self) -> float:
+        return estimate(self.samples, self.raised)
+
+    @property
+    def empty(self) -> bool:
+        return not (self.samples or self.raised or self.short)
+
+    def book_leg(self, minutes: float, passed: bool, from_stop: bool, served: float) -> None:
+        """Book one closed leg: a kept sample, or the tally of legs ended short of their minimum."""
+        if not passed and minutes < served:
+            self.short += 1
+            return
+        self.samples = (*self.samples, Sample(float(minutes), passed, from_stop))[-WINDOW:]
+        self.raised = self.raised or self.minutes > 0.0
+
+    def stored(self) -> dict[str, Any]:
+        return {"samples": [list(s) for s in self.samples], "raised": self.raised, "short": self.short}
+
+    @classmethod
+    def from_stored(cls, raw: Any) -> "Approach":
+        """The stored record, or an empty one on any shape or bound it could not have written."""
+        if raw is None or not (
+                isinstance(raw, dict) and set(raw) == {"samples", "raised", "short"}
+                and isinstance(raw["raised"], bool) and _tally(raw["short"])
+                and isinstance(raw["samples"], list) and len(raw["samples"]) <= WINDOW
+                and all(_sample(s) for s in raw["samples"])):
+            return cls()
+        return cls(tuple(Sample(float(m), p, f) for m, p, f in raw["samples"]), raw["raised"], raw["short"])
+
+
+def _tally(value: Any) -> bool:
+    return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= _TALLY_MAX
+
+
+def _sample(row: Any) -> bool:
+    return (isinstance(row, list) and len(row) == 3 and isinstance(row[0], (int, float))
+            and not isinstance(row[0], bool) and math.isfinite(row[0]) and 0.0 < row[0] <= _MINUTES_MAX
+            and isinstance(row[1], bool) and isinstance(row[2], bool))
+
+
+@dataclass(frozen=True)
+class Episode:
+    """An open hot-water leg: its entry, whether from a stop, and the minimum it was served."""
+
+    at: datetime
+    from_stop: bool
+    served: float
+
+
+def source_stamp(when: datetime, age_minutes: float | None, polls: bool) -> datetime | None:
+    """When a reading was taken: a polling source's report, an on-change source's held value now.
+
+    A source never seen re-reporting sends only changes, so its held value is
+    current at ``when``. An age ahead of the reading clock is unknowable.
+    """
+    if not polls:
+        return when
+    if age_minutes is None or not math.isfinite(age_minutes) or age_minutes < 0.0:
+        return None
+    return when - timedelta(minutes=age_minutes)
+
+
+def passed_minutes(ep: Episode, when: datetime, supply: tuple[float | None, float | None, bool],
+                   tank: tuple[float | None, float | None, bool]) -> float | None:
+    """Minutes from the entry to the comparison closing ``ep`` passed, or ``None``.
+
+    ``supply`` and ``tank`` are each ``(°C, age minutes, seen polling)``. The
+    comparison is stamped at the later of the two readings' stamps; one
+    stamped at or before the entry is not a close, whatever its values.
+    """
+    supply_c, tank_c = supply[0], tank[0]
+    if supply_c is None or tank_c is None or supply_c <= tank_c:
+        return None
+    supply_at, tank_at = source_stamp(when, supply[1], supply[2]), source_stamp(when, tank[1], tank[2])
+    if supply_at is None or tank_at is None:
+        return None
+    minutes = (max(supply_at, tank_at) - ep.at).total_seconds() / 60.0
+    return minutes if minutes > 0.0 else None
diff --git a/custom_components/heatpump_optimizer/duty_legs.py b/custom_components/heatpump_optimizer/duty_legs.py
index 92526d3841..5121631637 100644
--- a/custom_components/heatpump_optimizer/duty_legs.py
+++ b/custom_components/heatpump_optimizer/duty_legs.py
@@ -100,16 +100,19 @@ def leg_rule(
     return LegRule(first, off_seconds[into] / 60.0 if stops[into] else None)
 
 
-def entry_rule(split: LegRule, cfg: Any, before: int, stopped: bool) -> LegRule:
+def entry_rule(split: LegRule, cfg: Any, before: int, stopped: bool, approach: float = 0.0) -> LegRule:
     """``split`` with the entry's minimum legs, ``before``, the leg the pump is in as the plan starts, and ``stopped``.
 
     The one reading of ``cfg.mode_leg_heat_min_minutes`` and
     ``cfg.mode_leg_dhw_min_minutes`` the arbiter (``duty_switch.leg_rule``)
     and the planner (``optimizer._leg_rule``) share, so the legs a solve
-    prices are the legs the arbiter serves.
+    prices are the legs the arbiter serves. ``approach``, the learned
+    hot-water approach (``dhw_approach``), only raises a hot-water minimum
+    that is on.
     """
+    dhw_min = leg_minimum(cfg.mode_leg_dhw_min_minutes)
     return split._replace(heat_min=leg_minimum(cfg.mode_leg_heat_min_minutes),
-                          dhw_min=leg_minimum(cfg.mode_leg_dhw_min_minutes), before=before,
+                          dhw_min=leg_minimum(max(dhw_min, approach)) if dhw_min > 0.0 else 0.0, before=before,
                           stopped=bool(stopped))
 
 
diff --git a/custom_components/heatpump_optimizer/duty_switch.py b/custom_components/heatpump_optimizer/duty_switch.py
index ee7c1ee406..cb5001b3cb 100644
--- a/custom_components/heatpump_optimizer/duty_switch.py
+++ b/custom_components/heatpump_optimizer/duty_switch.py
@@ -56,8 +56,9 @@ from weakref import WeakKeyDictionary
 
 from homeassistant.util import dt as dt_util
 
-from . import duty_legs, pump_mode, pump_signals, running_signal
-from .const import DOMAIN
+from . import dhw_approach, duty_legs, pump_mode, pump_signals, running_signal
+from .const import CONF_DHW_TEMP_ENTITY, CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, DOMAIN
+from .inputs import source_polls
 from .drift import stored_instant, utc_elapsed_seconds
 from .store import QuarantiningStore, save_held
 from .thermal_model import planned_draw_runs
@@ -140,6 +141,23 @@ class SwitchContext:
     target_demand: bool = False
     plan_stays: bool = False
 
+    #: The hot-water approach's readings (:func:`approach_inputs`): supply and
+    #: tank in °C, each with its age and whether its source was seen polling,
+    #: and whether a combi store is active.
+    supply_c: float | None = None
+    supply_age_min: float | None = None
+    supply_polls: bool = False
+    tank_c: float | None = None
+    tank_age_min: float | None = None
+    tank_polls: bool = False
+    combi: bool = False
+
+    def approach_void(self) -> bool:
+        """Whether a hot-water approach episode is dropped: :meth:`void_cause`
+        but the power-feedback loop, which moves the space target and not a
+        hot-water leg's supply, or a combi store."""
+        return self.combi or self.void_cause() not in (None, "feedback_loop")
+
     def void_cause(self) -> str | None:
         """The first reading that could stop the compressor by itself."""
         causes = (
@@ -306,6 +324,7 @@ class DutySwitchLearner:
 
     directions: dict[str, Direction] = field(default_factory=lambda: {d: Direction() for d in DIRECTIONS})
     episode: Episode | None = None
+    approach: dhw_approach.Approach = field(default_factory=dhw_approach.Approach)
 
     def mode_write(self, when: datetime, old: Any, new: Any, running: bool, ctx: SwitchContext) -> bool:
         """A mode write landed: it ends an open episode, and may open one.
@@ -401,6 +420,9 @@ class DutySwitchLearner:
                 "span_days": d.span_days,
             }
             out.update({f"duty_switch_{name}_{key}": value for key, value in row.items() if value is not None})
+        if not self.approach.empty:
+            out.update(dhw_approach_minutes=round(self.approach.minutes, 2),
+                       dhw_approach_kept=len(self.approach.samples), dhw_approach_short=self.approach.short)
         return out
 
     def planner_pairs(self) -> tuple[tuple[float, float], tuple[float, float]]:
@@ -434,7 +456,11 @@ class DutySwitchLearner:
                 "duty_switch_unlatched": self.unlatched()}
 
     def stored_record(self) -> dict[str, Any]:
-        return {"directions": {name: d.stored_row() for name, d in self.directions.items()}}
+        """The directions, and the approach once it holds anything (an older record reads as before)."""
+        record: dict[str, Any] = {"directions": {name: d.stored_row() for name, d in self.directions.items()}}
+        if not self.approach.empty:
+            record["dhw_approach"] = self.approach.stored()
+        return record
 
     @classmethod
     def from_record(cls, data: Any) -> "DutySwitchLearner":
@@ -448,7 +474,8 @@ class DutySwitchLearner:
             rows = data["directions"]
             if not isinstance(rows, dict) or set(rows) != set(DIRECTIONS):
                 raise ValueError("directions")
-            return cls({name: Direction.from_row(rows[name]) for name in DIRECTIONS})
+            approach = dhw_approach.Approach.from_stored(data.get("dhw_approach"))
+            return cls({name: Direction.from_row(rows[name]) for name in DIRECTIONS}, approach=approach)
         except (TypeError, KeyError, ValueError, OverflowError):
             return cls()
 
@@ -481,6 +508,17 @@ class _Record:
     solve_before: int = duty_legs.IDLE
     #: Whether the compressor read settled stopped as that solve started: its step 0 is entered from a stop.
     solve_stopped: bool = False
+    #: The open hot-water approach episode (memory only: a restart drops it),
+    #: the approach latched at the last solve (0 on a combi store), the
+    #: hot-water minimum it served, and whether the last pass read combi.
+    approach_ep: dhw_approach.Episode | None = None
+    approach_min: float = 0.0
+    served_dhw_min: float = 0.0
+    combi: bool = False
+
+    def drop_episodes(self) -> None:
+        """Drop the open switch and approach episodes uncounted."""
+        self.learner.episode = self.approach_ep = None
 
     def feed(self, edge: tuple[datetime, bool | None] | None) -> None:
         """Hand a confirmed edge, if any, to the learner."""
@@ -511,15 +549,17 @@ def detach(coord: Any) -> None:
     rec = _RECORDS.get(coord)
     if rec is not None:
         running_signal.unsubscribe(rec.signal, rec.feed)
-        rec.learner.episode = None
+        rec.drop_episodes()
 
 
 def note_mode_write(rec: _Record, when: datetime, old: Any, new: Any, ctx: SwitchContext) -> None:
     """The arbiter's mode write landed: a new leg if the mode moved. A report before the load is learned from by nothing."""
+    entering = new == pump_mode.MODE_DHW and (rec.leg is None or rec.leg[0] != new)
     if rec.leg is None or rec.leg[0] != new:
         rec.leg = (new, when, old if rec.leg is None else rec.leg[0])
     if not rec.loaded:
         return
+    _approach_write(rec, when, new, entering, ctx)
     running = running_signal.running_now(rec.signal) is True
     rec.dirty = rec.learner.mode_write(when, old, new, running, ctx) or rec.dirty
 
@@ -530,10 +570,64 @@ async def note_pass(rec: _Record, when: datetime, ctx: SwitchContext) -> None:
         return
     running_signal.confirm(rec.signal, when)
     rec.dirty = rec.learner.note_pass(when, ctx, rec.signal.tracker.pending is not None) or rec.dirty
+    rec.combi = ctx.combi
+    _approach_pass(rec, when, ctx)
     if rec.dirty:
         await _persist(rec)
 
 
+def _approach_write(rec: _Record, when: datetime, new: Any, entering: bool, ctx: SwitchContext) -> None:
+    """A mode write leaving hot water books the open episode censored at its duration; entering it may open one.
+
+    An episode opens with a hot-water minimum served (0 with the configured
+    one off), no combi store, nothing in :meth:`SwitchContext.approach_void`,
+    and the supply read below the tank.
+    """
+    ep = rec.approach_ep
+    if ep is not None and new != pump_mode.MODE_DHW:
+        rec.approach_ep, minutes = None, utc_elapsed_seconds(when, ep.at) / 60.0
+        if minutes >= 0.0:
+            rec.learner.approach.book_leg(minutes, False, ep.from_stop, ep.served)
+            rec.dirty = True
+    if (entering and rec.served_dhw_min > 0.0 and not ctx.approach_void() and ctx.supply_c is not None
+            and ctx.tank_c is not None and ctx.supply_c < ctx.tank_c):
+        rec.approach_ep = dhw_approach.Episode(
+            when, running_signal.running_now(rec.signal) is False, rec.served_dhw_min)
+
+
+def _approach_pass(rec: _Record, when: datetime, ctx: SwitchContext) -> None:
+    """Each pass: drop the open episode on a void, book it passed at the first comparison stamped after entry."""
+    ep = rec.approach_ep
+    if ep is None:
+        return
+    if ctx.approach_void():
+        rec.approach_ep = None
+        return
+    minutes = dhw_approach.passed_minutes(ep, when, (ctx.supply_c, ctx.supply_age_min, ctx.supply_polls),
+                                          (ctx.tank_c, ctx.tank_age_min, ctx.tank_polls))
+    if minutes is not None:
+        rec.approach_ep = None
+        rec.learner.approach.book_leg(minutes, True, ep.from_stop, ep.served)
+        rec.dirty = True
+
+
+def approach_inputs(reader: Any, params: Any) -> dict[str, Any]:
+    """The :class:`SwitchContext` fields of the approach, read through ``reader`` (°C, #961).
+
+    The tank is the configured hot-water probe, the potable tank wherever an
+    episode can open (a combi store opens none).
+    """
+    supply, tank = reader.read(CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY), reader.read(CONF_DHW_TEMP_ENTITY)
+    return {"supply_c": supply.ok_value, "supply_age_min": supply.age_minutes, "supply_polls": _polls(reader, supply),
+            "tank_c": tank.ok_value, "tank_age_min": tank.age_minutes, "tank_polls": _polls(reader, tank),
+            "combi": bool(getattr(params, "combi_tank_active", False))}
+
+
+def _polls(reader: Any, reading: Any) -> bool:
+    entity_id = reading.entity_id
+    return entity_id is not None and source_polls(reader.hass, entity_id, reader.hass.states.get(entity_id))
+
+
 async def _load(rec: _Record) -> bool:
     """Read the stored learner once; a failed read is tried again on the next pass."""
     if not rec.loaded:
@@ -568,7 +662,7 @@ def leg_rule(rec: _Record, cfg: Any) -> duty_legs.LegRule:
     learner existed), with the entry's minimum legs and the last solve's left
     neighbour, so arbiter and planner read one rule."""
     split = rec.learner.split() if rec.loaded else duty_legs.DEFAULT_RULE
-    return duty_legs.entry_rule(split, cfg, rec.solve_before, rec.solve_stopped)
+    return duty_legs.entry_rule(split, cfg, rec.solve_before, rec.solve_stopped, rec.approach_min)
 
 
 def _plan_legs(result: Any, rule: duty_legs.LegRule, step_min: float) -> tuple[duty_legs.Legs, ...]:
@@ -699,8 +793,10 @@ def _fields(rec: _Record | None, cfg: Any) -> dict[str, Any]:
     fields: dict[str, Any] = (rec.learner if rec is not None else DutySwitchLearner()).config_fields()
     before = duty_legs.IDLE if rec is None or rec.leg is None else _LEG_CODE.get(rec.leg[0], duty_legs.IDLE)
     stopped = rec is not None and running_signal.running_now(rec.signal) is False
+    approach = 0.0 if rec is None or rec.combi else rec.learner.approach.minutes
     if rec is not None:
-        rec.solve_before, rec.solve_stopped = before, stopped
+        rec.solve_before, rec.solve_stopped, rec.approach_min = before, stopped, approach
+        rec.served_dhw_min = duty_legs.entry_rule(duty_legs.DEFAULT_RULE, cfg, before, stopped, approach).dhw_min
     return {**fields, "mode_leg_heat_min_minutes": cfg.mode_leg_heat_min_minutes,
             "mode_leg_dhw_min_minutes": cfg.mode_leg_dhw_min_minutes, "duty_leg_before": before,
-            "duty_leg_stopped": stopped}
+            "duty_leg_stopped": stopped, "dhw_approach_minutes": approach}
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index 3e7bdce802..6a944ad264 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -154,15 +154,6 @@ def _duty_floor(opt: HeatPumpOptimizer) -> float | None:
     )
 
 
-def _published_levels(
-    clamp: bool, power: np.ndarray, p_min: float, p_max: float
-) -> np.ndarray:
-    """The schedule that ships: identity unless the install cannot duty-cycle."""
-    return (
-        project_planned_levels(power, p_min, p_max) if clamp else power
-    )
-
-
 def _realize_draw(
     clamp: bool,
     space: np.ndarray,
@@ -170,9 +161,10 @@ def _realize_draw(
     p_min: float,
     p_max: float,
 ) -> tuple[np.ndarray, np.ndarray | None]:
-    """Space and, when present, DHW at the power the write surface can deliver."""
+    """Space and, when present, DHW at the power the write surface can deliver: identity unless the install
+    cannot duty-cycle."""
     if dhw is None:
-        return _published_levels(clamp, space, p_min, p_max), None
+        return (project_planned_levels(space, p_min, p_max) if clamp else space), None
     return _realize_joint(clamp, space, dhw, p_min, p_max)
 
 
@@ -297,7 +289,8 @@ def _leg_rule(opt: HeatPumpOptimizer) -> duty_legs.LegRule:
     """The leg rule the arbiter serves a both step by: the latched pairs and the minimum legs this solve prices."""
     return duty_legs.entry_rule(duty_legs.leg_rule(
         _priced_stops(opt) or (0.0, 0.0), duty_legs.priced_pair(opt.config.duty_switch_off_seconds),
-        opt.config.duty_switch_unlatched), opt.config, opt.config.duty_leg_before, opt.config.duty_leg_stopped)
+        opt.config.duty_switch_unlatched), opt.config, opt.config.duty_leg_before, opt.config.duty_leg_stopped,
+        opt.config.dhw_approach_minutes)
 
 
 def _stop_availability(
@@ -2849,11 +2842,12 @@ class OptimizationConfig:
     duty_switch_off_seconds: tuple[float, float] = (0.0, 0.0)
     duty_switch_unlatched: tuple[bool, bool] = (False, False)
     #: The minimum mode legs (``duty_legs.LegRule``), minutes, 0 off, the
-    #: leg code the pump is in as the solve starts, and whether it is stopped.
+    #: leg code the pump is in as the solve starts, whether it is stopped, and the approach.
     mode_leg_heat_min_minutes: float = 0.0
     mode_leg_dhw_min_minutes: float = 0.0
     duty_leg_before: int = 0
     duty_leg_stopped: bool = False
+    dhw_approach_minutes: float = 0.0
 
     # --- Capacity tariff (item 8) --------------------------------------
     #: Currency per kW of new monthly peak, already divided by the number of
diff --git a/custom_components/heatpump_optimizer/pump_arbiter.py b/custom_components/heatpump_optimizer/pump_arbiter.py
index 671aaa67e4..cca5e56b7c 100644
--- a/custom_components/heatpump_optimizer/pump_arbiter.py
+++ b/custom_components/heatpump_optimizer/pump_arbiter.py
@@ -1728,6 +1728,7 @@ def _switch_context(boosts: Any, held: ArbiterState, inp: ArbiterInputs, now: da
         loop_moved=held.feedback is not None and held.feedback.sent_c is not None,
         mode_written_at=mode[1] if mode else None,
         last_write_at=max((at for _value, at in held.written.values()), default=None),
+        **duty_switch.approach_inputs(_reader(inp.hass, inp.config), inp.params),
     )
 
 
diff --git a/custom_components/heatpump_optimizer/store.py b/custom_components/heatpump_optimizer/store.py
index cd204c1bc5..c1f766bf7f 100644
--- a/custom_components/heatpump_optimizer/store.py
+++ b/custom_components/heatpump_optimizer/store.py
@@ -291,6 +291,8 @@ _ABSENT = Domain("choice", null=True)  # ``None`` only: the channel is left auto
 _DUTY_SWITCH = "one invalid field empties the duty-switch learner"
 _DS_WEIGHT = Domain("real", 0.0, 1e6, whole=_DUTY_SWITCH)
 _DS_DAY = Domain("day", null=True, whole=_DUTY_SWITCH)
+#: ``dhw_approach.Approach.from_stored`` reads the approach whole or not at all.
+_APPROACH = "one invalid field empties the learned hot-water approach"
 _SHAPE = SHAPE_MAX / SHAPE_MIN
 _QUARTER = QUARTER_FACTOR_MAX / QUARTER_FACTOR_MIN
 _ROW = "the update path's cone repair clips and renormalises the whole row (observe_day)"
@@ -611,17 +613,22 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
         "log/#/writes/#/2": Domain("choice", choices=(True, False, MODE_HEAT, MODE_DHW, MODE_HEAT_DHW)),
         "log/#/writes/#/3": Domain("choice", choices=WRITE_REASONS),
     },
-    # duty_switch.py: per direction the decayed counts, latch, off times and tallies.
+    # duty_switch.py: per direction the decayed counts, latch, off times and tallies;
+    # and the learned hot-water approach (dhw_approach.py): kept legs, raised flag, short tally.
     "duty_switch": {
-        f"directions/{d}/{leaf}": domain
-        for d in ("dhw_space", "space_dhw") for leaf, domain in {
-            "k": _DS_WEIGHT, "kept_w": _DS_WEIGHT,
-            "decayed_at": Domain("instant", null=True, whole=_DUTY_SWITCH),
-            "first_day": _DS_DAY, "last_day": _DS_DAY,
-            "usable": Domain("flag", whole=_DUTY_SWITCH),
-            "off_s/#": Domain("real", 0.0, 86400.0, whole=_DUTY_SWITCH),
-            **{t: Domain("int", 0, 10**9, whole=_DUTY_SWITCH) for t in ("stopped", "kept", "void", "censored")},
-        }.items()
+        **{f"directions/{d}/{leaf}": domain
+           for d in ("dhw_space", "space_dhw") for leaf, domain in {
+               "k": _DS_WEIGHT, "kept_w": _DS_WEIGHT,
+               "decayed_at": Domain("instant", null=True, whole=_DUTY_SWITCH),
+               "first_day": _DS_DAY, "last_day": _DS_DAY,
+               "usable": Domain("flag", whole=_DUTY_SWITCH),
+               "off_s/#": Domain("real", 0.0, 86400.0, whole=_DUTY_SWITCH),
+               **{t: Domain("int", 0, 10**9, whole=_DUTY_SWITCH) for t in ("stopped", "kept", "void", "censored")},
+           }.items()},
+        "dhw_approach/samples/#/0": Domain("real", _POS, 1440.0, whole=_APPROACH),
+        **{f"dhw_approach/{leaf}": Domain("flag", whole=_APPROACH)
+           for leaf in ("samples/#/1", "samples/#/2", "raised")},
+        "dhw_approach/short": Domain("int", 0, 10**9, whole=_APPROACH),
     },
     # room_history.py: comma-joined centi-unit columns, one per room and field and
     # one per house field; ``room_history.loaded`` checks each cell's range and length.
diff --git a/dev/audit/harnesses/dhw_approach_learned.py b/dev/audit/harnesses/dhw_approach_learned.py
new file mode 100644
index 0000000000..fbe09f4272
--- /dev/null
+++ b/dev/audit/harnesses/dhw_approach_learned.py
@@ -0,0 +1,146 @@
+#!/usr/bin/env python3
+"""The hot-water approach the head learns from Bankaifan's series (R11-OUTSIDE-DHW-APPROACH-LEARNER, #3529).
+
+Reads the fixture ``dhw_short_charge.py`` cut (``dhw_short_charge/contrib-2026-12-05-to-07.json``) and
+prints what ``dhw_approach`` (the tree's production module) learns from it. A separate harness, so the
+short-charge one stays byte-identical to its own pull request (#4205).
+
+``learned [FIXTURE]`` takes each charge's approach from ``dhw_short_charge.py series`` (a pass at its
+approach; a charge that never passes is censored at its minutes, kept at or above ``--served``, else
+tallied short) and prints the kept samples and the estimate. ``--tick`` instead drives every charge
+through ``duty_switch.note_mode_write`` and a ``note_pass`` each minute, the arbiter's own path.
+
+Perturbations, each the null control of a design figure: ``--drop-above M`` removes the passes above
+M minutes; ``--drop M`` the pass nearest M; ``--add-censored M`` one leg censored at M;
+``--append-censored M --count N`` appends N legs censored at M (``served`` for the minimum served each
+time) and prints the estimate after each; ``--no-latch`` clears the raised flag at each append.
+
+    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/dhw_approach_learned.py learned
+"""
+from __future__ import annotations
+
+import argparse
+import asyncio
+import importlib.util
+import json
+import sys
+from datetime import timedelta
+from pathlib import Path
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
+HERE = Path(__file__).resolve().parent
+FIXTURE = HERE / "dhw_short_charge" / "contrib-2026-12-05-to-07.json"
+sys.path[:0] = [str(ROOT / "custom_components"), str(ROOT / "tests" / "hastub")]
+
+from heatpump_optimizer import dhw_approach as ap, duty_switch as ds, pump_mode as pm  # noqa: E402
+
+_spec = importlib.util.spec_from_file_location("dhw_short_charge", HERE / "dhw_short_charge.py")
+sc = importlib.util.module_from_spec(_spec)
+_spec.loader.exec_module(sc)
+
+
+def series_approach(fixture: Path, served: float) -> ap.Approach:
+    """The series' charges as the learner books them."""
+    d = json.loads(fixture.read_text())
+    s, out = d["states"], ap.Approach()
+    for entry, exit_, _before in sc._charges(s[sc.MODE]):
+        times = sorted({sc._t(r[0]) for r in s[sc.SUPPLY] + s[sc.TANK] if entry <= sc._t(r[0]) < exit_})
+        passed = next((t for t in times if sc._at(s[sc.SUPPLY], t) > sc._at(s[sc.TANK], t)), None)
+        stop = not sc._at(s[sc.FREQ], entry - timedelta(seconds=1))
+        if passed is None:
+            out.book_leg((exit_ - entry).total_seconds() / 60.0, False, stop, served)
+        else:
+            out.book_leg((passed - entry).total_seconds() / 60.0, True, stop, served)
+    return out
+
+
+class _Store:
+    async def async_save(self, data):
+        self.saved = data
+
+
+def tick_approach(fixture: Path, served: float) -> ap.Approach:
+    """The same charges through the record, a pass each minute, both sources polling."""
+    d = json.loads(fixture.read_text())
+    s = d["states"]
+    rows = {e: [(sc._t(r[0]), float(r[1])) for r in s[e]] for e in (sc.SUPPLY, sc.TANK)}
+
+    def ctx(t):
+        vals = {}
+        for e, key in ((sc.SUPPLY, "supply"), (sc.TANK, "tank")):
+            past = [r for r in rows[e] if r[0] <= t]
+            vals[f"{key}_c"] = past[-1][1] if past else None
+            vals[f"{key}_age_min"] = (t - past[-1][0]).total_seconds() / 60.0 if past else None
+            vals[f"{key}_polls"] = True
+        return ds.SwitchContext(**vals)
+
+    rec = ds._Record(None, _Store())
+    rec.loaded, rec.served_dhw_min = True, served
+    for entry, exit_, _before in sc._charges(s[sc.MODE]):
+        ds.note_mode_write(rec, entry, pm.MODE_HEAT, pm.MODE_DHW, ctx(entry))
+        t = entry + timedelta(minutes=1)
+        while t < exit_:
+            asyncio.run(ds.note_pass(rec, t, ctx(t)))
+            t += timedelta(minutes=1)
+        ds.note_mode_write(rec, exit_, pm.MODE_DHW, pm.MODE_HEAT, ctx(exit_))
+    return rec.learner.approach
+
+
+def learned(a: argparse.Namespace) -> None:
+    got = (tick_approach if a.tick else series_approach)(a.fixture, a.served)
+    samples = list(got.samples)
+    if a.drop_above is not None:
+        samples = [x for x in samples if not (x.passed and x.minutes > a.drop_above)]
+    if a.drop is not None:
+        passes = [x for x in samples if x.passed]
+        samples.remove(min(passes, key=lambda x: abs(x.minutes - a.drop)))
+    if a.add_censored is not None:
+        samples.append(ap.Sample(a.add_censored, False, False))
+    approach = ap.Approach(tuple(samples), raised=False, short=got.short)
+    approach.raised = approach.minutes > 0.0
+    print("kept:", " ".join(f"{x.minutes:.2f}{'' if x.passed else '+'}" for x in approach.samples))
+    print(f"short: {approach.short}")
+    print(f"estimate: {approach.minutes:g}")
+    if a.append_censored is not None:
+        seq = [approach.minutes]
+        for _ in range(a.count):
+            at = max(a.served, seq[-1]) if a.append_censored == "served" else float(a.append_censored)
+            approach.book_leg(at, False, False, at)
+            approach.raised = approach.raised and not a.no_latch
+            seq.append(approach.minutes)
+        print("appended:", " ".join(f"{v:g}" for v in seq))
+        print(f"min after the first append: {min(seq[1:]):g}")
+
+
+def main() -> int:
+    p = argparse.ArgumentParser()
+    sub = p.add_subparsers(dest="cmd", required=True)
+    le = sub.add_parser("learned")
+    le.add_argument("fixture", type=Path, nargs="?", default=FIXTURE)
+    le.add_argument("--served", type=float, default=10.0)
+    le.add_argument("--tick", action="store_true")
+    le.add_argument("--drop-above", type=float)
+    le.add_argument("--drop", type=float)
+    le.add_argument("--add-censored", type=float)
+    le.add_argument("--append-censored")
+    le.add_argument("--count", type=int, default=14)
+    le.add_argument("--no-latch", action="store_true")
+    learned(p.parse_args())
+    return 0
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/dev/audit/harnesses/features_freeze.py b/dev/audit/harnesses/features_freeze.py
index 4030a6bc71..2b3860300c 100644
--- a/dev/audit/harnesses/features_freeze.py
+++ b/dev/audit/harnesses/features_freeze.py
@@ -129,7 +129,7 @@ SEAMS = {
              "learning_freeze slab_seed drift flow_lift heat_curve presets batchmath cop_law",
     "plan": "optimizer tariff price_model price_tiles pv battery grid_fee currency solve_gate plan_slots plan_step "
             "whatif early_cutoff comfort_band comfort_floor quiet_windows silent_mode freq_control duty_ledger "
-            "duty_legs duty_switch wear runs driving_grade process_worker",
+            "duty_legs duty_switch dhw_approach wear runs driving_grade process_worker",
     "dhw": "dhw_planner dhw_schedule dhw_draws dhw_start disinfection legionella draw_range wood_fuel circulation",
     "actuation": "pump_arbiter mixing_valve supply_hold flow_limit power_guard boost away off_restore "
                  "number_restore slot_drivers pump_schedule manual_plan climate switch datetime button",
diff --git a/dev/programme/delivery/4224.md b/dev/programme/delivery/4224.md
new file mode 100644
index 0000000000..a08c6f1441
--- /dev/null
+++ b/dev/programme/delivery/4224.md
@@ -0,0 +1 @@
+- [#4224](https://github.com/tvofi/heatpump_optimizer/pull/4224) — **open**, Raise the hot-water leg minimum by an approach learned per install (#3529) (R11-OUTSIDE-DHW-APPROACH-LEARNER)
diff --git a/docs/architecture.md b/docs/architecture.md
index 515da943ab..aabec00f3f 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -177,6 +177,8 @@ custom_components/heatpump_optimizer/
 ├── dhw_draws.py          # Learned per-window draw quantiles, including heavy days
 ├── dhw_learning.py       # The hot-water learner: hourly draw profile, day types,
 │                         #   standby rate, and the stores that persist them
+├── dhw_approach.py       # Learned minutes from a hot-water entry to supply
+│                         #   above the tank; raises the hot-water leg minimum
 │
 │   # Plumbing and layout
 ├── mixing_valve.py       # The valve that lets a buffer tank actually store heat
diff --git a/tests/closure.py b/tests/closure.py
index 5c0efc5bfa..43d45f51f0 100644
--- a/tests/closure.py
+++ b/tests/closure.py
@@ -1138,6 +1138,9 @@ INERT_EXCEPT = (
     # and runs its `tree_refusals` over tests/features.py, so an edit to the
     # seam rule or the refusals selects it.
     "dev/audit/harnesses/features_freeze.py",
+    # R11-OUTSIDE-DHW-APPROACH-LEARNER: tests/features_plan.py drives the learner
+    # through Bankaifan's series (#3529), so an edit to the fixture selects it.
+    "dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json",
 )
 
 
diff --git a/tests/closures.json b/tests/closures.json
index b9c8bfeb17..cc8eddc77e 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -203,6 +203,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -412,6 +413,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -555,6 +557,7 @@
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
    "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -685,6 +688,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -823,6 +827,7 @@
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
    "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -967,6 +972,7 @@
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
    "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -1113,6 +1119,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -1273,6 +1280,7 @@
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
    "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -1401,6 +1409,7 @@
    "custom_components/heatpump_optimizer/curve_learning.py",
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -1553,6 +1562,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -1717,6 +1727,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -2151,6 +2162,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -2738,6 +2750,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -2962,6 +2975,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -3142,6 +3156,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -3283,6 +3298,7 @@
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
    "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -3312,6 +3328,7 @@
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
    "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/heat_price.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/issues.py",
    "custom_components/heatpump_optimizer/learner_progress.py",
@@ -3406,6 +3423,7 @@
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
    "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -3539,6 +3557,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -3684,6 +3703,7 @@
    "custom_components/heatpump_optimizer/curve_learning.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -3773,6 +3793,7 @@
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "dev/audit/config/supported_installs.json",
+   "dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json",
    "tests/features_plan.py",
    "tests/golden.py",
    "tests/harness.py",
@@ -3832,6 +3853,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -3994,6 +4016,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -4164,6 +4187,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -4382,6 +4406,7 @@
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
    "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -4579,6 +4604,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -5003,6 +5029,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -5219,6 +5246,7 @@
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
    "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -5349,6 +5377,7 @@
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
    "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -5540,6 +5569,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -5662,6 +5692,7 @@
    "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -5831,6 +5862,7 @@
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
    "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_approach.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
    "custom_components/heatpump_optimizer/dhw_draws.py",
    "custom_components/heatpump_optimizer/dhw_learning.py",
@@ -6087,6 +6119,7 @@
    "dev/audit/harnesses/d6_page_anchors.py",
    "dev/audit/harnesses/d907_kernel_band.py",
    "dev/audit/harnesses/dependabot_stale_hash.py",
+   "dev/audit/harnesses/dhw_approach_learned.py",
    "dev/audit/harnesses/dhw_entry_from_stop.py",
    "dev/audit/harnesses/dhw_short_charge.py",
    "dev/audit/harnesses/drain_admission_probe.py",
@@ -7826,7 +7859,7 @@
   },
   "tests/features.py": {
    "rc": 0,
-   "seconds": 923.3
+   "seconds": 938.3
   },
   "tests/features_actuation.py": {
    "rc": 0,
@@ -7842,7 +7875,7 @@
   },
   "tests/features_model.py": {
    "rc": 0,
-   "seconds": 2.3
+   "seconds": 2.9
   },
   "tests/features_plan.py": {
    "rc": 0,
@@ -7882,7 +7915,7 @@
   },
   "tests/manual_plan.py": {
    "rc": 0,
-   "seconds": 6.5
+   "seconds": 7.3
   },
   "tests/md_tables.mjs": {
    "rc": 0,
@@ -7898,7 +7931,7 @@
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 2.3
+   "seconds": 0.8
   },
   "tests/solar_alignment.py": {
    "rc": 0,
diff --git a/tests/features.py b/tests/features.py
index ff0de4fea2..3cab11680f 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -93628,7 +93628,7 @@ R.check(
     "none of them, and the running signal it hears imports none of them nor it; the pure half of wear stays pure",
     _ds_readers == ["coordinator.py", "pump_arbiter.py", "sensor.py"]
     and sorted(set(_ds_plan_uses)) == ["planner_fields", "record_for", "solve_fields", "solved_fields"]
-    and _ds_uses == ["STOP_WINDOW_S", "SwitchContext", "attach", "detach",
+    and _ds_uses == ["STOP_WINDOW_S", "SwitchContext", "approach_inputs", "attach", "detach",
                      "note_mode_write", "note_pass", "planner_fields", "record_for",
                      "served_leg", "solve_fields", "solved_fields", "starts_attributes"]
     and not _ds_own & {"pump_arbiter", "sensor", "coordinator"}
diff --git a/tests/features_plan.py b/tests/features_plan.py
index cc15a4677b..558728d528 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -4123,6 +4123,386 @@ R.check(
 )
 
 
+R.section("hot-water approach learned per install (R11-OUTSIDE-DHW-APPROACH-LEARNER, Bankaifan #3529)")
+# Bankaifan's 60 s series (#3529, comment 7556716141), cut by dev/audit/harnesses/dhw_short_charge.py.
+import bisect as _ap_bisect  # noqa: E402
+from pathlib import Path as _ApPath  # noqa: E402
+
+from heatpump_optimizer import dhw_approach as _ap  # noqa: E402
+from heatpump_optimizer.const import COMBI_TANK_PRESETS as _AP_PRESETS  # noqa: E402
+from heatpump_optimizer.inputs import InputReader as _ApReader  # noqa: E402
+
+_AP_FIX = json.loads((_ApPath(__file__).resolve().parents[1] / "dev" / "audit" / "harnesses" / "dhw_short_charge"
+                      / "contrib-2026-12-05-to-07.json").read_text())
+_AP_MODE, _AP_SUP, _AP_TANK = "sensor.e_7ed5f45e6c", "sensor.heat_pump_supply_temp", "sensor.dhw_temp"
+_AP_MIN = timedelta(minutes=1)
+_AP_CFG = SimpleNamespace(mode_leg_heat_min_minutes=10.0, mode_leg_dhw_min_minutes=10.0)
+_AP_S = _ap.Sample
+_AP_PASSES = (_AP_S(14.5, True, False), _AP_S(15.5, True, True), _AP_S(1.5, True, False), _AP_S(7.0, True, False))
+
+
+def _ap_rows(entity):
+    return [(datetime.fromisoformat(r[0]), float(r[1])) for r in _AP_FIX["states"][entity]]
+
+
+def _ap_at(rows, t):
+    """The row in force at ``t``: its value and its age in minutes, as a polling source reports it."""
+    i = _ap_bisect.bisect_right([r[0] for r in rows], t) - 1
+    return (rows[i][1], (t - rows[i][0]).total_seconds() / 60.0) if i >= 0 else (None, None)
+
+
+def _ap_charges():
+    """Each run of the operating-mode sensor in hot water: entry and exit."""
+    out, entry = [], None
+    for row in _AP_FIX["states"][_AP_MODE]:
+        t = datetime.fromisoformat(row[0])
+        if row[1] == "hot_water" and entry is None:
+            entry = t
+        elif row[1] != "hot_water" and entry is not None:
+            out.append((entry, t))
+            entry = None
+    return out
+
+
+class _ApStore:
+    saved = None
+
+    async def async_save(self, data):
+        self.saved = data
+
+
+def _ap_ctx(t, sup, tank, **over):
+    s, sa = _ap_at(sup, t)
+    k, ka = _ap_at(tank, t)
+    return _ds_mod.SwitchContext(**{"supply_c": s, "supply_age_min": sa, "supply_polls": True, "tank_c": k,
+                                    "tank_age_min": ka, "tank_polls": True, **over})
+
+
+def _ap_drive(sup=None, served=10.0, rec=None, **over):
+    """Every fixture charge through note_mode_write and a note_pass each minute, as the arbiter drives them."""
+    sup, tank = sup or _ap_rows(_AP_SUP), _ap_rows(_AP_TANK)
+    if rec is None:
+        rec = _ds_mod._Record(None, _ApStore())
+        rec.loaded, rec.served_dhw_min = True, served
+    for entry, exit_ in _ap_charges():
+        _ds_mod.note_mode_write(rec, entry, _ML_H, _ML_D, _ap_ctx(entry, sup, tank, **over))
+        t = entry + _AP_MIN
+        while t < exit_:
+            _asyncio.run(_ds_mod.note_pass(rec, t, _ap_ctx(t, sup, tank, **over)))
+            t += _AP_MIN
+        _ds_mod.note_mode_write(rec, exit_, _ML_D, _ML_H, _ap_ctx(exit_, sup, tank, **over))
+    return rec
+
+
+_ap_rec = _ap_drive()
+_ap_got = _ap_rec.learner.approach
+_ap_series = (14.5, 15.5, 1.5, 7.0)  # dhw_short_charge.py series, the passed charges
+_ap_rule = _ds_legs.entry_rule(_ds_legs.DEFAULT_RULE, _AP_CFG, _ds_legs.IDLE, False, _ap_got.minutes)
+_ap_base = _ds_legs.entry_rule(_ds_legs.DEFAULT_RULE, _AP_CFG, _ds_legs.IDLE, False)
+R.check(
+    "the fixture's charges, driven on the 1-min tick, keep the four passes within one tick of the series and tally "
+    "the two short legs; the estimate is 10.75 within one tick and serves the hot-water leg it; null: no approach "
+    "serves the configured 10",
+    len(_ap_got.samples) == 4 and _ap_got.short == 2 and all(s.passed for s in _ap_got.samples)
+    and all(abs(s.minutes - m) <= 1.0 for s, m in zip(_ap_got.samples, _ap_series))
+    and abs(_ap_got.minutes - 10.75) <= 1.0 and _ap_rule.dhw_min == _ap_got.minutes > 10.0
+    and len(_ap_rec.store.saved["dhw_approach"]["samples"]) == 4
+    and _ap_base.dhw_min == 10.0,
+    f"{_ap_got} {_ap_got.minutes} {_ap_rule} {_ap_base}",
+)
+_ap_table = (_ap.estimate(_AP_PASSES, False), _ap.estimate(_AP_PASSES[:1] + _AP_PASSES[2:], False),
+             _ap.estimate((*_AP_PASSES, _AP_S(10.75, False, False)), False),
+             _ap.estimate((*_AP_PASSES[2:], *(_AP_S(10.75, False, False),) * 3), False),
+             _ap.estimate((_AP_S(5.0, True, False), _AP_S(6.0, True, False), *(_AP_S(9.0, False, False),) * 2), False))
+R.check(
+    "the product-limit median of the design's table: the passes give 10.75 (the midpoint at survival 0.5), without "
+    "15.5 they give 7.0, one leg censored at 10.75 lifts it to 14.5, two passes beside three such legs give 10.75; "
+    "survival reaching 0.5 exactly at the last pass reads the largest kept duration, 9",
+    _ap_table == (10.75, 7.0, 14.5, 10.75, 9.0), str(_ap_table),
+)
+
+
+def _ap_run(at, latch=True, steps=14):
+    """From the passes, append legs censored at ``at`` minutes (or at the minimum served, ``None``)."""
+    a = _ap.Approach(_AP_PASSES)
+    a.raised = a.minutes > 0.0
+    seq = [a.minutes]
+    for _ in range(steps):
+        served = max(10.0, seq[-1]) if at is None else at
+        a.book_leg(served, False, False, served)
+        a.raised = a.raised and latch
+        seq.append(a.minutes)
+    return seq
+
+
+_ap_latched, _ap_served, _ap_unlatched = _ap_run(10.75), _ap_run(None), _ap_run(10.75, latch=False)
+R.check(
+    "once raised, legs cut at the learned minimum before the pass never undo the raise: appending legs censored at "
+    "10.75 past every pass's eviction holds the estimate at or above 10.75, as the design's sequence",
+    _ap_latched == [10.75] + [14.5] * 6 + [15.0] + [10.75] * 7 and min(_ap_latched) >= 10.75, str(_ap_latched),
+)
+R.check(
+    "the gate's own control: the same run with the raised flag cleared at each step reaches 0 at the 10th append",
+    _ap_unlatched[10] == 0.0 and all(v > 0.0 for v in _ap_unlatched[:10]), str(_ap_unlatched),
+)
+R.check(
+    "legs censored at the minimum served each time climb to the cap and stay there: a frozen supply that never "
+    "passes reads as a long approach, bounded by one plan step",
+    _ap_served == [10.75, 14.5, 14.5] + [15.0] * 12 and max(_ap_served) <= _ds_legs.LEG_MIN_MAX_MINUTES,
+    str(_ap_served),
+)
+R.check(
+    "eviction lowers by design: the 15.5 pass leaving the window drops the estimate from 15.0 to 10.75",
+    _ap_latched[7:9] == [15.0, 10.75], str(_ap_latched[6:10]),
+)
+_ap_short = _ap.Approach(_AP_PASSES)
+_ap_short_before = _ap_short.minutes
+_ap_short.book_leg(4.0, False, False, 10.0)
+R.check(
+    "a leg censored below the minimum it was served is tallied, not kept, and leaves the estimate unchanged",
+    _ap_short.short == 1 and len(_ap_short.samples) == 4 and _ap_short.minutes == _ap_short_before,
+    f"{_ap_short}",
+)
+_ap_fresh = _ap.Approach()
+for _ in range(3):
+    _ap_fresh.book_leg(12.0, False, False, 10.0)
+R.check(
+    "a fresh install never raises from censored evidence alone: three long legs without a pass read 0 and set no "
+    "flag; null control, one pass among them raises",
+    _ap_fresh.minutes == 0.0 and not _ap_fresh.raised
+    and _ap.estimate((*_ap_fresh.samples, _AP_S(9.0, True, False)), False) > 0.0,
+    f"{_ap_fresh}",
+)
+
+# The stamp a comparison is taken at (carries r1, r4).
+_ap_five = []
+for _ap_row in _ap_rows(_AP_SUP):
+    if not _ap_five or _ap_row[0] - _ap_five[-1][0] >= timedelta(minutes=5):
+        _ap_five.append(_ap_row)
+_ap_slow = _ap_drive(_ap_five).learner.approach
+R.check(
+    "a supply reporting every 5 min closes each charge at its first report above the tank: never before the 1-min "
+    "close, at most 5 min after it",
+    len(_ap_slow.samples) == 4
+    and all(0.0 <= s.minutes - f.minutes <= 5.0 for s, f in zip(_ap_slow.samples, _ap_got.samples)),
+    f"{_ap_slow}",
+)
+_ap_ep = _ap.Episode(_DS_T0, False, 10.0)
+_ap_when = _DS_T0 + timedelta(minutes=3)
+_ap_stamps = {
+    "polling, stamped before entry": _ap.passed_minutes(_ap_ep, _ap_when, (50.0, 4.0, True), (45.0, 3.5, True)),
+    "polling, stamped at entry": _ap.passed_minutes(_ap_ep, _ap_when, (50.0, 3.0, True), (45.0, 3.0, True)),
+    "polling, stamped after entry": _ap.passed_minutes(_ap_ep, _ap_when, (50.0, 1.0, True), (45.0, 0.0, True)),
+    "on-change supply, held": _ap.passed_minutes(_ap_ep, _ap_when, (50.0, 40.0, False), (45.0, 0.5, True)),
+    "on-change tank falls below a held supply": _ap.passed_minutes(
+        _ap_ep, _ap_when, (50.0, 4.0, True), (45.0, 30.0, False)),
+    "age ahead of the clock": _ap.passed_minutes(_ap_ep, _ap_when, (50.0, -1.0, True), (45.0, 0.0, True)),
+    "supply at the tank": _ap.passed_minutes(_ap_ep, _ap_when, (45.0, 0.0, True), (45.0, 0.0, True)),
+}
+R.check(
+    "a comparison of polling readings both stamped before entry is no close; one stamped after closes at the "
+    "later stamp; an "
+    "on-change source is current at the tick, so its report or the tank's fall closes there; an unknowable age "
+    "or supply at the tank does not close",
+    _ap_stamps == {"polling, stamped before entry": None, "polling, stamped at entry": None,
+                   "polling, stamped after entry": 3.0,
+                   "on-change supply, held": 3.0, "on-change tank falls below a held supply": 3.0,
+                   "age ahead of the clock": None, "supply at the tank": None},
+    str(_ap_stamps),
+)
+
+
+def _ap_one(first=None, later=None, **ctx):
+    """One episode opened at T0 with supply below the tank, a pass at +1 min with ``later``, then supply above."""
+    rec = _ds_mod._Record(None, _ApStore())
+    rec.loaded, rec.served_dhw_min = True, 10.0
+    base = {"supply_c": 30.0, "supply_age_min": 0.0, "supply_polls": True, "tank_c": 45.0, "tank_age_min": 0.0,
+            "tank_polls": True}
+    _ds_mod.note_mode_write(rec, _DS_T0, _ML_H, _ML_D, _ds_mod.SwitchContext(**{**base, **ctx, **(first or {})}))
+    opened = rec.approach_ep is not None
+    _asyncio.run(_ds_mod.note_pass(rec, _DS_T0 + _AP_MIN, _ds_mod.SwitchContext(**{**base, **ctx, **(later or {})})))
+    _asyncio.run(_ds_mod.note_pass(rec, _DS_T0 + 2 * _AP_MIN, _ds_mod.SwitchContext(
+        **{**base, **ctx, **(later or {}), "supply_c": 50.0})))
+    return opened, rec.learner.approach.samples, rec.approach_ep
+
+
+_ap_cases = {
+    "reference": _ap_one(),
+    "feedback loop moved": _ap_one(later={"loop_moved": True}),
+    "electric heat lit": _ap_one(later={"electric_heat": True}),
+    "electric heat lit as supply passes": _ap_one(later={"electric_heat": True, "supply_c": 50.0}),
+    "defrost": _ap_one(later={"defrosting": True}),
+    "not plan control": _ap_one(later={"plan_control": False}),
+    "supply off": _ap_one(later={"supply_on": False}),
+    "combi turned on": _ap_one(later={"combi": True}),
+}
+_ap_case_shape = {k: (v[0], len(v[1]), v[2] is None) for k, v in _ap_cases.items()}
+R.check(
+    "the episode void set: the power-feedback loop keeps the episode, which closes passed; electric heat, defrost, "
+    "a non-plan mode, supply off or a combi store drop it unbooked; void_cause still names feedback_loop",
+    _ap_case_shape == {"reference": (True, 1, True), "feedback loop moved": (True, 1, True),
+                       "electric heat lit": (True, 0, True), "electric heat lit as supply passes": (True, 0, True),
+                       "defrost": (True, 0, True),
+                       "not plan control": (True, 0, True), "supply off": (True, 0, True),
+                       "combi turned on": (True, 0, True)}
+    and _ds_mod.SwitchContext(loop_moved=True).void_cause() == "feedback_loop",
+    str(_ap_case_shape),
+)
+_ap_opens = {
+    "supply at the tank": _ap_one(first={"supply_c": 45.0})[0],
+    "no supply reading": _ap_one(first={"supply_c": None})[0],
+    "no tank reading": _ap_one(first={"tank_c": None})[0],
+    "combi store": _ap_one(combi=True)[0],
+    "boost held": _ap_one(first={"boost_held": True})[0],
+}
+_ap_off = _ds_mod._Record(None, _ApStore())
+_ap_off.loaded = True
+_ds_mod.note_mode_write(_ap_off, _DS_T0, _ML_H, _ML_D, _ds_mod.SwitchContext(supply_c=30.0, tank_c=45.0))
+_ap_unloaded = _ds_mod._Record(None, _ApStore())
+_ap_unloaded.served_dhw_min = 10.0
+_ds_mod.note_mode_write(_ap_unloaded, _DS_T0, _ML_H, _ML_D, _ds_mod.SwitchContext(supply_c=30.0, tank_c=45.0))
+_ap_resend = _ds_mod._Record(None, _ApStore(), leg=(_ML_D, _DS_T0, _ML_H))
+_ap_resend.loaded, _ap_resend.served_dhw_min = True, 10.0
+_ds_mod.note_mode_write(_ap_resend, _DS_T0, _ML_D, _ML_D, _ds_mod.SwitchContext(supply_c=30.0, tank_c=45.0))
+R.check(
+    "no episode opens with supply at or above the tank, a reading absent, a combi store, a void cause, the "
+    "hot-water minimum off (0 served), a store not loaded, or a re-send of hot water",
+    _ap_opens == dict.fromkeys(_ap_opens, False) and _ap_off.approach_ep is None
+    and _ap_unloaded.approach_ep is None and _ap_resend.approach_ep is None,
+    f"{_ap_opens} {_ap_off.approach_ep} {_ap_unloaded.approach_ep} {_ap_resend.approach_ep}",
+)
+_ap_det = _DsArb(_ML_ON)
+_ap_det_rec = _ds_mod.record_for(_ap_det)
+_ap_det_rec.loaded, _ap_det_rec.served_dhw_min = True, 10.0
+_ds_mod.note_mode_write(_ap_det_rec, _DS_T0, _ML_H, _ML_D, _ds_mod.SwitchContext(supply_c=30.0, tank_c=45.0))
+_ap_det_open = _ap_det_rec.approach_ep is not None
+_ds_mod.detach(_ap_det)
+R.check(
+    "detaching the record drops an open approach episode uncounted, as it drops the switch episode",
+    _ap_det_open and _ap_det_rec.approach_ep is None and not _ap_det_rec.learner.approach.samples,
+    f"{_ap_det_open} {_ap_det_rec.approach_ep}",
+)
+_ap_left = _ds_mod._Record(None, _ApStore())
+_ap_left.loaded, _ap_left.served_dhw_min = True, 10.0
+_ap_lctx = _ds_mod.SwitchContext(supply_c=30.0, tank_c=45.0, supply_polls=True, supply_age_min=0.0)
+_ds_mod.note_mode_write(_ap_left, _DS_T0, _ML_H, _ML_D, _ap_lctx)
+_ds_mod.note_mode_write(_ap_left, _DS_T0 + timedelta(minutes=12), _ML_D, _ML_H, _ap_lctx)
+_ap_zero = _ds_mod._Record(None, _ApStore())
+_ap_zero.loaded, _ap_zero.served_dhw_min = True, 10.0
+_ds_mod.note_mode_write(_ap_zero, _DS_T0, _ML_H, _ML_D, _ap_lctx)
+_ds_mod.note_mode_write(_ap_zero, _DS_T0, _ML_D, _ML_H, _ap_lctx)
+R.check(
+    "a mode write leaving hot water books the open episode censored at its duration and closes it; one leaving "
+    "at the entry's instant is tallied short of its minimum",
+    _ap_left.learner.approach.samples == (_AP_S(12.0, False, False),) and _ap_left.approach_ep is None
+    and _ap_zero.learner.approach.short == 1 and _ap_zero.dirty,
+    f"{_ap_left.learner.approach} {_ap_zero.learner.approach}",
+)
+
+
+def _ap_parity(approach, combi=False, cfg=None):
+    """The solve's rule and the arbiter's from one planner_fields call, with a learned approach."""
+    c = _DsArb(_ML_ON)
+    rec = _ds_mod.record_for(c)
+    rec.loaded, rec.combi = True, combi
+    rec.learner = _ds_mod.DutySwitchLearner(approach=approach)
+    cfg = cfg or _DsConfig.from_mapping(c._config)
+    solve = _ml_om._leg_rule(SimpleNamespace(config=_ml_om.OptimizationConfig(**_ds_mod.planner_fields(c, cfg))))
+    return solve, _ds_mod.leg_rule(rec, cfg), rec.served_dhw_min
+
+
+_ap_par = {"learned": _ap_parity(_ap.Approach(_AP_PASSES, True)), "empty": _ap_parity(_ap.Approach()),
+           "combi": _ap_parity(_ap.Approach(_AP_PASSES, True), combi=True),
+           "minimum off": _ap_parity(_ap.Approach(_AP_PASSES, True), cfg=SimpleNamespace(
+               mode_leg_heat_min_minutes=10.0, mode_leg_dhw_min_minutes=0.0))}
+R.check(
+    "planner and arbiter read one latched approach: equal LegRules, the hot-water minimum raised to 10.75 and "
+    "served as such; null controls, an empty record, a combi store and a minimum of 0 serve what they serve today",
+    all(s == a for s, a, _ in _ap_par.values())
+    and [(v[0].dhw_min, v[2]) for v in _ap_par.values()] == [(10.75, 10.75), (10.0, 10.0), (10.0, 10.0), (0.0, 0.0)]
+    and all(v[0].heat_min == 10.0 for v in _ap_par.values()),
+    str({k: (v[0].dhw_min, v[1].dhw_min, v[2]) for k, v in _ap_par.items()}),
+)
+_ap_full = _ds_mod.DutySwitchLearner(approach=_ap.Approach(_AP_PASSES, True, 2))
+_ap_back = _ds_mod.DutySwitchLearner.from_record(json.loads(json.dumps(_ap_full.stored_record())))
+_ap_old = _ds_mod.DutySwitchLearner().stored_record()
+_ap_bad = [_ds_mod.DutySwitchLearner.from_record({**_ap_old, "dhw_approach": bad}).approach for bad in (
+    {"samples": [], "short": 0}, {"samples": [[1.0, True]], "raised": False, "short": 0},
+    {"samples": [[-1.0, True, False]], "raised": False, "short": 0}, {"samples": [], "raised": 1, "short": 0},
+    {"samples": [[float("nan"), True, False]], "raised": False, "short": 0},
+    {"samples": [[1.0, True, False]] * 11, "raised": False, "short": 0}, "x",
+    {"samples": [[0.0, False, False]], "raised": False, "short": 0},
+    {"samples": [[1440.5, False, False]], "raised": False, "short": 0},
+    {"samples": [], "raised": True, "short": 10**9 + 1})]
+_ap_edges = [_ap.Approach.from_stored(doc) for doc in (
+    {"samples": [[1440.0, False, False]], "raised": False, "short": 0},
+    {"samples": [[1.0, True, False]] * 10, "raised": True, "short": 0},
+    {"samples": [], "raised": True, "short": 10**9})]
+R.check(
+    "the samples and the raised flag survive the store; a record without the key (every older one) reads empty, "
+    "flag clear, and writes no key; a malformed or out-of-bound key (a 0-min or 1440.5-min leg, 11 samples) reads "
+    "empty and keeps the directions; the bounds themselves (1440 min, 10 samples, tallies of 0 and 1e9) load",
+    _ap_back == _ap_full and "dhw_approach" not in _ap_old
+    and _ds_mod.DutySwitchLearner.from_record(_ap_old) == _ds_mod.DutySwitchLearner()
+    and all(b == _ap.Approach() for b in _ap_bad)
+    and [len(e.samples) for e in _ap_edges] == [1, 10, 0] and _ap_edges[1].raised and _ap_edges[2].short == 10**9,
+    f"{_ap_back.approach} {_ap_bad} {_ap_edges}",
+)
+_ap_pub = (_ds_mod.DutySwitchLearner().published(_DS_T0), _ap_full.published(_DS_T0))
+R.check(
+    "the compressor-starts sensor publishes the estimate, the kept count and the short tally once a leg is booked; "
+    "an install with none publishes no new key",
+    _ap_pub == ({}, {"dhw_approach_minutes": 10.75, "dhw_approach_kept": 4, "dhw_approach_short": 2}),
+    str(_ap_pub),
+)
+
+
+def _ap_inputs(supply, tank, params=None):
+    """approach_inputs over states with units, through the arbiter's InputReader."""
+    hass = FakeHass({"sensor.sup": FakeState(supply[0], attributes={"unit_of_measurement": supply[1]}),
+                     "sensor.tank": FakeState(tank[0], attributes={"unit_of_measurement": tank[1]})})
+    reader = _ApReader(hass, {"heat_pump_supply_temp_entity": "sensor.sup", "dhw_temp_entity": "sensor.tank"})
+    return _ds_mod.approach_inputs(reader, params or SimpleNamespace(combi_tank_active=False))
+
+
+_ap_hass = FakeHass({"sensor.sup": FakeState("30.0", attributes={"unit_of_measurement": "°C"})})
+_ap_hass.states.get("sensor.sup").last_updated = _DS_T0
+_ap_hass.states.get("sensor.sup").last_reported = _DS_T0 + timedelta(minutes=1)
+_ap_seen = _ds_mod.approach_inputs(_ApReader(_ap_hass, {"heat_pump_supply_temp_entity": "sensor.sup"}),
+                                   SimpleNamespace(combi_tank_active=False))
+_ap_quiet = _ap_inputs(("30.0", "°C"), ("45.0", "°C"))
+R.check(
+    "a source seen re-reporting reads as polling and one that reports on change does not; an unconfigured DHW probe "
+    "reads no value and no polling",
+    _ap_seen["supply_polls"] is True and _ap_seen["tank_polls"] is False and _ap_seen["tank_c"] is None
+    and _ap_quiet["supply_polls"] is False and _ap_quiet["tank_polls"] is False,
+    f"{_ap_seen} {_ap_quiet}",
+)
+_ap_units = {u: _ap_inputs(v, ("45.0", "°C")) for u, v in (
+    ("°C", ("30.0", "°C")), ("°F", ("86.0", "°F")), ("K", ("303.15", "K")))}
+R.check(
+    "the supply and the tank are read in °C through InputReader.read whatever their units: a supply in °F or K "
+    "beside a tank in °C gives the same readings as all-°C",
+    all(abs(v["supply_c"] - 30.0) < 1e-6 and v["tank_c"] == 45.0 for v in _ap_units.values()),
+    str({u: (v["supply_c"], v["tank_c"]) for u, v in _ap_units.items()}),
+)
+
+
+def _ap_params(volume, preset):
+    return _DspTP(dhw_combi_tank_enabled=True, dhw_enabled=True, mixing_valve_mode="manual", buffer_tank_volume=volume,
+                  combi_dhw_effectiveness=preset.effectiveness, combi_potable_volume_l=preset.potable_volume_l)
+
+
+_ap_combi = {key: (_ap_inputs(("30.0", "°C"), ("45.0", "°C"), _ap_params(750.0, p))["combi"],
+                   _ap_inputs(("30.0", "°C"), ("45.0", "°C"), _ap_params(35.0, p))["combi"])
+             for key, p in _AP_PRESETS.items()}
+R.check(
+    "each combi preset with its store active reads combi, so no episode opens and the latch is 0; the same preset "
+    "with no buffer store reads as the reference",
+    _ap_combi == dict.fromkeys(_AP_PRESETS, (True, False)), str(_ap_combi),
+)
+
+
 # --- heat price per plan step (#4167, requested by rasenschachmatt) -----------
 R.section("the plan publishes each step's heat price: its price over the COP it planned (#4167)")
 
diff --git a/tests/finite_boundary.py b/tests/finite_boundary.py
index 8b62e14e1c..f68425f385 100644
--- a/tests/finite_boundary.py
+++ b/tests/finite_boundary.py
@@ -288,6 +288,10 @@ def _healthy_payloads() -> dict[str, dict]:
     from heatpump_optimizer import duty_switch
     duty_switch.record_for(coord).learner.directions["dhw_space"].book(
         _dt.datetime(2026, 1, 1, 12, 0, 0, tzinfo=_dt.timezone.utc), True, 480.0)
+    # The learned hot-water approach's record (R11-OUTSIDE-DHW-APPROACH-LEARNER): samples, flag, tally.
+    from heatpump_optimizer import dhw_approach
+    duty_switch.record_for(coord).learner.approach = dhw_approach.Approach(
+        (dhw_approach.Sample(12.0, True, False),), True, 1)
     run(duty_switch._persist(duty_switch.record_for(coord)))
     from heatpump_optimizer import off_restore
     _off = run(off_restore._armed_record(coord.hass, coord.entry))
@@ -1318,6 +1322,8 @@ def _a4_seed(enrich=None) -> dict[str, dict]:
     run(arbiter._persist(coord))
     duty = importlib.import_module("heatpump_optimizer.duty_switch")
     duty.record_for(coord).learner.directions["dhw_space"].book(t0, True, 480.0)
+    approach = importlib.import_module("heatpump_optimizer.dhw_approach")
+    duty.record_for(coord).learner.approach = approach.Approach((approach.Sample(12.0, True, False),), True, 1)
     run(duty._persist(duty.record_for(coord)))
     off = importlib.import_module("heatpump_optimizer.off_restore")
     held = run(off._armed_record(coord.hass, coord.entry))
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
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 99aa39fbdd..ca3f2880c3 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -16,9 +16,9 @@
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21559,
+ "module_excess_loc": 21554,
  "name_kept_members": 38,
- "recorded_at": "53a7d0b2c4377239a35341e4a17fb4f36a944d29",
+ "recorded_at": "44bcd608243a2333aecde2f6be61460c67f2bc58",
  "seam_cut_total": 415,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
