# Review packet #4068
head: 09960176bf04715abf4fe704ee48f42ffdaabf5b
base: 60bf20fb40194468d6edf4f81dba2632449dd37d

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
arch-score / arch-score id=144697391929 queued
budget-raise-gate / budget-raise-gate id=144697391729 queued
cancel-superseded id=144693451716 queued
codeql id=144695560968 skipped
codeql / Analyze (actions) id=144697391809 queued
codeql / Analyze (javascript-typescript) id=144697391804 queued
codeql / Analyze (python) id=144697391964 queued
governance id=144695561587 skipped
governance / env-matrix id=144697391786 queued
governance / instrument-self-tests id=144697391675 queued
governance / policy-docs id=144697391763 queued
governance / record id=144697393701 skipped
governance / wave-script id=144697391818 queued
hassfest id=144695560966 skipped
hassfest / hassfest id=144697391723 queued
kernel-points id=144697393762 skipped
prelude id=144693452220 queued
tests id=144695561979 skipped
tests / briefs id=144697391817 queued
tests / closure-scope id=144697391794 queued
tests / mutation id=144697391856 queued
tests / nightly-status id=144697391811 queued
validate id=144695561042 skipped
validate / validate-hacs id=144697391361 queued

## Refusals
none

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 144697391675: queued has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
NOTE body item 7504eff5: dismissed:answered in this body, no later stage reads it
NOTE body item 76aab916: dismissed:the approved design already assigns it to this group's later parts
CARRY-AUDIT: 2 finding item(s): 2 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         bash tools/audit/seat/bus.sh --self-test
             `tools/audit/seat/bus.sh` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  unverified git grep -n 'HPO_BUS_PENDING\|CHEAP_CHECKS\|pending_checks' -- . ':!dev/audit' ':!dev/programme'
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git grep -n 'HPO_BUS_PENDING' -- tools
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git grep -o -h '[A-Z_]*CLASSIFY:-' -- tools/audit/seat | sort -u
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git diff --stat $(git merge-base origin/main HEAD)...HEAD
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals

FIGURES: 3 resolved, 4 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: delta (later round over the reviewed head ef15214356d61996b007b072eb76204c3ebe26aa)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at ef15214356d61996b007b072eb76204c3ebe26aa
Fix review: blocked ef15214356d61996b007b072eb76204c3ebe26aa tests-unpinned: confirm exits 0 on a signed-not-posted verdict and every self-test check stays green, which cloud_relay records as POSTED

bus-nonce: 16393747fa99ed2f5a09b9223cd20ed2

## Block

- `confirm_post`'s refused branch (tools/audit/seat/bus.sh:1045 at ef15214356d61996b007b072eb76204c3ebe26aa) prints `BUS signed-not-posted <pr> <commit> <cause>` and `return 1`. Mutant `return 1` -> `return 0` on that line: `bash tools/audit/seat/bus.sh --self-test` prints `252 checks, 0 failed` (ev/mut-snp-rc0.diff, ev/mutants.txt). No check pins the exit code. The poster-refusal arm ("part B: a poster refusal after the signature names the signed tip signed-not-posted ...") asserts only the printed line.
- The exit code is load-bearing. tools/audit/seat/cloud_relay.sh:337 (`confirm_run ... && posted ... || unposted`) and :490 (`if why=$(confirm_run ...); then posted ...`) treat confirm rc 0 as POSTED. So that edit would ledger a refused merge verdict as posted and close it out of the confirm-owed retry. That is the signed-and-never-posted state (carry 2) this PR claims to settle. Before this PR the code returned post_verdict's own rc. This diff wrote the line that now decides it.
- Repair: assert `[ $rc != 0 ]` on the poster-refusal arm, as the read-back arm already does. Then re-run the mutation proof with this mutant.

## Evidence

- Mutation proof at ef15214356d61996b007b072eb76204c3ebe26aa, applied in place in a detached worktree, `bash tools/audit/seat/bus.sh --self-test` per mutant (ev/mutants.txt, ev/mut-*.diff, ev/mut-*.txt):
  - Baseline: 252 checks, 0 failed.
  - The PR's five named mutants, re-applied: mintguard 6 failed, readback 1, handoffgate 3, stageverdict 4. The signednotposted printf deletion is covered by readback-print-dropped (1038, 1 failed); the poster-refusal print was not re-run separately.
  - Reviewer's own mutants: notready-mints (review_gate rc 5 -> 0) 8 failed; moved-not-refused (moved cause never matches) 1 failed; snp-rc0 0 failed, a SURVIVOR (Block above).
- Null control: base a5ce51741d production with the head's self-test prints `bus self-test: 252 checks, 15 failed`, rc 1. The 15 failing arms are the ones the body lists (ev/null-control.txt). The body's figure reproduces.
- The stub format matches the real instrument. merge_train.py classify_cmd at ef15214356d61996b007b072eb76204c3ebe26aa emits `<WORD> <sha> pending: ... red: ... stage: <s> <answer> cause: <cause> reds: <n=c ...>` (head_ready.Answer.suffix). STAGE_WORDS maps ready/pending/not-ready to GREEN 0 / WAIT 3 / RED 1, and approval maps to APPROVAL-OWED 4. review_gate's and post_verdict's sed patterns parse that shape. posted_verdict's not-found texts ("... is confirmed and not posted", "... is not verdict/N's tip ...") match confirm_post's case. Its other texts (unread comments, no bus tip) fall to the "cannot confirm" branch, as the body states.
- Figures re-derived at ef15214356d61996b007b072eb76204c3ebe26aa (ev/figures.txt):
  - Production lines: 1229 at 60bf20fb40 and at a5ce51741d, 1242 at head.
  - `git grep` of HPO_BUS_PENDING|CHEAP_CHECKS|pending_checks at the committed head prints nothing. My first run of it raced the null control's file swap; it was re-run against the commit.
  - closure select: `MODE: SCOPED -- 1 script(s) run, 37 scoped out.`
  - structure.py: STRUCTURE RATCHET PASSED.
  - VERSION, custom_components, RELEASE_NOTES.md and tests/golden are untouched (steps 4 and 5).
  - The body's self-test wall time (93.7 s / 92.9 s) was not re-timed.
- Merge: `git merge-tree --write-tree origin/main ef15214356d61996b007b072eb76204c3ebe26aa` exits 0 (tree 2cc840d22a). Merge base 60bf20fb40. Role contracts have no drift against main.
- Mint sites (class, step 6): bus.sh nonces are minted at 460 (adopt), 888 (dispatch) and 940 (dispatch-handoff). 888 and 940 (with a PR) pass review_gate. adopt records an outside reviewer's finished verdict rather than starting a review; its later post is graded by post_verdict's verdict stage. It is outside the reviewer-mint set the claim quantifies.
- CI: `merge_train.py classify ef15214356d61996b007b072eb76204c3ebe26aa --pr 4068` read WAIT (pending: gate, red: none) at every poll, 22:33 to 22:50 UTC (ev/classify-poll.txt). There is no concluded red, so there is no Red checks answer to owe. This is a blocked verdict, so no pending-ci line is given.
- Round: first.

## Delta diff: git diff ef15214356d61996b007b072eb76204c3ebe26aa 09960176bf04715abf4fe704ee48f42ffdaabf5b
diff --git a/tools/audit/seat/bus.sh b/tools/audit/seat/bus.sh
index e3a1078e25..8218f8ab5b 100755
--- a/tools/audit/seat/bus.sh
+++ b/tools/audit/seat/bus.sh
@@ -1807,8 +1807,8 @@ B
   out=$(seat push-verdict 9 "$W/merge9.md" "$W/ev1")
   r9=$(tip review/9)
   : > "$W/train-argv"
-  out=$(BUS_CLASSIFY_RC=1 run confirm 9 "$r9"); c9=$(calls)
-  outhas -qF "a merge verdict at $h1 whose head is not ready: red-introduced, red: tests / fast gate (card C8)" \
+  out=$(BUS_CLASSIFY_RC=1 run confirm 9 "$r9"); rc=$?; c9=$(calls)
+  [ $rc != 0 ] && outhas -qF "a merge verdict at $h1 whose head is not ready: red-introduced, red: tests / fast gate (card C8)" \
     && ! grep -q "^9 " "$W/state/posted" && [ "$(calls)" = "$c9" ] && ! grep -q "^BUS posted" <<<"$out"
   outhas -qx "BUS signed-not-posted 9 $(tip verdict/9) a merge verdict at $h1 whose head is not ready: red-introduced, red: tests / fast gate (card C8)" \
     && grep -q "|--pr|9|--stage|verdict|\$" <<< "$(tail -n 1 "$W/classifies")"
@@ -1816,11 +1816,12 @@ B
   out=$(BUS_CLASSIFY_RC=2 run confirm 9 "$r9")
   outhas -q "^BUS refused 9 .*cannot classify" && ! grep -q "^9 " "$W/state/posted"
   expect "card C8: an unreadable classification refuses a merge verdict" $?
-  out=$(BUS_TEST_POSTER_FAIL=1 HPO_BUS_TRAIN_STATE=$W/train HPO_BUS_TRAIN_CMD="bash $W/addstub" run confirm 9 "$r9")
+  out=$(BUS_TEST_POSTER_FAIL=1 HPO_BUS_TRAIN_STATE=$W/train HPO_BUS_TRAIN_CMD="bash $W/addstub" run confirm 9 "$r9"); rc=$?
   outhas -q "^BUS refused 9 .*the poster refused" && ! grep -q "^9 " "$W/state/posted"
   expect "a poster refusal is reported and not recorded as posted" $?
-  outhas -qx "BUS signed-not-posted 9 $(tip verdict/9) the poster refused ($W/poster): stub refusal" && ! outhas -q "^BUS posted"
-  expect "part B: a poster refusal after the signature names the signed tip signed-not-posted, with the poster's line as cause" $?
+  outhas -qx "BUS signed-not-posted 9 $(tip verdict/9) the poster refused ($W/poster): stub refusal" && ! outhas -q "^BUS posted" \
+    && [ $rc != 0 ]
+  expect "part B: a poster refusal after the signature names the signed tip signed-not-posted, with the poster's line as cause, and confirm exits nonzero (cloud_relay reads rc 0 as POSTED)" $?
   ! outhas -q "^BUS train-add" && [ ! -s "$W/train-argv" ]
   expect "a merge verdict the poster refused adds nothing to the train" $?
   out=$(HPO_BUS_TRAIN_CMD="bash $W/addstub" run post 9)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
