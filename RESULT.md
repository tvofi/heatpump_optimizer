batch=65a506b610c94c457aa9d5f4c0d0470b61650942
tree=52181deacf19fbc516201a6421cf000433961e6c
base=ed93672c04138000de371b57df5c5c09f228bab3
part=i
setup: merge-driver installed; import check rc=0; selftest_scope select MODE: FULL (134 gated steps); part i = even-numbered steps 2..134 (67), plus scope, launch, unread
note: launch's detached-test list was filtered to this part's waiters (scope file 67 ids) so no detached test is started without its reader in this part; app-approval (27, part e) not run here, verdict-bus (34) run last
note: uses:-steps (checkout, setup-node, setup-python) not replayed; regret-oracle PY=/opt/hpo/venv-ci/bin/python3
scope rc=0 seconds=0
launch rc=0 seconds=0
002-fragment-check rc=0 seconds=0
004-probe-bridge rc=0 seconds=0
006-outside-intake rc=0 seconds=11
008-scorecard rc=0 seconds=3
010-replay_draws rc=0 seconds=0
012-token-ledger rc=0 seconds=2
014-plant-recall rc=0 seconds=3
016-owner-only-launcher rc=0 seconds=76
018-leak-detectors rc=0 seconds=1
020-loop-ledger rc=0 seconds=36
022-day-chart rc=0 seconds=0
024-record-predicate-sweep rc=0 seconds=0
026-app-push rc=0 seconds=52
028-merge-main-bot rc=0 seconds=0
030-figure-block rc=0 seconds=0
032-dependency-graph-census rc=0 seconds=0
036-machinery-ratchet rc=0 seconds=9
038-merge-fast-path rc=0 seconds=0
040-temp-or-machine-path rc=0 seconds=0
042-push-names-the-host rc=0 seconds=17
044-orchestrator-tick rc=0 seconds=5
046-review-strength-enumerator rc=0 seconds=7
048-body-patch rc=0 seconds=38
050-self-tests-outside-seat rc=0 seconds=572
052-cloud-dispatcher rc=0 seconds=16
054-obligations-ledger rc=0 seconds=3
056-post-merge-bookkeeping rc=0 seconds=5
058-owed-line-reader rc=0 seconds=0
060-detached-launcher rc=0 seconds=0
062-failure-log-reader rc=0 seconds=0
064-mutant-driver rc=0 seconds=40
066-handover-prompt rc=0 seconds=0
068-moved-path-reader rc=0 seconds=0
070-gantt-drift rc=0 seconds=0
072-dispatch-cap rc=0 seconds=0
074-open-driver rc=0 seconds=1
076-proof-watcher rc=0 seconds=0
078-round-closeout rc=0 seconds=1
080-record-row-generator rc=0 seconds=0
082-resume-renderer rc=0 seconds=0
084-review-carry rc=0 seconds=5
086-roster-ops-mutation-harness rc=0 seconds=4
088-ledger-mutation-harness rc=0 seconds=2
090-roster-library rc=0 seconds=4
092-twin-run-reader rc=0 seconds=0
094-gh-call-log-shim rc=0 seconds=10
096-state-doc-writer rc=0 seconds=15
098-tick-loop rc=0 seconds=118
100-beat-job-rows rc=0 seconds=80
102-hooks-setup rc=0 seconds=185
104-agy-local-ports rc=0 seconds=2
106-merge-train rc=0 seconds=93
108-carry-check-and-the rc=0 seconds=0
110-figure-check rc=0 seconds=0
112-pin-rule rc=0 seconds=0
114-ci-prelude rc=0 seconds=0
116-gate-predicate rc=0 seconds=0
118-code-scanning-alert-lister rc=0 seconds=0
120-sweep-driver rc=0 seconds=0
122-survivor-list rc=0 seconds=0
124-code-scanning-wait rc=0 seconds=0
126-local-alert-lister rc=0 seconds=0
128-prepr rc=0 seconds=0
130-pr-args rc=0 seconds=0
132-update-pr rc=0 seconds=0
134-selftest-scope-mutants rc=0 seconds=41
034-verdict-bus rc=1 seconds=164
unread rc=0 seconds=0
verdict-bus-rerun-batch1 rc=0 seconds=n/a
verdict-bus-rerun-batch2 rc=0 seconds=n/a
verdict-bus-rerun-base rc=0 seconds=n/a
MODE (run.sh): not applicable to part i
VERDICT: FAIL (034-verdict-bus rc=1 in the replay; the three alone reruns (batch x2, BASE x1) rc=0; first-run rc counts, the failure is a non-reproduced flake in its null control for lock takeover (P354))

FAIL lines of 034-verdict-bus:
  FAIL null control: a dead holder's lock is taken over and released (P354)

Last 60 lines of 034-verdict-bus log:
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.EBDMA51Dy1/origin.git'
  ok   P833: packet REFUSE logs MINT-REFUSED to mint-events.jsonl
  ok   P847: dispatch logs MINTED and --nonce logs MINT-CONFIRMED to mint-events.jsonl
  ok   P837: dispatch with prior merge verdict != head appends carry-shadow.jsonl
  ok   P838: mechanical_block folds tests-red -> ci-red via policy_lint --verdict-aliases
  ok   P838: mechanical_block fails closed (rc 1) when --verdict-aliases fails
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.EBDMA51Dy1/origin.git'
  ok   dispatch takes one finder's harness, never two
  ok   the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.EBDMA51Dy1/origin.git'
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.EBDMA51Dy1/origin.git'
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

TOKENS input_tokens=94 output_tokens=28919 cache_creation_input_tokens=103342 cache_read_input_tokens=3945278 turns=47
METER started=2026-12-23T18:29:16Z finished=2026-12-23T19:11:03Z wall_s=2507 logs_bytes=674451 model=claude-haiku-5-5
