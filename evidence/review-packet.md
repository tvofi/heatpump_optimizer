# Review packet #3969
head: ca91cc87a1b67d1c3070676f08a12dc1234ba56f
base: 456613c0cfa0b800cc1f82488e13e28901cadc49

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=141459254685 success
arch-score / arch-score id=141458912335 success
arm id=141458604536 skipped
budget-raise-gate / budget-raise-gate id=141458912294 success
cancel-superseded id=141458565831 success
codeql id=141458907868 skipped
codeql / Analyze (actions) id=141458912342 success
codeql / Analyze (javascript-typescript) id=141458912320 success
codeql / Analyze (python) id=141458912490 success
gate id=141459330526 failure
governance id=141458907444 skipped
governance / env-matrix id=141458912293 in_progress
governance / instrument-self-tests id=141458912321 in_progress
governance / policy-docs id=141458912282 in_progress
governance / record id=141458913408 skipped
governance / wave-script id=141458912299 success
hassfest id=141458907226 skipped
hassfest / hassfest id=141458912246 success
kernel-points id=141458913692 skipped
pr-contract id=141459332280 skipped
prelude id=141458565670 success
sweep-self id=141460019745 skipped
tests id=141458908211 skipped
tests / arch-instrument id=141459236972 success
tests / briefs id=141458912285 success
tests / browser id=141459236958 success
tests / closure-scope id=141458912305 success
tests / closures id=141459236997 in_progress
tests / coverage id=141459236989 in_progress
tests / fast (3.14, 1/4) id=141459237034 in_progress
tests / fast (3.14, 2/4) id=141459237051 in_progress
tests / fast (3.14, 3/4) id=141459237010 in_progress
tests / fast (3.14, 4/4) id=141459237007 in_progress
tests / mutation id=141458912252 success
tests / mutation-autofix id=141459367435 skipped
tests / mutation-pins id=141459367037 skipped
tests / nightly-ha id=141459238598 skipped
tests / nightly-status id=141458912265 failure
tests / replay id=141459238822 skipped
tests / typing id=141459236992 success
validate id=141458907519 skipped
validate / validate-hacs id=141458912218 success

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 141458912321: in_progress has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
required-wait: required context `gate` reads concluded failure at ca91cc87a1b67d1c3070676f08a12dc1234ba56f in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         tests/features.py
             `tests/features.py` is in the tree at this head
  unverified SLICE_KEEP=<names> PYTHONPATH=tests/hastub HASTUB_TZ=<zone> TZ=<zone> python3 features_slice.py "# 3. The DHW block: the fire plan" "# --- #1955 planner power" [features.py]
             `features_slice.py` does not look like a path in this tree
  ok         python3 tests/closure.py select --files tests/features.py
             `tests/closure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/structure.py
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
diff --git a/dev/programme/delivery/3969.md b/dev/programme/delivery/3969.md
new file mode 100644
index 0000000000..49ef2a183b
--- /dev/null
+++ b/dev/programme/delivery/3969.md
@@ -0,0 +1 @@
+- [#3969](https://github.com/tvofi/heatpump_optimizer/pull/3969) — **open**, tests: pin the #3862 null's clock in the configured zone (Nightly slow) (R11-CLOSEOUT-CLEANUP)
diff --git a/tests/features.py b/tests/features.py
index acaa66a89d..e2052cf8a4 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -66832,7 +66832,7 @@ from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _R11a
 from heatpump_optimizer.inputs import InputReader as _r11ar_Reader  # noqa: E402
 from heatpump_optimizer.optimizer import OptimizationResult as _r11ar_Result  # noqa: E402
 
-_R11AR_T0 = datetime(2026, 1, 10, 6, 0, tzinfo=timezone.utc)
+_R11AR_T0 = datetime(2026, 1, 10, 6, 0, tzinfo=_r11ar_dt.DEFAULT_TIME_ZONE)  # dhw_windows is local
 _R11AR_IDS = _r11ar_it.count()
 _R11AR_TUYA = ["Heating", "DHW (Hot Water)", "Heating + DHW", "Cooling", "Cooling + DHW"]
 #: The Modbus select: no single heating duty, so a space-only step gates the tank set-point.
@@ -77475,8 +77475,8 @@ R.check(
 # 3. The DHW block: the fire plan with the switch on is the no-fire plan.
 # The suppression only removes discretionary slots in the first two hours.
 # The fixture's prices are anchored on the clock, so whether the no-fire plan
-# has such a slot depends on the hour: the clock is pinned to one where it has.
-_X62_AT = datetime(2026, 11, 22, 19, 30, tzinfo=timezone.utc)
+# has such a slot depends on the LOCAL hour (19:30 UTC is 01:00 in Kolkata).
+_X62_AT = datetime(2026, 11, 22, 19, 30, tzinfo=_x62_dt.DEFAULT_TIME_ZONE)
 
 
 def _x62_dhw_plan(*, fire, on):

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
