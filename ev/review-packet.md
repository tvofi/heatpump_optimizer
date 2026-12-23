# Review packet #4840
head: c5a8801ae565233a86f25244cf84690123a0d684
base: 7aaeca63f4714c93fc586e68efb0b3bde8ec762a

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=158149048192 success
arch-score / arch-score id=158148692842 success
budget-raise-gate / budget-raise-gate id=158148692869 success
cancel-superseded id=158147930965 success
codeql id=158148697089 skipped
codeql / Analyze (actions) id=158148540888 success
codeql / Analyze (javascript-typescript) id=158148540913 success
codeql / Analyze (python) id=158148541004 success
gate id=158221560173 failure
governance id=158148695761 skipped
governance / env-matrix id=158148540745 success
governance / instrument-self-tests id=158148540782 success
governance / policy-docs id=158148540763 success
governance / record id=158148543602 skipped
governance / wave-script id=158148540803 success
hassfest id=158148696397 skipped
hassfest / hassfest id=158148540737 success
kernel-points id=158148696201 skipped
pr-contract id=158151427334 skipped
pr-contract / pr-contract id=158208109482 success
prelude id=158147931531 success
sweep-self id=158237288102 skipped
tests id=158148696302 skipped
tests / arch-instrument id=158149333486 success
tests / briefs id=158148541001 success
tests / browser id=158149333481 success
tests / ci-ratchet id=158208111174 skipped
tests / claims-autofix id=158165631982 skipped
tests / closure-scope id=158148540714 success
tests / closures id=158149333572 cancelled
tests / closures-autofix id=158208110933 skipped
tests / coverage id=158149333402 success
tests / coverage-ratchet id=158175187897 success
tests / fast (3.14, 1/4) id=158149333552 success
tests / fast (3.14, 2/4) id=158149333590 success
tests / fast (3.14, 3/4) id=158149333568 success
tests / fast (3.14, 4/4) id=158149333549 success
tests / graders-head-copy id=158175187863 success
tests / lane-proofs id=158175187853 success
tests / mutation id=158148540808 success
tests / mutation-autofix id=158150418296 skipped
tests / mutation-pins id=158150417122 skipped
tests / nightly-ha id=158149336629 skipped
tests / nightly-status id=158148540942 success
tests / replay id=158149337263 skipped
tests / typing id=158149333367 success
validate id=158148696314 skipped
validate / validate-hacs id=158148540545 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4840's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `gate` is not named in ## Red checks
red-unanswered: concluded red check `tests / closures` is not named in ## Red checks
required-red: required context `gate` concluded failure at c5a8801ae565233a86f25244cf84690123a0d684 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4840's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
NOTE body item ccb514a2: dismissed:out of scope for the minimal timeout bump; owner follow-up tracked separately from PR #4834 diagnosis.
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
FIGURES: 0 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/.github/workflows/governance.yml b/.github/workflows/governance.yml
index 40ae776945..83c976d9ff 100644
--- a/.github/workflows/governance.yml
+++ b/.github/workflows/governance.yml
@@ -68,10 +68,11 @@ permissions:
 jobs:
   policy-docs:
     runs-on: ubuntu-latest
-    # The field-coverage step alone runs about three minutes when a listed input
-    # changed (dev/audit/rca/R10-RCA-FAMILY-POLICY-DOCS-TIMEOUT.md); 5 was the
-    # budget of the linter this job started as.
-    timeout-minutes: 10
+    # The field-coverage step alone ran 370.6 s (6m 10.6s) on base (job
+    # 158028547696; 9m 47s total) when a listed input changed, past the 5-minute
+    # follow-up trigger in dev/audit/rca/R10-RCA-FAMILY-POLICY-DOCS-TIMEOUT.md
+    # (was 5 -> 10).
+    timeout-minutes: 20
     steps:
       - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
         with:
diff --git a/.github/workflows/tests.yml b/.github/workflows/tests.yml
index af0c07c36a..d58c6d294a 100644
--- a/.github/workflows/tests.yml
+++ b/.github/workflows/tests.yml
@@ -1672,7 +1672,7 @@ jobs:
     # cannot redden this job on a missing artifact.
     if: ${{ !cancelled() && github.event_name == 'pull_request' }}
     runs-on: ubuntu-latest
-    timeout-minutes: 10
+    timeout-minutes: 20
     env:
       HPO_JOB_GRADES: nothing
     steps:
diff --git a/dev/programme/delivery/4840.md b/dev/programme/delivery/4840.md
new file mode 100644
index 0000000000..14f6f01faf
--- /dev/null
+++ b/dev/programme/delivery/4840.md
@@ -0,0 +1 @@
+- [#4840](https://github.com/tvofi/heatpump_optimizer/pull/4840) — **open**, ci: raise graders-head-copy and policy-docs timeout-minutes from 10 to 20 (R12-OWNER-CI-GRADERS-TIMEOUT)
diff --git a/tests/entities.py b/tests/entities.py
index 383e6c7e93..c823487e3a 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -34952,7 +34952,7 @@ _PT_JOB_CANON = _yaml.safe_load(r'''
 needs: [coverage]
 if: ${{ !cancelled() && github.event_name == 'pull_request' }}
 runs-on: ubuntu-latest
-timeout-minutes: 10
+timeout-minutes: 20
 env:
   HPO_JOB_GRADES: nothing
 steps:

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
