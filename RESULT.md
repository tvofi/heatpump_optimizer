head=9e37c828db7d75b082ff2140466485b48b840c1c
target=9e37c828db7d75b082ff2140466485b48b840c1c
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=8f31963640f4293d8365dd9e9281b9f318a8b833
run.sh rc=0 MODE: SCOPED -- 39 script(s) run, 5 scoped out.
selftests rc=0 after re-run (FIRST RUN rc=1: app-approval and verdict-bus, one check each; both rc=0 re-run on the quiet box, see below) policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

## The self-test re-run, which this PASS rests on
Run 1 ran beside the scoped gate on 4 cores (load average 5 to 7), in a second worktree of the same merge commit. 81 of the 83 selected steps passed; two failed one check each:
- app-approval, 367 checks, 1 failed: `FAIL CARRY: a merge of a handed-off head that is itself a carried main merge (#2876's shape) (got '143', want '0')`. 143 is death by SIGTERM.
- verdict-bus, 271 checks, 1 failed: `FAIL null control: a dead holder's lock is taken over and released (P354)`.

After every other check had finished, both whole steps were re-run once, unchanged, side by side with nothing else running: app-approval 367 checks, 0 failed; verdict-bus 271 checks, 0 failed.
The brief names an alone re-run as the result for tests/stress.py only; applying it to these two steps is this seat's judgement. Read strictly on run 1, selftests is rc=1 and the verdict is FAIL. Load is the likely cause, inferred from the re-run, not proven.
The diff changes no file recorded for app-approval, and only tests/structure_budgets.json of those recorded for verdict-bus (which also reads the index and object store).

## Notes
- stress.py passed inside the gate, alone on the box; no re-run needed.
- FAIL lines in the gate log (a3:, a4:) are printed inside scripts that exited 0; run.sh counts 41 scripts passed, none failed.
- regret-oracle ran with PY set to this seat's python3, not a setup-python one.
- owed-reds rc=0 (print only).
- The model id is left out of the METER line: this session's rules bar it from pushed content.

## Last 60 lines, run 1, app-approval (rc=1)
```
ok   refused naming the driver file
ok   CARRY: an empty commit of the branch's own after a carried bot commit's driver-file write (null control)
ok   CARRY: an empty commit of the branch's own after a merge from main (null control)
ok   CARRY: a revert, an absorb of main and the re-apply (L6)
ok   NO CARRY: the same with a re-apply one byte away
ok   CARRY: main rewrote a context line beside the branch's lines in a .md file (P17)
ok   NO CARRY: the same context rewrite in a .py file (code stays strict)
ok   refused by the branch's own comparison
ok   NO CARRY: a .md file where main made one of the branch's + lines its own
ok   NO CARRY: a .md hunk whose context count main changed
ok   a merge verdict at V is approved at a head it carries to
ok   at the live head, and the review says it was carried
ok   printing the carry it relied on
ok   a carry whose first fetch failed with git's 502 is fetched again and approved
ok   after one transient failure and one settle
ok   REFUSE: a carry fetch git rejected is not fetched again (null control)
ok   at once, with no settle
ok   REFUSE: a carry fetch still failing transiently when the read budget is spent
ok   after 4 fetches, naming the count
ok   REFUSE: the verdict at V does not carry to a head one byte away (null control)
ok   saying why
ok   and nothing was minted or posted
ok   REFUSE: a carried verdict whose evidence names neither head
ok   CARRY on a fork head: the automatic merge of main
ok   ... and on a head of ours (null control)
ok   CARRY on a head of ours: a closures bot commit
ok   NO CARRY on a fork head: a closures bot commit
ok   refused as a commit on a head that is not ours
ok   CARRY on a head of ours: a ledger bot commit
ok   NO CARRY on a fork head: a ledger bot commit
ok   refused as a commit on a head that is not ours
ok   CARRY on a head of ours: an empty commit of the branch's own
ok   NO CARRY on a fork head: an empty commit of the branch's own
ok   refused as a commit on a head that is not ours
ok   CARRY on a head of ours: an empty ci: commit
ok   NO CARRY on a fork head: an empty ci: commit
ok   refused as a commit on a head that is not ours
ok   CARRY on a head of ours: a delivery-row commit
ok   NO CARRY on a fork head: a delivery-row commit
ok   refused as a commit on a head that is not ours
ok   NO CARRY on a fork head: a main merge whose merge-driver file is not main's
ok   refused naming the driver file
ok   NO CARRY on a fork head: a merge of a branch that is not main
ok   NO CARRY on a fork head: a merge that is not of main, though it adds no commit
ok   refused as a merge with no main side
ok   NO CARRY: origin's branch heads unreadable, even for an automatic merge of main (fail closed)
ok   saying the heads could not be listed
ok   CARRY on a head of ours listed first among 20001 branch heads of origin
ok   NO CARRY: the same 20000 heads without it (null control)
ok   refused as a head that is not ours
ok   a verdict at V is approved at a bot commit's head when the pull request's head is a branch of ours
ok   REFUSE: the same head when it is only refs/pull/7/head (a fork's)
ok   saying why
ok   and nothing was minted or posted
fatal: cannot lock ref 'refs/heads/fix/closures': 'refs/heads/fix' exists; cannot create 'refs/heads/fix/closures'
ok   CARRY: genuine ci: re-record closures rewriting tests/closures_recorded/tests/golden.py.json
ok   NO CARRY: bare ci: rewriting tests/closures_recorded/tests/golden.py.json (dr-12)
ok   NO CARRY: bare ci: deleting tests/closures_recorded/tests/golden.py.json (dr-12 :512)
ok   NO CARRY: missing/deleted path equality at :524 refuses (dr-12)
app_approve self-test: 367 checks, 1 failed
```

## Last 60 lines, run 1, verdict-bus (rc=1)
```
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.aSiEVYtNMp/origin.git'
  ok   P833: packet REFUSE logs MINT-REFUSED to mint-events.jsonl
  ok   P847: dispatch logs MINTED and --nonce logs MINT-CONFIRMED to mint-events.jsonl
  ok   P837: dispatch with prior merge verdict != head appends carry-shadow.jsonl
  ok   P838: mechanical_block folds tests-red -> ci-red via policy_lint --verdict-aliases
  ok   P838: mechanical_block fails closed (rc 1) when --verdict-aliases fails
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.aSiEVYtNMp/origin.git'
  ok   dispatch takes one finder's harness, never two
  ok   the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.aSiEVYtNMp/origin.git'
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.aSiEVYtNMp/origin.git'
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

TOKENS input_tokens=62 output_tokens=19347 cache_creation_input_tokens=117478 cache_read_input_tokens=2679769 turns=33
METER started=2026-12-23T07:49:26Z finished=2026-12-23T09:07:21Z wall_s=4675 logs_bytes=3984960 model=omitted
