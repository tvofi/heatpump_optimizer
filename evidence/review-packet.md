# Review packet #4141
head: 6060e22bd52fe08019d88d600dafe5c8fbdc1ad2
base: f119b8260f172ada43f46066512adedd7e5537af

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=146232614100 success
arch-score / arch-score id=149152787322 success
budget-raise-gate / budget-raise-gate id=149152788764 success
cancel-superseded id=149152714325 skipped
codeql id=146229283948 skipped
codeql / Analyze (actions) id=149152720648 success
codeql / Analyze (javascript-typescript) id=149152783631 success
codeql / Analyze (python) id=149152805035 success
gate id=149156568251 queued
governance id=146229283779 skipped
governance / env-matrix id=149152801743 success
governance / instrument-self-tests id=149152813017 success
governance / policy-docs id=149152823500 success
governance / record id=149152718898 skipped
governance / wave-script id=149152719049 success
hassfest id=146229283736 skipped
hassfest / hassfest id=149152780551 success
kernel-points id=149152718506 skipped
pr-contract id=146234902748 skipped
pr-contract / pr-contract id=149152723163 failure
prelude id=149152792397 success
sweep-self id=148678548740 skipped
tests id=146229283977 skipped
tests / arch-instrument id=149152722678 success
tests / briefs id=149152788563 success
tests / browser id=149152723267 success
tests / ci-ratchet id=149152726288 skipped
tests / claims-autofix id=149152725410 skipped
tests / closure-scope id=149152720044 success
tests / closures id=149152723459 success
tests / closures-autofix id=149152724546 skipped
tests / coverage id=149152723857 success
tests / coverage-ratchet id=149152725192 success
tests / fast (3.14, 1/3) id=149152723359 success
tests / fast (3.14, 2/3) id=149152722971 success
tests / fast (3.14, 3/3) id=149152723784 success
tests / graders-head-copy id=149152725431 skipped
tests / lane-proofs id=149152726023 skipped
tests / mutation id=149152790484 success
tests / mutation-autofix id=149152724669 skipped
tests / mutation-pins id=149152723666 skipped
tests / nightly-ha id=149152723701 skipped
tests / nightly-status id=149152719124 skipped
tests / replay id=149152722551 skipped
tests / typing id=149152723544 success
validate id=146229284923 skipped
validate / validate-hacs id=149152778934 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4141's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `pr-contract / pr-contract` is not named in ## Red checks

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
FIGURES: no `## Figures` section -- `policy_lint.mjs --pr-body` is the check that refuses that

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/tests/pwlane/package-lock.json b/tests/pwlane/package-lock.json
index 5df00477bf..19f69a7bc9 100644
--- a/tests/pwlane/package-lock.json
+++ b/tests/pwlane/package-lock.json
@@ -6,16 +6,16 @@
     "": {
       "name": "hpo-browser-lane",
       "dependencies": {
-        "playwright": "1.65.1"
+        "playwright": "1.65.2"
       }
     },
     "node_modules/playwright": {
-      "version": "1.65.1",
-      "resolved": "https://registry.npmjs.org/playwright/-/playwright-1.65.1.tgz",
-      "integrity": "sha512-vJ1FuoOrNwOKHUIVEvSt3jT1L+wjjDpwhwIstKtfvTh8XIG4FG4bIFuvNdMxi81LGfAhUgUZleVFaOLY4RIUUw==",
+      "version": "1.65.2",
+      "resolved": "https://registry.npmjs.org/playwright/-/playwright-1.65.2.tgz",
+      "integrity": "sha512-Bfg9lfUnqknFzjWrvz2GMckl656TWYwDHiR+T8MQK1V+Sp1D+ODuxpcsnMQ31BYH+LBiKs6kXRMInesqO8F41w==",
       "license": "Apache-2.0",
       "dependencies": {
-        "playwright-core": "1.65.1"
+        "playwright-core": "1.65.2"
       },
       "bin": {
         "playwright": "cli.js"
@@ -25,9 +25,9 @@
       }
     },
     "node_modules/playwright-core": {
-      "version": "1.65.1",
-      "resolved": "https://registry.npmjs.org/playwright-core/-/playwright-core-1.65.1.tgz",
-      "integrity": "sha512-hqPpz7blSMPxWVdoeE1yiBSzXsKiVOd2k+kjCvmUywD2GPO2Dd9HfcWnq9NN0GHbNZDFgZ9JfBFr+X5/BLo0qw==",
+      "version": "1.65.2",
+      "resolved": "https://registry.npmjs.org/playwright-core/-/playwright-core-1.65.2.tgz",
+      "integrity": "sha512-aHu9F46Mx5ha9iiB+VLZMUUtex3PBw4am9MHptc0IXaJhz++6YXsH96eEyThwCwMkIUiB8TdZcwXqnb3xKDzmA==",
       "license": "Apache-2.0",
       "bin": {
         "playwright-core": "cli.js"
diff --git a/tests/pwlane/package.json b/tests/pwlane/package.json
index 02eb3981b6..c568bd04fe 100644
--- a/tests/pwlane/package.json
+++ b/tests/pwlane/package.json
@@ -3,6 +3,6 @@
   "private": true,
   "description": "The browser CI job's playwright, installed by `npm ci` from package-lock.json so every tarball is integrity-checked (#1548). Not a test; tests/card_browser.mjs is.",
   "dependencies": {
-    "playwright": "1.65.1"
+    "playwright": "1.65.2"
   }
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
