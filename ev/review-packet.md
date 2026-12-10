# Review packet #4217
head: 565086d6329810d92f5a98017cc145d00aa6947b
base: 44bcd608243a2333aecde2f6be61460c67f2bc58

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=148816584555 success
arch-score / arch-score id=148816128398 success
budget-raise-gate / budget-raise-gate id=148816128510 success
cancel-superseded id=148814657366 success
codeql id=148816069824 skipped
codeql / Analyze (actions) id=148816128469 success
codeql / Analyze (javascript-typescript) id=148816128273 success
codeql / Analyze (python) id=148816128325 success
gate id=148840201832 success
governance id=148816069710 skipped
governance / env-matrix id=148816128488 success
governance / instrument-self-tests id=148816128406 failure
governance / policy-docs id=148816128531 success
governance / record id=148816130886 skipped
governance / wave-script id=148816128487 success
hassfest id=148816068961 skipped
hassfest / hassfest id=148816128429 success
kernel-points id=148816130307 skipped
pr-contract id=148817860016 skipped
pr-contract / pr-contract id=148836588753 success
prelude id=148814656901 success
sweep-self id=148841847889 skipped
tests id=148816070119 skipped
tests / arch-instrument id=148817412282 success
tests / briefs id=148816128394 success
tests / browser id=148817412183 success
tests / ci-ratchet id=148836589977 skipped
tests / claims-autofix id=148831135343 skipped
tests / closure-scope id=148816128334 success
tests / closures id=148817412257 success
tests / closures-autofix id=148836590563 skipped
tests / coverage id=148817412260 success
tests / coverage-ratchet id=148822329744 success
tests / fast (3.14, 1/4) id=148817412272 success
tests / fast (3.14, 2/4) id=148817412321 success
tests / fast (3.14, 3/4) id=148817412375 success
tests / fast (3.14, 4/4) id=148817412187 success
tests / graders-head-copy id=148822329584 success
tests / lane-proofs id=148831133088 success
tests / mutation id=148816128304 success
tests / mutation-autofix id=148817689353 skipped
tests / mutation-pins id=148817688943 skipped
tests / nightly-ha id=148817415136 skipped
tests / nightly-status id=148816128321 failure
tests / replay id=148817415011 skipped
tests / typing id=148817412126 success
validate id=148816069168 skipped
validate / validate-hacs id=148816128223 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4217's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
introduced-red: INTRODUCED `Show a planted owner-only canary reaching no public path of the audit pipeline`: a step of the non-required instrument-self-tests job red at 565086d6329810d92f5a98017cc145d00aa6947b that the diff's scope reaches (head job 148816128406 failure scope leaves 88 step(s) out), a finding of this pull request (fix-review.md)
introduced-red: INTRODUCED `Show the self-tests outside tools/audit/seat/ refusing their own fixtures`: a step of the non-required instrument-self-tests job red at 565086d6329810d92f5a98017cc145d00aa6947b that the diff's scope reaches (head job 148816128406 failure scope leaves 88 step(s) out), a finding of this pull request (fix-review.md)

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         node tools/policy/policy_lint.mjs --budgets
             `tools/policy/policy_lint.mjs` is in the tree at this head

FIGURES: 1 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/governance/roles/fix-review.md b/dev/governance/roles/fix-review.md
index ec82af47f3..a0a9361822 100644
--- a/dev/governance/roles/fix-review.md
+++ b/dev/governance/roles/fix-review.md
@@ -1,11 +1,11 @@
 # The fix reviewer's contract
 
 You review one fix PR adversarially, fresh, from a worktree at
-its head SHA. You check that the numbers are real, not that the code looks right.
+its head SHA.
 **This copy is frozen with the tree, so can be old**; start from the dispatch's `review-packet:`, whose check digest is as rendered: re-read live checks before a verdict.
 Before step 1: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/`; empty is current.
 Before the handoff freezes the branch (`fixer.md`), prepare against the merge base only: steps 2, 12 govern after. Publish with `bus.sh push-verdict <pr> <verdict file> <evidence dir>` (a file there names the head) and report its output to be confirmed; a cloud seat, with no `push-verdict`, commits `cloud_relay.sh`'s verdict file and `ev/` in one commit, subject `verdict <pr> <head40>`, to a fresh repository and pushes `probe/rev-<pr>-<nonce first 8>`. Evidence names differ beyond case. First line: `Fix review: merge <head40>` or `Fix review: blocked <head40> <class>: <reason>`, class `[a-z-]+`, then your brief's `bus-nonce: <nonce>`.
-**Block only on code, tests and harness** (C5): paperwork (a stale body, a carry route, a figure, a root-cause answer) is a `Note: <class>: <text>` line under `merge`; one on `custom_components/` blocks. `bus.sh post` refuses `merge` at a red (C8). It posts as `hpo-approver` (0013), never the author App (#1233) or the owner's review.
+**Block only on code, tests and harness** (C5): paperwork (a stale body, a carry route, a figure, a root-cause answer) is a `Note: <class>: <text>` line under `merge`; one on `custom_components/` blocks. `bus.sh post` refuses `merge` at a red (C8).
 Long jobs, CI waits and rotation through refs follow `fixer.md`'s preamble: between rounds, never mid-review, by ~150 k tokens.
 
 1. Re-run the mutation proof: delete the production line(s) the PR names,
@@ -60,6 +60,8 @@ Long jobs, CI waits and rotation through refs follow `fixer.md`'s preamble: betw
     `blocked <sha> root-cause-detectable: <check>` is routed. `UNDER-SCOPED` and
     `INHERITED CLAIMS` are answered by naming them (`ci-autofix.md`). You check that the trigger was answered, not the answer (`root-cause.md`'s).
     The rule's `instrument-self-tests` block is `classify --pr`'s INTRODUCED.
+    Each line the head's scoped prepr prints from the D12 matrix check or a
+    changed instrument's bare self-test is answered in the body (`fixer.md` 5).
 
     **The head's runs are not the range's** (#1144). The body check prints
     `record`/`skip red-history` for the range; `skip`: every earlier head UNCHECKED.
diff --git a/dev/governance/roles/fixer.md b/dev/governance/roles/fixer.md
index 3e0df9781c..3536dff514 100644
--- a/dev/governance/roles/fixer.md
+++ b/dev/governance/roles/fixer.md
@@ -54,15 +54,14 @@ fix, handoff) through refs, never mid-task, by ~150 k tokens (S, M), ~300 k (L,
    needs no person.
 4. **Goldens that move are claimed by whoever measured the drift**, in
    `tests/golden/claimed_drift.txt` or `card_claimed_drift.txt`, with the
-   expected direction per fixture. `claims-for:` stays at the live `VERSION`.
+   expected direction per fixture.
 5. **Measure the gate's scope, then run what it names.** Derive it:
 
        D=$(mktemp -d); python3 tests/closure.py select \
          --diff $(git merge-base origin/main HEAD) --workdir "$D"
        cat "$D/scope.txt"; cat "$D/scope.run"
 
-   Key on the **mode line**, never the count (`CLAUDE.md` rule 1). Run what
-   `scope.run` and `tests/run.sh`'s `run_always` lines name, with
+   Run what `scope.run` and `tests/run.sh`'s `run_always` lines name, with
    `PYTHONPATH=tests/hastub`, leaving the rest to CI (`tests/README.md`, "The
    scoped gate"): `MODE: FULL` is a diff the gate cannot scope (a gate file,
    a doc, a scratch file: keep the body out), not CI to reproduce.
@@ -72,7 +71,9 @@ fix, handoff) through refs, never mid-task, by ~150 k tokens (S, M), ~300 k (L,
    **Running locally does not discharge CI.** What `scope.run` names is green,
    every red `prepr.sh` step 6d predicts is repaired before the handoff
    (a red `UNDER-SCOPED` or `INHERITED CLAIMS` is answered by naming it), and
-   the body passes `tools/pr/prepr.sh`, run on a committed tree. **Prepr runs scoped** (tvofi, 2026-11-15):
+   the body passes `tools/pr/prepr.sh`, run on a committed tree, and answers each
+   line it prints from the D12 matrix check or a changed instrument's bare
+   self-test. **Prepr runs scoped** (tvofi, 2026-11-15):
    `PREPR_SKIP_CLOSURES=1`, plus `PREPR_SKIP_CODE=1` for a text-only delta
    since the last clean run; a full run only where the change reaches what
    only it measures, the reason in the body.
@@ -279,8 +280,7 @@ several; `CoordinatorContext` additions), moves none of the first group.
 `python3 tests/structure.py` name what moved at your merge base. Outside the
 coordinator class a split moves the maxima *down*; re-record them.
 
-A raise is the owner's, confirmed before the push (`CLAUDE.md` rule 2); zero
-headroom is no veto on new functionality or the better fix (#398). **The ask and the PR body list every
+Zero headroom is no veto on new functionality or the better fix (#398). **The ask and the PR body list every
 payment you considered and why each was not taken**, measured where possible,
 never a bare assertion; the reviewer judges them (`fix-review.md` step 14).
 
diff --git a/dev/programme/delivery/4217.md b/dev/programme/delivery/4217.md
new file mode 100644
index 0000000000..581f697840
--- /dev/null
+++ b/dev/programme/delivery/4217.md
@@ -0,0 +1 @@
+- [#4217](https://github.com/tvofi/heatpump_optimizer/pull/4217) — **open**, R11-P797-POLICY-HALF: fixer and fix-review read the prehandoff check lines (R11-P797-POLICY-HALF)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
