head=e7631e9abd6111489b7ffb28b6cbf780dff93cce
target=HEAD
main=a1e6856484a1f321dfe4ee552ffcc39f7f9c72d3
merged-tree=27df83b1df7f2cf6a510995809ce0e6c1892e3c5
run.sh rc=0 MODE: SCOPED -- 0 script(s) run, 44 scoped out.
selftests rc=1 replayed 53 steps of the job (scope, launch, 51 selected ids, selftest-scope, selftest-scope-mutants); only app-push exited 1, all others 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

Failing step: app-push (exit 1), 'app_push self-test: 220 checks, 1 failed', failing arm at line 214: prepr run with no PREPR_SKIP_CODE expected '10', got '11'. Cause NOT confirmed: the replay exported PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 for every step, per the owner ruling, so this arm may be an artifact of that export. Not re-run.

=== app-push.log last 60 lines ===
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

TOKENS input_tokens=204 output_tokens=49214 cache_creation_input_tokens=268861 cache_read_input_tokens=8047774 turns=102
METER started=2026-12-23T04:21:31Z finished=2026-12-23T05:46:45Z wall_s=5114 logs_bytes=850694 model=claude-haiku-5-5
