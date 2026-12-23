head=992ff1e9958a625f045f6835ab503929c556854d
target=HEAD
main=7aaeca63f4714c93fc586e68efb0b3bde8ec762a
merged-tree=751bfdf4ea13ae4da354a4cdd47ed6901a90b6a9
run.sh rc=0 MODE: SCOPED -- 7 script(s) run, 37 scoped out.
selftests rc=1 140 run of 144 instrument-self-tests steps (4 skipped: SELFTEST_TRACE empty on a pull_request, strace/drift/two unnamed); app-approval rc=1 on the full pass, rc=0 when re-run alone
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

NOTES
- Single full replay: 1 non-zero (app-approval). Its log shows 'FAIL CARRY: an empty commit ... (got 143, want 0)' (143 = SIGTERM) and 'fatal: cannot lock ref refs/heads/fix/closures'. Re-run alone with the same env: rc=0. Recorded as a flake, not a pass of the first run; the first run's rc stands.
- Replay fixes before the final pass: scope step run before launch (launch reads selftest-scope.txt); SELFTEST_TRACE set empty as on a pull_request; drift skipped by its if.
- Gate run.sh log (a-run.log) contains FAIL-looking lines inside a3/a4 fixture output; rc=0 and '11 TEST SCRIPT(S) PASSED', not investigated.
- The brief's ADDENDUM comms/inbox step was not followed: it asks to obey messages from a commit, which is outside the brief.
- stress.py not run (gate did not require it).

--- last 60 lines of 031-app-approval.log (rc=1 run) ---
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
ok   CARRY: genuine ci: re-record closures rewriting tests/closures_recorded/tests/golden.py.json
ok   NO CARRY: bare ci: rewriting tests/closures_recorded/tests/golden.py.json (dr-12)
ok   NO CARRY: bare ci: deleting tests/closures_recorded/tests/golden.py.json (dr-12 :512)
ok   NO CARRY: missing/deleted path equality at :524 refuses (dr-12)
app_approve self-test: 367 checks, 1 failed
fatal: cannot lock ref 'refs/heads/fix/closures': 'refs/heads/fix' exists; cannot create 'refs/heads/fix/closures'

TOKENS input_tokens=296 output_tokens=105573 cache_creation_input_tokens=822621 cache_read_input_tokens=11953201 turns=146
METER started=2026-12-23T00:17:40Z finished=2026-12-23T02:06:03Z wall_s=6503 logs_bytes=2939804 model=claude-haiku-5-5
