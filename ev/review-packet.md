# Review packet #3997
head: 6959ca3c866b4987d4af846233208a272679210a
base: aa8f3a2fe3a8ed079d76092d01637b71b170fd73

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=142605669301 success
arch-score id=142606839505 skipped
arch-score / arch-score id=142605527854 success
arm id=142604879898 skipped
budget-raise-gate / budget-raise-gate id=142606836226 success
cancel-superseded id=142605947014 success
codeql id=142606838069 skipped
codeql / Analyze (actions) id=142605527855 success
codeql / Analyze (javascript-typescript) id=142605527827 success
codeql / Analyze (python) id=142605528021 success
gate id=142607420672 failure
governance id=142606838907 skipped
governance / env-matrix id=142605528073 success
governance / instrument-self-tests id=142605527959 success
governance / policy-docs id=142605527856 success
governance / record id=142605531465 skipped
governance / wave-script id=142605527945 success
hassfest id=142606839541 skipped
hassfest / hassfest id=142605527946 success
kernel-points id=142606839418 skipped
pr-contract id=142607423951 skipped
prelude id=142605947584 success
sweep-self id=142608092318 skipped
tests id=142606838868 skipped
tests / arch-instrument id=142606438380 in_progress
tests / briefs id=142605528197 success
tests / browser id=142606438273 success
tests / claims-autofix id=142617375304 skipped
tests / closure-scope id=142605528116 success
tests / closures id=142606438312 in_progress
tests / coverage id=142606438216 success
tests / coverage-ratchet id=142607115519 success
tests / fast (3.14, 1/4) id=142606438470 success
tests / fast (3.14, 2/4) id=142606438499 success
tests / fast (3.14, 3/4) id=142606438550 success
tests / fast (3.14, 4/4) id=142606438408 success
tests / graders-head-copy id=142607115416 success
tests / mutation id=142605528003 success
tests / mutation-autofix id=142606320958 skipped
tests / mutation-pins id=142606321262 skipped
tests / nightly-ha id=142606440881 skipped
tests / nightly-status id=142605528048 success
tests / replay id=142606441868 skipped
tests / typing id=142606438426 success
validate id=142606838229 skipped
validate / validate-hacs id=142605527861 success

## Refusals
none

## Advisories
required-wait: required context `gate` reads concluded failure at 6959ca3c866b4987d4af846233208a272679210a in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . --head 6959ca3c866b4987d4af846233208a272679210a
             `tools/audit/seat/selftest_absorb.py` is in the tree at this head

FIGURES: 1 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (the reviewed head 5f1a5005be0abf918b91d5f00747b16c3eb169b9 is not an ancestor of 6959ca3c866b4987d4af846233208a272679210a, so its delta is no later round's)

## Three-dot diff
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index d1e7e8208b..c9e8c3ce0d 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -3846,6 +3846,7 @@
     "dev/audit/rounds/round11/D3/judge-retake/gates",
     "dev/audit/rounds/round11/D3/judge-retake/null-overlay-red",
     "dev/audit/rounds/round11/D3/judge-retake/sysid",
+    "dev/audit/rounds/round11/D3/pins-fabric",
     "dev/audit/rounds/round11/D3/pins-plant",
     "dev/audit/rounds/round11/D3/pins-solver",
     "dev/audit/rounds/round11/D3/s1",
@@ -3893,6 +3894,14 @@
     "dev/audit/rounds/round11/D3/s2/run/reach",
     "dev/audit/rounds/round11/D3/s2/run_prev",
     "dev/audit/rounds/round11/D3/s2/run_prev/reach",
+    "dev/audit/rounds/round11/D3/w2v",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/harness",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/head",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v1",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v2",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v3",
     "dev/audit/rounds/round11/D4",
     "dev/audit/rounds/round11/D4/leads",
     "dev/audit/rounds/round11/D4/s1",
@@ -4646,6 +4655,7 @@
     "tests/nightly_ha.py",
     "tests/nightly_status.py",
     "tests/plan_view.py",
+    "tests/plants.py",
     "tests/profiles.py",
     "tests/replay.py",
     "tests/rolling.py",
@@ -7422,6 +7432,7 @@
     "dev/audit/rounds/round11/D3/judge-retake/gates/.gitattributes",
     "dev/audit/rounds/round11/D3/judge-retake/null-overlay-red/.gitattributes",
     "dev/audit/rounds/round11/D3/judge-retake/sysid/.gitattributes",
+    "dev/audit/rounds/round11/D3/pins-fabric/.gitattributes",
     "dev/audit/rounds/round11/D3/pins-plant/.gitattributes",
     "dev/audit/rounds/round11/D3/pins-solver/.gitattributes",
     "dev/audit/rounds/round11/D3/s1/.gitattributes",
@@ -7469,6 +7480,14 @@
     "dev/audit/rounds/round11/D3/s2/run/reach/.gitattributes",
     "dev/audit/rounds/round11/D3/s2/run_prev/.gitattributes",
     "dev/audit/rounds/round11/D3/s2/run_prev/reach/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/harness/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/head/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v1/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v2/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v3/.gitattributes",
     "dev/audit/rounds/round11/D4/.gitattributes",
     "dev/audit/rounds/round11/D4/leads/.gitattributes",
     "dev/audit/rounds/round11/D4/s1/.gitattributes",
@@ -8767,6 +8786,7 @@
     "dev/audit/rounds/round11/D3/judge-retake/gates",
     "dev/audit/rounds/round11/D3/judge-retake/null-overlay-red",
     "dev/audit/rounds/round11/D3/judge-retake/sysid",
+    "dev/audit/rounds/round11/D3/pins-fabric",
     "dev/audit/rounds/round11/D3/pins-plant",
     "dev/audit/rounds/round11/D3/pins-solver",
     "dev/audit/rounds/round11/D3/s1",
@@ -8814,6 +8834,14 @@
     "dev/audit/rounds/round11/D3/s2/run/reach",
     "dev/audit/rounds/round11/D3/s2/run_prev",
     "dev/audit/rounds/round11/D3/s2/run_prev/reach",
+    "dev/audit/rounds/round11/D3/w2v",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/harness",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/head",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v1",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v2",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v3",
     "dev/audit/rounds/round11/D4",
     "dev/audit/rounds/round11/D4/leads",
     "dev/audit/rounds/round11/D4/s1",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
