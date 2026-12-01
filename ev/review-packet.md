# Review packet #3963
head: 8f77129620a4247bd3b400f0367ce746860d8289
base: c037279b0bcc98658a928817a52afe64519e981f

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: green
CodeQL id=142396784857 success
arch-score / arch-score id=142434781797 success
arm id=142396026404 success
budget-raise-gate / budget-raise-gate id=142434781995 success
cancel-superseded id=142434780283 success
codeql id=142434830883 skipped
codeql / Analyze (actions) id=142396501486 success
codeql / Analyze (javascript-typescript) id=142396501574 success
codeql / Analyze (python) id=142396501452 success
gate id=142434780506 success
governance id=142434781303 skipped
governance / env-matrix id=142396501696 success
governance / instrument-self-tests id=142396501411 success
governance / policy-docs id=142396501437 success
governance / record id=142396503678 skipped
governance / wave-script id=142396501502 success
hassfest id=142434781534 skipped
hassfest / hassfest id=142396501348 success
kernel-points id=142434781688 skipped
pr-contract id=142434781873 skipped
pr-contract / pr-contract id=142419121184 success
prelude id=142434781137 success
sweep-self id=142435487488 skipped
tests id=142434781765 skipped
tests / arch-instrument id=142396996109 success
tests / briefs id=142396501554 success
tests / browser id=142396995961 success
tests / ci-ratchet id=142412553952 skipped
tests / claims-autofix id=142402659389 skipped
tests / closure-scope id=142396501525 success
tests / closures id=142396996040 success
tests / closures-autofix id=142407609412 skipped
tests / coverage id=142396996005 success
tests / coverage-ratchet id=142412551352 success
tests / fast (3.14, 1/3) id=142396996238 success
tests / fast (3.14, 2/3) id=142396995972 success
tests / fast (3.14, 3/3) id=142396996018 success
tests / graders-head-copy id=142412551323 success
tests / lane-proofs id=142412551486 success
tests / mutation id=142396501771 success
tests / mutation-autofix id=142396995554 skipped
tests / mutation-pins id=142396995318 skipped
tests / nightly-ha id=142396998436 skipped
tests / nightly-status id=142396501571 success
tests / replay id=142396998473 skipped
tests / typing id=142396996032 success
validate id=142434781587 skipped
validate / validate-hacs id=142396501597 success

## Refusals
none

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
diff --git a/.github/workflows/codeql.yml b/.github/workflows/codeql.yml
index fa0987813a..8ec0181363 100644
--- a/.github/workflows/codeql.yml
+++ b/.github/workflows/codeql.yml
@@ -236,7 +236,7 @@ jobs:
 
       - name: Upload the stand-in under this leg's category
         if: steps.standin.outputs.ok == 'true'
-        uses: github/codeql-action/upload-sarif@33d7b85da1a04171e211befe2c739303b9a4c066 # v4
+        uses: github/codeql-action/upload-sarif@915412ff23e8b7659517e607487dbeae018f2934 # v4
         with:
           sarif_file: ${{ runner.temp }}/stand-in.sarif
           category: "/language:${{ matrix.language }}"
@@ -245,7 +245,7 @@ jobs:
       # is compiled, so no build step runs between init and analyze.
       - name: Initialize CodeQL
         if: steps.standin.outputs.ok != 'true'
-        uses: github/codeql-action/init@33d7b85da1a04171e211befe2c739303b9a4c066 # v4
+        uses: github/codeql-action/init@915412ff23e8b7659517e607487dbeae018f2934 # v4
         with:
           languages: ${{ matrix.language }}
           queries: security-extended
@@ -259,7 +259,7 @@ jobs:
 
       - name: Perform CodeQL Analysis
         if: steps.standin.outputs.ok != 'true'
-        uses: github/codeql-action/analyze@33d7b85da1a04171e211befe2c739303b9a4c066 # v4
+        uses: github/codeql-action/analyze@915412ff23e8b7659517e607487dbeae018f2934 # v4
         with:
           category: "/language:${{ matrix.language }}"
 
diff --git a/.github/workflows/hassfest.yml b/.github/workflows/hassfest.yml
index 24eb5ceb54..e697a690ab 100644
--- a/.github/workflows/hassfest.yml
+++ b/.github/workflows/hassfest.yml
@@ -85,4 +85,4 @@ jobs:
       - name: Run Hassfest
         if: env.STAND_DOWN != 'true'
         # Pinned by commit: this is a moving branch upstream.
-        uses: home-assistant/actions/hassfest@86d4564712fa02543c808e3a693dd04f9d3f8361 # master
+        uses: home-assistant/actions/hassfest@9e9565e68f5a70d874202871f4c4064d23814235 # master

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
