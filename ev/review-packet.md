# Review packet #4139
head: 15ec786c02d50aa009bba0abbc47190bf30670c3
base: f119b8260f172ada43f46066512adedd7e5537af

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=146230511522 success
arch-score / arch-score id=149145330859 success
budget-raise-gate / budget-raise-gate id=149145365145 success
cancel-superseded id=149145356072 success
codeql id=149145272837 skipped
codeql / Analyze (actions) id=149145361738 success
codeql / Analyze (javascript-typescript) id=149145367455 success
codeql / Analyze (python) id=149145343928 success
gate id=149152204569 failure
governance id=149145352773 skipped
governance / env-matrix id=149145335488 success
governance / instrument-self-tests id=149145281786 success
governance / policy-docs id=149145363910 success
governance / record id=149145282115 skipped
governance / wave-script id=149145366974 success
hassfest id=149145366794 skipped
hassfest / hassfest id=149145320402 success
kernel-points id=149145344518 skipped
pr-contract id=149145273036 skipped
pr-contract / pr-contract id=149149741442 failure
prelude id=149145358039 success
sweep-self id=149157646058 skipped
tests id=149145362906 skipped
tests / arch-instrument id=149145284207 success
tests / briefs id=149145351456 success
tests / browser id=149145283758 success
tests / ci-ratchet id=149145285175 skipped
tests / claims-autofix id=149145284816 skipped
tests / closure-scope id=149145338490 success
tests / closures id=149145283680 success
tests / closures-autofix id=149145285205 skipped
tests / coverage id=149145283684 success
tests / coverage-ratchet id=149145284706 success
tests / fast (3.14, 1/3) id=149145285024 success
tests / fast (3.14, 2/3) id=149145284792 success
tests / fast (3.14, 3/3) id=149145284976 success
tests / graders-head-copy id=149145284693 success
tests / lane-proofs id=149145284862 success
tests / mutation id=149145335976 success
tests / mutation-autofix id=149145285543 skipped
tests / mutation-pins id=149145283895 skipped
tests / nightly-ha id=149145284351 skipped
tests / nightly-status id=149145279131 failure
tests / replay id=149145283989 skipped
tests / typing id=149145283697 success
validate id=149145358215 skipped
validate / validate-hacs id=149145375362 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4139's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `gate` is not named in ## Red checks
red-unanswered: concluded red check `pr-contract / pr-contract` is not named in ## Red checks
required-red: required context `gate` concluded failure at 15ec786c02d50aa009bba0abbc47190bf30670c3 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4139's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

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
diff --git a/tools/site/package-lock.json b/tools/site/package-lock.json
index 795b1ee5b1..1b5de3cbef 100644
--- a/tools/site/package-lock.json
+++ b/tools/site/package-lock.json
@@ -6,7 +6,7 @@
     "": {
       "name": "hpo-docs-site",
       "dependencies": {
-        "mermaid": "12.3.0"
+        "mermaid": "12.4.1"
       }
     },
     "node_modules/@antfu/install-pkg": {
@@ -932,9 +932,9 @@
       }
     },
     "node_modules/mermaid": {
-      "version": "12.3.0",
-      "resolved": "https://registry.npmjs.org/mermaid/-/mermaid-12.3.0.tgz",
-      "integrity": "sha512-4113TdXeLAsMruJ79OpFL5O8+LTFXhQqZ260rF3tgUmiNAtRm4Uume04I+65PRN6yZ69J4f8rVYWW8zRk65UYw==",
+      "version": "12.4.1",
+      "resolved": "https://registry.npmjs.org/mermaid/-/mermaid-12.4.1.tgz",
+      "integrity": "sha512-8uCLCSeow+N6CrNzAB54lbNFipC1DOPXZeOTeSlfvJaNUohg0A9eebmJNxs4Ik/OyEDqmF2thvyCzkwkmNnTtg==",
       "license": "MIT",
       "dependencies": {
         "@braintree/sanitize-url": "^7.1.2",
diff --git a/tools/site/package.json b/tools/site/package.json
index 299015761d..a2d963c657 100644
--- a/tools/site/package.json
+++ b/tools/site/package.json
@@ -3,6 +3,6 @@
   "private": true,
   "description": "The documentation sub-pages build's one runtime dependency: mermaid, installed by `npm ci` from package-lock.json in the Pages workflow only, so every tarball is integrity-checked (the tests/pwlane precedent, #1548). Never installed by a test; tools/site/build_docs.mjs needs nothing from it.",
   "dependencies": {
-    "mermaid": "12.3.0"
+    "mermaid": "12.4.1"
   }
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
