# Review packet #4231
head: 00a1fbe7fdb88571458b5b8e23247a99d4a99219
base: 3fe682eb283976047bcb9c9900f2a87886bb389a

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=149511460324 success
arch-score / arch-score id=149596988456 success
budget-raise-gate / budget-raise-gate id=149596906561 success
cancel-superseded id=149596905027 success
codeql id=149596967882 skipped
codeql / Analyze (actions) id=149596880394 success
codeql / Analyze (javascript-typescript) id=149596880256 success
codeql / Analyze (python) id=149596878833 success
gate id=149596906170 failure
governance id=149596907240 skipped
governance / env-matrix id=149596879221 success
governance / instrument-self-tests id=149596879036 success
governance / policy-docs id=149596879622 success
governance / record id=149596880069 skipped
governance / wave-script id=149596880214 success
hassfest id=149596906180 skipped
hassfest / hassfest id=149596880204 success
kernel-points id=149596906298 skipped
pr-contract id=149596908497 skipped
pr-contract / pr-contract id=149629626665 queued
prelude id=149596905415 success
sweep-self id=149604689135 skipped
tests id=149596906090 skipped
tests / arch-instrument id=149596883649 success
tests / briefs id=149596880134 success
tests / browser id=149596881164 success
tests / ci-ratchet id=149628160114 skipped
tests / claims-autofix id=149596884663 skipped
tests / closure-scope id=149596879973 success
tests / closures id=149596879265 failure
tests / closures-autofix id=149628157809 failure
tests / coverage id=149596881224 success
tests / coverage-ratchet id=149596883124 success
tests / fast (3.14, 1/4) id=149596882681 success
tests / fast (3.14, 2/4) id=149596882757 success
tests / fast (3.14, 3/4) id=149596882244 success
tests / fast (3.14, 4/4) id=149596882662 success
tests / graders-head-copy id=149596882954 success
tests / lane-proofs id=149596884388 success
tests / mutation id=149596879718 success
tests / mutation-autofix id=149596883835 skipped
tests / mutation-pins id=149596881383 skipped
tests / nightly-ha id=149596881141 skipped
tests / nightly-status id=149596876955 failure
tests / replay id=149596882421 skipped
tests / typing id=149596881894 success
validate id=149596962274 skipped
validate / validate-hacs id=149596880073 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4231's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `gate` is not named in ## Red checks
red-unanswered: concluded red check `tests / closures` is not named in ## Red checks
required-red: required context `gate` concluded failure at 00a1fbe7fdb88571458b5b8e23247a99d4a99219 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4231's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
NOTE body item 88bf7560: dismissed:no gap row written, so nothing to route.
NOTE body item 4e31c673: dismissed:out-of-tree kit overlay; P-R11-MUTPIN-DRAIN-MODULE already proposes its in-tree form.
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/mutation_table.py --list <KIND>
             `tests/mutation_table.py` is in the tree at this head
  ok         python3 tests/mutation_table.py --pin-killed --base origin/main
             `tests/mutation_table.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff a5dbe3d3 --workdir $D
             `tests/closure.py` is in the tree at this head

FIGURES: 4 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.3114b16b.json b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.3114b16b.json
new file mode 100644
index 0000000000..b59983cb48
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.3114b16b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations CMP_BOUND 3114b16b",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if pair_night_low or pair_night > maximum:",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if pair_night_low or pair_night >= maximum:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.4b2871d8.json b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.4b2871d8.json
new file mode 100644
index 0000000000..497dbfeffe
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.4b2871d8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations CMP_BOUND 4b2871d8",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        pair_night < minimum and minimum <= COMFORT_TEMP_NIGHT_SELECTOR_MAX",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`pair_night < minimum and minimum < COMFORT_TEMP_NIGHT_SELECTOR_MAX`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.8b53432c.json b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.8b53432c.json
new file mode 100644
index 0000000000..aaa889b2b7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.8b53432c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations CMP_BOUND 8b53432c",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if pair_night > pair_day:",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if pair_night >= pair_day:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.ea4c01d9.json b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.ea4c01d9.json
new file mode 100644
index 0000000000..ffd9f8fddd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.ea4c01d9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations CMP_BOUND ea4c01d9",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if pair_start >= pair_end:",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if pair_start > pair_end:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.fff830d9.json b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.fff830d9.json
new file mode 100644
index 0000000000..06d1da0697
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.fff830d9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations CMP_BOUND fff830d9",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if pair_day < minimum or pair_day > maximum:",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if pair_day < minimum or pair_day >= maximum:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.GUARD_OFF.3114b16b.json b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.GUARD_OFF.3114b16b.json
new file mode 100644
index 0000000000..7731bb8e63
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.GUARD_OFF.3114b16b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations GUARD_OFF 3114b16b",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if pair_night_low or pair_night > maximum:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/violations.CMP_BOUND.4335c2e8.json b/tests/mutation_ledger/killed_by/comfort_band.py/violations.CMP_BOUND.4335c2e8.json
new file mode 100644
index 0000000000..8fffa56675
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/violations.CMP_BOUND.4335c2e8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:violations CMP_BOUND 4335c2e8",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    night_below_band = night < minimum and minimum <= COMFORT_TEMP_NIGHT_SELECTOR_MAX",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`night_below_band = night < minimum and minimum < COMFORT_TEMP_NIGHT_SELECTOR_MAX`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/violations.CMP_BOUND.8cd7aca3.json b/tests/mutation_ledger/killed_by/comfort_band.py/violations.CMP_BOUND.8cd7aca3.json
new file mode 100644
index 0000000000..2c394b436e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/violations.CMP_BOUND.8cd7aca3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:violations CMP_BOUND 8cd7aca3",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if day < minimum or day > maximum:",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if day < minimum or day >= maximum:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/violations.GUARD_OFF.646ca739.json b/tests/mutation_ledger/killed_by/comfort_band.py/violations.GUARD_OFF.646ca739.json
new file mode 100644
index 0000000000..f0b68137cf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/violations.GUARD_OFF.646ca739.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:violations GUARD_OFF 646ca739",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if night > day:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/4231.md b/dev/programme/delivery/4231.md
new file mode 100644
index 0000000000..e89dd25508
--- /dev/null
+++ b/dev/programme/delivery/4231.md
@@ -0,0 +1 @@
+- [#4231](https://github.com/tvofi/heatpump_optimizer/pull/4231) — **open**, R11-MUTPIN-comfort-band: mutation test debt for comfort_band.py (R11-MUTPIN-comfort-band)
diff --git a/tests/config_flow_steps.py b/tests/config_flow_steps.py
index 3b302734ae..ab45f98a1b 100644
--- a/tests/config_flow_steps.py
+++ b/tests/config_flow_steps.py
@@ -1519,6 +1519,65 @@ async def temperature_error_branches():
         await recover(flow, "temperature", TEMPERATURE_ANSWERS, SETUP_FINISH)
 
 
+def comfort_band_edges():
+    """Each band rule at its own edge, on the base band and the weekend pair.
+
+    The probes above sit well inside or outside the band; these sit on the
+    boundary each comparison draws, so a strict rule turned inclusive (or the
+    reverse) changes the findings. The weekend pair goes through
+    ``_pair_violations``, which the holiday pair shares. Defaults: target 21,
+    band 19-23, day 21, night 19.5, day 7-22; the night selector stops at
+    ``COMFORT_TEMP_NIGHT_SELECTOR_MAX``, so a minimum above it is exempt from
+    the night lower edge and a minimum at it is not.
+    """
+    from heatpump_optimizer import comfort_band
+
+    R.section("comfort band: every rule at its own edge")
+    c = const
+    top = c.COMFORT_TEMP_NIGHT_SELECTOR_MAX
+    at_top = {c.CONF_MIN_TEMP: top, c.CONF_TARGET_TEMP: top, c.CONF_MAX_TEMP: top + 1,
+              c.CONF_COMFORT_TEMP_DAY: top, c.CONF_COMFORT_TEMP_NIGHT: top}
+    above_top = {c.CONF_MIN_TEMP: top + 1, c.CONF_TARGET_TEMP: top + 1,
+                 c.CONF_MAX_TEMP: top + 1, c.CONF_COMFORT_TEMP_DAY: top + 1,
+                 c.CONF_COMFORT_TEMP_NIGHT: top}
+    probes = [
+        ("night above day refused", {c.CONF_COMFORT_TEMP_NIGHT: 21.5},
+         [(c.CONF_COMFORT_TEMP_NIGHT, "night_above_day")]),
+        ("day and night on the minimum pass",
+         {c.CONF_COMFORT_TEMP_DAY: 19.0, c.CONF_COMFORT_TEMP_NIGHT: 19.0}, []),
+        ("night on the minimum passes", {c.CONF_COMFORT_TEMP_NIGHT: 19.0}, []),
+        ("day on the maximum passes", {c.CONF_COMFORT_TEMP_DAY: 23.0}, []),
+        ("night below a minimum at the selector top refused",
+         {**at_top, c.CONF_COMFORT_TEMP_NIGHT: top - 1},
+         [(c.CONF_COMFORT_TEMP_NIGHT, "comfort_outside_band")]),
+        ("night below a minimum above the selector top exempt", above_top, []),
+        ("weekend night equal to weekend day passes",
+         {c.CONF_COMFORT_TEMP_DAY_WEEKEND: 21.0, c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 21.0}, []),
+        ("weekend day starting at its end refused",
+         {c.CONF_DAY_START_HOUR_WEEKEND: 10, c.CONF_DAY_END_HOUR_WEEKEND: 10},
+         [(c.CONF_DAY_END_HOUR_WEEKEND, "day_window_empty")]),
+        ("weekend day and night on the minimum pass",
+         {c.CONF_COMFORT_TEMP_DAY_WEEKEND: 19.0, c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 19.0}, []),
+        ("weekend night on the minimum passes", {c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 19.0}, []),
+        ("weekend day on the maximum passes", {c.CONF_COMFORT_TEMP_DAY_WEEKEND: 23.0}, []),
+        ("weekend day and night on the maximum pass",
+         {c.CONF_COMFORT_TEMP_DAY_WEEKEND: 23.0, c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 23.0}, []),
+        ("weekend night below the band refused", {c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: 18.5},
+         [(c.CONF_COMFORT_TEMP_NIGHT_WEEKEND, "comfort_outside_band")]),
+        ("weekend night below a minimum at the selector top refused",
+         {**at_top, c.CONF_COMFORT_TEMP_DAY_WEEKEND: top,
+          c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: top - 1},
+         [(c.CONF_COMFORT_TEMP_NIGHT_WEEKEND, "comfort_outside_band")]),
+        ("weekend night below a minimum above the selector top exempt",
+         {**above_top, c.CONF_COMFORT_TEMP_DAY_WEEKEND: top + 1,
+          c.CONF_COMFORT_TEMP_NIGHT_WEEKEND: top}, []),
+    ]
+    for name, candidate, expected in probes:
+        got = [(v.field, v.code) for v in comfort_band.violations(candidate, {})]
+        R.check(f"comfort band edge: {name}", got == expected,
+                f"got {got}, want {expected}")
+
+
 # ---------------------------------------------------------------------------
 # reauth: refused entry point, refused confirm, unreachable, then fixed.
 # ---------------------------------------------------------------------------
@@ -9126,6 +9185,7 @@ async def main() -> int:
     await walk_questionnaire()
     await walk_expert()
     await temperature_error_branches()
+    comfort_band_edges()
     await reauth_round_trip()
     await seam_config_one_place()
     await options_menus()
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.3114b16b.json b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.3114b16b.json
new file mode 100644
index 0000000000..b59983cb48
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.3114b16b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations CMP_BOUND 3114b16b",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if pair_night_low or pair_night > maximum:",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if pair_night_low or pair_night >= maximum:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.4b2871d8.json b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.4b2871d8.json
new file mode 100644
index 0000000000..497dbfeffe
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.4b2871d8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations CMP_BOUND 4b2871d8",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        pair_night < minimum and minimum <= COMFORT_TEMP_NIGHT_SELECTOR_MAX",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`pair_night < minimum and minimum < COMFORT_TEMP_NIGHT_SELECTOR_MAX`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.8b53432c.json b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.8b53432c.json
new file mode 100644
index 0000000000..aaa889b2b7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.8b53432c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations CMP_BOUND 8b53432c",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if pair_night > pair_day:",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if pair_night >= pair_day:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.ea4c01d9.json b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.ea4c01d9.json
new file mode 100644
index 0000000000..ffd9f8fddd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.ea4c01d9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations CMP_BOUND ea4c01d9",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if pair_start >= pair_end:",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if pair_start > pair_end:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.fff830d9.json b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.fff830d9.json
new file mode 100644
index 0000000000..06d1da0697
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.CMP_BOUND.fff830d9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations CMP_BOUND fff830d9",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if pair_day < minimum or pair_day > maximum:",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if pair_day < minimum or pair_day >= maximum:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.GUARD_OFF.3114b16b.json b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.GUARD_OFF.3114b16b.json
new file mode 100644
index 0000000000..7731bb8e63
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/_pair_violations.GUARD_OFF.3114b16b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations GUARD_OFF 3114b16b",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if pair_night_low or pair_night > maximum:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/violations.CMP_BOUND.4335c2e8.json b/tests/mutation_ledger/killed_by/comfort_band.py/violations.CMP_BOUND.4335c2e8.json
new file mode 100644
index 0000000000..8fffa56675
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/violations.CMP_BOUND.4335c2e8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:violations CMP_BOUND 4335c2e8",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    night_below_band = night < minimum and minimum <= COMFORT_TEMP_NIGHT_SELECTOR_MAX",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`night_below_band = night < minimum and minimum < COMFORT_TEMP_NIGHT_SELECTOR_MAX`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/violations.CMP_BOUND.8cd7aca3.json b/tests/mutation_ledger/killed_by/comfort_band.py/violations.CMP_BOUND.8cd7aca3.json
new file mode 100644
index 0000000000..2c394b436e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/violations.CMP_BOUND.8cd7aca3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:violations CMP_BOUND 8cd7aca3",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if day < minimum or day > maximum:",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if day < minimum or day >= maximum:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/comfort_band.py/violations.GUARD_OFF.646ca739.json b/tests/mutation_ledger/killed_by/comfort_band.py/violations.GUARD_OFF.646ca739.json
new file mode 100644
index 0000000000..f0b68137cf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/comfort_band.py/violations.GUARD_OFF.646ca739.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/comfort_band.py:violations GUARD_OFF 646ca739",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if night > day:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=3."
+}

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
