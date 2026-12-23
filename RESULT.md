batch=da7d20be5edd0dacec41f8c16ef4565ab7d79b22
tree=d9ae9d482f3de5bdfc2436f535e0840f592b0bfa
base=ed93672c04138000de371b57df5c5c09f228bab3
part=i
setup merge-driver rc=0 seconds=0 (not timed)
setup import-check rc=0 seconds=0 (not timed)
scope rc=0 seconds=0
launch rc=0 seconds=0
selected numbered steps: 135 of 135 (MODE: FULL). Part i ran the even-numbered ones, 67 steps: #2 #4 #6 #8 #10 #12 #14 #16 #18 #20 #22 #24 #26 #28 #30 #32 #36 #38 #40 #42 #44 #46 #48 #50 #52 #54 #56 #58 #60 #62 #64 #66 #68 #70 #72 #74 #76 #78 #80 #82 #84 #86 #88 #90 #92 #94 #96 #98 #100 #102 #104 #106 #108 #110 #112 #114 #116 #118 #120 #122 #124 #126 #128 #130 #132 #134 #34
VERDICT: FAIL -- app-push (#26) rc=1, and red on BASE ed93672c too (rc=1, same single failure). Cause: the replay keeps PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES set per the owner ruling of 2026-12-23; brief section 3 says unset them, and the check expects them unset. Pending owner confirmation of that conflict.

Step lines (name rc seconds):
scope rc=0 seconds=0
launch rc=0 seconds=0
#2 fragment-check rc=0 seconds=0
#4 probe-bridge rc=0 seconds=0
#6 outside-intake rc=0 seconds=8
#8 scorecard rc=0 seconds=2
#10 replay_draws rc=0 seconds=0
#12 token-ledger rc=0 seconds=1
#14 plant-recall rc=0 seconds=2
#16 owner-only-launcher rc=0 seconds=70
#18 leak-detectors rc=0 seconds=1
#20 loop-ledger rc=0 seconds=26
#22 day-chart rc=0 seconds=0
#24 record-predicate-sweep rc=0 seconds=0
#26 app-push rc=1 seconds=45
#28 merge-main-bot rc=0 seconds=0
#30 figure-block rc=0 seconds=0
#32 dependency-graph-census rc=0 seconds=0
#36 machinery-ratchet rc=0 seconds=7
#38 merge-fast-path rc=0 seconds=0
#40 temp-or-machine-path rc=0 seconds=0
#42 push-names-the-host rc=0 seconds=13
#44 orchestrator-tick rc=0 seconds=5
#46 review-strength-enumerator rc=0 seconds=6
#48 body-patch rc=0 seconds=29
#50 self-tests-outside-seat rc=0 seconds=485
#52 cloud-dispatcher rc=0 seconds=11
#54 obligations-ledger rc=0 seconds=3
#56 post-merge-bookkeeping rc=0 seconds=4
#58 owed-line-reader rc=0 seconds=0
#60 detached-launcher rc=0 seconds=0
#62 failure-log-reader rc=0 seconds=0
#64 mutant-driver rc=0 seconds=35
#66 handover-prompt rc=0 seconds=0
#68 moved-path-reader rc=0 seconds=0
#70 gantt-drift rc=0 seconds=0
#72 dispatch-cap rc=0 seconds=0
#74 open-driver rc=0 seconds=1
#76 proof-watcher rc=0 seconds=0
#78 round-closeout rc=0 seconds=1
#80 record-row-generator rc=0 seconds=0
#82 resume-renderer rc=0 seconds=0
#84 review-carry rc=0 seconds=4
#86 roster-ops-mutation-harness rc=0 seconds=4
#88 ledger-mutation-harness rc=0 seconds=2
#90 roster-library rc=0 seconds=3
#92 twin-run-reader rc=0 seconds=0
#94 gh-call-log-shim rc=0 seconds=8
#96 state-doc-writer rc=0 seconds=12
#98 tick-loop rc=0 seconds=115
#100 beat-job-rows rc=0 seconds=60
#102 hooks-setup rc=0 seconds=123
#104 agy-local-ports rc=0 seconds=1
#106 merge-train rc=0 seconds=75
#108 carry-check-and-the rc=0 seconds=0
#110 figure-check rc=0 seconds=0
#112 pin-rule rc=0 seconds=0
#114 ci-prelude rc=0 seconds=0
#116 gate-predicate rc=0 seconds=0
#118 code-scanning-alert-lister rc=0 seconds=0
#120 sweep-driver rc=0 seconds=0
#122 survivor-list rc=0 seconds=0
#124 code-scanning-wait rc=0 seconds=0
#126 local-alert-lister rc=0 seconds=0
#128 prepr rc=0 seconds=0
#130 pr-args rc=0 seconds=0
#132 update-pr rc=0 seconds=0
#134 selftest-scope-mutants rc=0 seconds=38
#34 verdict-bus rc=0 seconds=127

Replay deviations from CI:
- uses-steps not replayed: checkout and setup-node (worktree is the batch head; node from the box), upload-artifact; setup-python for regret-oracle replaced by the venv python3.
- SELFTEST_TRACE unset (not a push): strace, settle, drift and keep-steps not run.
- CI skips later steps after a failure via implicit success(); this replay ran every step so each red is seen on its own.
- app-approval and verdict-bus ran last, after the detached self-tests had ended.
- Owner-ruling conflict: PREPR_SKIP_CODE=1 and PREPR_SKIP_CLOSURES=1 kept set per the 2026-12-23 ruling; brief section 3 says unset. Pending owner confirmation.

app-push re-runs: batch worktree rc=1; BASE ed93672c rc=1; same single FAIL line.

FAIL lines for nonzero rc:
FAIL and that prepr ran once, with no PREPR_SKIP_CODE: the fail-closed arm (b) (got '11', want '10')

Last 60 lines of app-push log:
ok   real git: the same commit with one more file runs prepr (null control)
ok   real git: another pull request's row runs prepr
ok   real git: commit_row's edit of a row the live head carries skips prepr (P123)
ok   real git: the same edit with one more file runs prepr
ok   real git: an up-to-date main merge (no commit) then the row skips prepr
ok   real git: the row on a commit past the live head runs prepr, though the tree diff is the row alone
ok   real git: a row anchored on #7 that is not open runs prepr
ok   real git: a row file of two lines, the first the open row anchored on #7, runs prepr
ok   real git: a row file that anchors nobody runs prepr
ok   real git: a body that is not the live one under one new note runs prepr
ok   real contract: a row-only push onto a pull request that lowers a budget cap passes (it was refused as "was not read": no --base)
ok   null control: one that raises the cap is still refused, as a raise owing `## Raise justification`
ok   a recarry of a body whose prose quotes `## Head` pushes
ok   and a second recarry of the body the first PATCHed pushes
ok   double recarry: `## Head` names the second recarry's head, and still the first's
ok   a single recarry of the same body: `## Head` names its head (the defect is every recarry's, not the second's)
ok   and the prose above the heading is untouched
ok   (null control: a single recarry of a body with no prose `## Head` names its head, and the body's own)
ok   REFUSE: a body with no `## Head` heading, only prose quoting it: nothing was minted or pushed
ok   head_note.py's own arms: fence, `### Head`, CRLF, end of body, no heading
ok   read-back race: the push confirms once the head becomes visible, so it succeeds
ok   and prints the read-back success line
ok   at the SECOND read (the first answered the old head)
ok   with the settle it spent printed, so the budget is visible
ok   naming the injected delay
ok   the token is revoked, the private directory gone, nothing leaked
ok   read-back never visible: it refuses
ok   with its OWN wording, so a race is told from a wedge
ok   and it is NOT reported as a refused read
ok   and no success line
ok   after the whole budget of reads and settles
ok   and the settles GROW: 1s then 3s (the exponential 5s/15s/45s shape at the injected scale)
ok   and the refusal names the real settle total, the geometric sum
ok   the token is revoked, the private directory gone, nothing leaked
ok   read-back refused: it exits non-zero
ok   with the refused wording, distinct from the not-visible one
ok   and it is NOT reported as a race
ok   and no success line
ok   the budget spent one settle and the token was revoked
ok   read-back transport failure (a 502 on the first read): retried with backoff and confirmed
ok   and prints the read-back success line
ok   at the SECOND read (the first answered 502)
ok   naming the transport detail and the first backoff step
ok   and no second settle: read 2 confirmed
ok   the token is revoked, the private directory gone, nothing leaked
ok   a body mismatch refuses on the FIRST read: zero retries, zero settles
ok   a completed read answering state=closed refuses at once (a mismatch, never retried)
ok   naming the state the read answered
ok   zero retries, zero settles: one read, no sleeping
ok   and no success line
ok   the default budget is a first read plus 3 retries, settling 5s/15s/45s (~65s of settles)
ok   --reuse with no receipt on origin pushes after the full prepr
FAIL and that prepr ran once, with no PREPR_SKIP_CODE: the fail-closed arm (b) (got '11', want '10')
ok   and app_push judges no coverage of its own: prepr's receipt_cover does
ok   REFUSE: --reuse with --row-only
ok   before any prepr, gh, git, openssl or curl call
ok   the App's push routes through prepr_receipt.py push, and no second coverage reader is left here
ok   app_mint.sh: MINT_ID=hpo-approver reads hpo-approver.{appid.txt,pem}, not the author's
ok   (null control: no MINT_ID reads hpo-author.{appid.txt,pem})
app_push self-test: 220 checks, 1 failed

TOKENS input_tokens=100 output_tokens=46846 cache_creation_input_tokens=135640 cache_read_input_tokens=4573411 turns=50
METER started=2026-12-23T17:08:01Z finished=2026-12-23T17:43:19Z wall_s=2118 logs_bytes=678732 model=withheld
