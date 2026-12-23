# Review packet #4865
head: 4a2a3066092d6e152f2a86c0b1c7a221e96f8667
base: c2f41ca8ac4ee9382702b0d19c31ab8dfb575871

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=158329563528 success
arch-score / arch-score id=158411979949 cancelled
budget-raise-gate / budget-raise-gate id=158411979866 cancelled
cancel-superseded id=158393001296 success
codeql id=158411983929 skipped
codeql / Analyze (actions) id=158287837230 success
codeql / Analyze (javascript-typescript) id=158287837274 success
codeql / Analyze (python) id=158287837257 success
gate id=158440620643 cancelled
governance id=158411981910 skipped
governance / env-matrix id=158287837488 success
governance / instrument-self-tests id=158287837397 success
governance / policy-docs id=158287837306 success
governance / record id=158287840112 skipped
governance / wave-script id=158287837448 success
hassfest id=158411982654 skipped
hassfest / hassfest id=158287837262 success
kernel-points id=158411982219 skipped
pr-contract id=158440620818 skipped
pr-contract / pr-contract id=158408198428 success
prelude id=158393002012 success
sweep-self id=158440752384 cancelled
tests id=158411982706 skipped
tests / arch-instrument id=158330387000 success
tests / briefs id=158287837202 success
tests / browser id=158330386940 success
tests / ci-ratchet id=158396516094 skipped
tests / claims-autofix id=158396515887 skipped
tests / closure-scope id=158287837426 success
tests / closures id=158330386917 success
tests / closures-autofix id=158390227506 skipped
tests / coverage id=158330386978 success
tests / coverage-ratchet id=158385913150 success
tests / fast (3.14, 1/3) id=158330387016 success
tests / fast (3.14, 2/3) id=158330387010 success
tests / fast (3.14, 3/3) id=158330386992 success
tests / graders-head-copy id=158385913127 success
tests / lane-proofs id=158396512370 success
tests / mutation id=158287837249 success
tests / mutation-autofix id=158329095087 skipped
tests / mutation-pins id=158329094700 skipped
tests / nightly-ha id=158330390019 skipped
tests / nightly-status id=158287837273 success
tests / replay id=158330389941 skipped
tests / typing id=158330386977 success
validate id=158411983713 skipped
validate / validate-hacs id=158287837440 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4865's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `arch-score / arch-score` is not named in ## Red checks
red-unanswered: concluded red check `budget-raise-gate / budget-raise-gate` is not named in ## Red checks
required-red: required context `gate` concluded failure at 4a2a3066092d6e152f2a86c0b1c7a221e96f8667 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4865's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         node tools/policy/policy_lint.mjs --budgets
             `tools/policy/policy_lint.mjs` is in the tree at this head
  ok         node tools/policy/policy_lint.mjs
             `tools/policy/policy_lint.mjs` is in the tree at this head
  ok         node tools/policy/check-wave-script.mjs
             `tools/policy/check-wave-script.mjs` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff origin/main
             `tools/audit/archscore/score.py` is in the tree at this head

FIGURES: 4 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/governance/dimensions/DX0.md b/dev/governance/dimensions/DX0.md
index a4b6c11161..e3fb050f63 100644
--- a/dev/governance/dimensions/DX0.md
+++ b/dev/governance/dimensions/DX0.md
@@ -7,25 +7,26 @@ even where removal is impossible, never as an open issue. Read `COMMON.md` first
 ## Owner-only
 
 This dimension (`owner_only: true` in `dev/audit/config/scopes.json`)
-publishes nothing. Its seats run only under the private root
-`tools/audit/seat/owner_only.py launch` builds. Every finding, lead, vote,
-count, harness and evidence byte stays there; none enters a tree, ref, issue,
-body, comment, verdict, register, carry, roster line or commit. The judge
-writes one owner report there, and a local notice names its path.
+publishes nothing. Seats run only under `tools/audit/seat/owner_only.py launch`'s
+private root. Every finding, lead, vote, count, harness and evidence byte stays
+there; none enters a tree, ref, issue, body, comment, verdict, register, carry,
+roster line or commit. The judge writes one owner report there; a local notice
+names its path. By design, every pushed evaluation keeps DX0 unscored (`keep` on
+NO-READ); its yield is read only in the owner's private record.
 
 `dev/audit/harnesses/owner_only_channel.py` plants a fresh canary per run
 against each closed path, with a D15 null control. Instruction only, backed
-by `tools/audit/seat/ref_privacy.py` refusing the id at push: a roster or
-carry line written by hand, another dimension's report (`COMMON.md`), and a
-fix's public record, which names the change and never the weakness. Prose
-naming a weakness without its id is caught by neither.
+by `tools/audit/seat/ref_privacy.py` refusing the id at push: a hand-written
+roster or carry line, another dimension's report (`COMMON.md`), and a fix's
+public record (naming the change, never the weakness). Prose naming a weakness
+without its id is caught by neither.
 
 ## The universe
 
 The `source` axis, mirrored by `tools/audit/seat/corpus_mirror.py` into the
-private corpus; seats read it and call nothing. It is the repository's present
-published state, no GitHub history (owner order, 2026-12-09). **S1** the tree
-at the baseline. **S2** main's tip, one depth-1 fetch. **S3** open issues and
+private corpus; seats read it and call nothing. Present published state, no
+GitHub history (owner order, 2026-12-09). **S1** tree at baseline. **S2** main's
+tip, one depth-1 fetch. **S3** open issues and
 pull requests: titles, bodies, comments and review comments as they read now.
 **S4** releases and assets, the Pages site and plan page, open alert lists,
 labels, milestones, the wiki's tip. **S5** none: runs, logs, check output and
diff --git a/dev/programme/delivery/4865.md b/dev/programme/delivery/4865.md
new file mode 100644
index 0000000000..44e88e1934
--- /dev/null
+++ b/dev/programme/delivery/4865.md
@@ -0,0 +1 @@
+- [#4865](https://github.com/tvofi/heatpump_optimizer/pull/4865) — **open**, R12-EVAL-DX0-READ: DX0 reading arm (R12-EVAL-DX0-READ)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
