head=e4821385bd770e2820055068c924f767f0867c69
target=e4821385bd770e2820055068c924f767f0867c69
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=67f37af230fb75f53825dbb94addd126690b5bb3
run.sh rc=0 MODE: SCOPED -- 41 script(s) run, 3 scoped out.
selftests rc=1 launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## What failed

One self-test step of 83 selected: `verdict-bus` (`bus.sh` self-test), 1 of 271 checks, in the full replay. Every other rc is 0.

It did not reproduce. The same step, run verbatim again afterwards, gave:

- merged head, second run: rc=0, bus self-test: 271 checks, 0 failed
- plain origin/main, control: rc=0, bus self-test: 271 checks, 0 failed

The same tree both failed and passed, so the check is intermittent; its cause was not found. The pull request's diff touches nothing under `tools/`. The verdict stays FAIL because the replay's rc is nonzero and the brief gives a re-run's result standing only for `tests/stress.py`.

## How it was run

- origin/main is already an ancestor of the head, so the merge was a no-op.
- run.sh, structure, the lints, no-copies and owed-reds ran in a second worktree of the same commit, beside the self-test replay, so neither wrote into the other's tree. The failing step ran while the gate and the prepr self-test were also using the box. The two later runs ran beside each other and `tests/entities.py`.
- `FAIL a3:` and `FAIL a4:` lines in the run.sh log are planted fixtures inside passing scripts; run.sh reports 43 scripts passed, 2 scoped out. `tests/stress.py` passed inside the gate.
- merge_train.py owed-reds rc=0 (print only), its last lines:

```
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
tests / briefs
tests / browser
tests / closure-scope
tests / closures
tests / coverage
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs
```

## selftests: the failing check

```
103-  ok   part B: a signed merge verdict the read-back does not find prints signed-not-posted, never posted
104-  ok   null control (automatic carry): a commit editing the PR's own file is FRESH-REVIEW, so card C8 grades the verdict's red head and refuses
105:  FAIL null control (automatic carry): a main merge whose conflict in reviewed code is resolved by hand is FRESH-REVIEW, graded at the verdict's head
106-  ok   automatic carry: a carried head still red takes no merge verdict (card C8 graded at the live head), recorded nowhere
107-  ok   automatic carry: a mutation-pin commit carries the verdict, so the red it cured no longer refuses it; the carry is recorded in carried
```

## verdict-bus log, last 60 lines

```
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.oYiNZDqDFV/origin.git'
  ok   P833: packet REFUSE logs MINT-REFUSED to mint-events.jsonl
  ok   P847: dispatch logs MINTED and --nonce logs MINT-CONFIRMED to mint-events.jsonl
  ok   P837: dispatch with prior merge verdict != head appends carry-shadow.jsonl
  ok   P838: mechanical_block folds tests-red -> ci-red via policy_lint --verdict-aliases
  ok   P838: mechanical_block fails closed (rc 1) when --verdict-aliases fails
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.oYiNZDqDFV/origin.git'
  ok   dispatch takes one finder's harness, never two
  ok   the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.oYiNZDqDFV/origin.git'
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.oYiNZDqDFV/origin.git'
  ok   and dispatches once the group's carries name the pull request (P310, the null control)
  ok   a body's own-group status line passes when the head ref is the group's branch (CARRY-LANDED-OWN-TOPIC)
  ok   null control: the same line under another group's head ref is still refused
  ok   an unreadable body is still reported by carry_landed, and the dispatch goes on (CARRY-LANDED-UNREAD)
  ok   the sentinel fixture's token is no group id under roster_lib.GROUP_NAME, and its cut form is one (CARRY-LANDED-SENTINEL premise)
  ok   a body ending in a literal x is read whole, not cut by the sentinel strip (CARRY-LANDED-SENTINEL)
  ok   watch --once under a live watcher's lock refuses and names its pid (P102)
  ok   null control: a dead watcher's lock is taken over, the pass runs, and its exit releases the lock
  ok   adopt: an allowlisted contributor's merge verdict on a class-F head is proposed on review/7
  ok   ... its first line the contributor's, with the provenance line and the fork's evidence
  ok   ... under a dispatch record whose reviewer is outside:<login>
  ok   ... after main's policy_lint --pr-body and carry_audit.py ran over the live body
  ok   ... and the throwaway worktree of main is gone
  ok   ... and bus.sh confirm signs and posts it as any reviewer's proposal
  ok   adopt refuses a head touching the class-R path tools/pr/x.py, moving nothing
  ok   adopt refuses a head touching the class-R path .github/workflows/x.yml, moving nothing
  ok   adopt refuses a head touching the class-R path tests/closures.json, moving nothing
  ok   adopt refuses a head touching the class-R path tests/golden/x.json, moving nothing
  ok   adopt refuses a head touching the class-R path tests/structure_budgets.json, moving nothing
  ok   adopt refuses a head touching the class-R path dev/governance/config/outside_contributors.json, moving nothing
  ok   adopt refuses a head touching the class-R path newroot.txt, moving nothing
  ok   adopt refuses a head touching the class-R path scripts/x.sh, moving nothing
  ok   adopt refuses a head touching a class-O path with no owner read, moving nothing
  ok   adopt refuses a verdict naming a commit that is not the live head, moving nothing
  ok   adopt refuses a blocked verdict, moving nothing
  ok   adopt refuses a comment whose first line is outside the grammar, moving nothing
  ok   adopt refuses a VERDICT.md whose first line is not the comment's, moving nothing
  ok   adopt refuses a review commit holding a file beside VERDICT.md and ev/, moving nothing
  ok   adopt refuses an evidence path with a space, moving nothing
  ok   adopt refuses a body main's policy_lint refuses, moving nothing
  ok   adopt refuses a body main's carry_audit refuses, moving nothing
  ok   adopt refuses a comment by an account that is not the allowlist entry, moving nothing
  ok   adopt refuses a head branch name a shell would expand, moving nothing
  ok   adopt refuses by MAIN's copy of outside.py, not this checkout's (which admits), moving nothing
  ok   adopt-from-main refuses to run from a tree that is not the main it was handed
  ok   adopt refuses when main holds no outside contract, moving nothing
  ok   no probe pipes a captured output into grep -q under pipefail (job 132617815989)
bus self-test: 271 checks, 1 failed
```

## selftests replay log, last 60 lines

```
ok   codeql-leg-scope rc=0 0s
ok   merge-fast-path rc=0 0s
ok   p3-move-ledger-and rc=0 0s
ok   temp-or-machine-path rc=0 0s
ok   bare-array-expansion rc=0 1s
ok   push-names-the-host rc=0 5s
ok   orchestrator-tick rc=0 4s
ok   review-strength-enumerator rc=0 6s
ok   critical-path-and-flow rc=0 1s
ok   body-patch rc=0 32s
ok   regret-oracle rc=0 40s
ok   self-tests-outside-seat rc=0 444s
ok   cloud-dispatcher rc=0 12s
ok   cloud-relay rc=0 218s
ok   obligations-ledger rc=0 3s
ok   post-merge-record-line rc=0 0s
ok   post-merge-bookkeeping rc=0 5s
ok   roster-queue-runner rc=0 3s
ok   topic-grammar rc=0 0s
ok   mutant-driver rc=0 36s
ok   handover-prompt rc=0 0s
ok   pr-merger rc=0 23s
ok   moved-path-reader rc=0 0s
ok   plan-page rc=0 1s
ok   open-driver rc=0 2s
ok   ref-pruner rc=0 2s
ok   round-closeout rc=0 1s
ok   record-row-generator rc=0 1s
ok   review-packet rc=0 4s
ok   review-carry rc=0 5s
ok   roster-editor rc=0 25s
ok   roster-library rc=0 3s
ok   roster-sync-reconciler rc=0 2s
ok   seat-venv-recipe rc=0 1s
ok   gh-call-log-shim rc=0 8s
ok   state-doc-writer rc=0 12s
ok   outside-contract rc=0 5s
ok   tick-loop rc=0 116s
ok   selftest-absorb rc=0 4s
ok   hooks-setup rc=0 157s
ok   agy-local-ports rc=0 2s
ok   throwaway-git-helper rc=0 1s
ok   merge-train rc=0 86s
ok   carry-check-and-the rc=0 1s
ok   pin-rule rc=0 0s
ok   ci-prelude rc=0 0s
ok   ci-shards rc=0 0s
ok   gantt-and-verdict-audit rc=0 30s
ok   survivor-list rc=0 0s
ok   ci-probe-instrument rc=0 3s
ok   ci-predictor rc=0 113s
ok   prepr rc=0 0s
ok   open-pr rc=0 0s
ok   pr-args rc=0 0s
ok   beatd rc=0 0s
ok   update-pr rc=0 0s
ok   selftest-scope rc=0 15s
ok   selftest-scope-mutants rc=0 43s
ok   unread rc=0 0s
SELFTESTS 1
```

TOKENS input_tokens=73 output_tokens=15443 cache_creation_input_tokens=115939 cache_read_input_tokens=3781753 turns=38
METER started=2026-12-23T01:55:48Z finished=2026-12-23T03:21:21Z wall_s=5133 logs_bytes=3089972 model=withheld
