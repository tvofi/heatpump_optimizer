head=76b2f54567c1c9568e516d05140f08c59320bdb7
main=cb2072352a6ec1632474f33f0fc38860b1055dea
merged-tree=b7a5ba4788636eccc0e15ac4a66bd09981d5c7d0
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=1 selftest_scope.py select (--base merge-base f4452b3e, MODE: FULL, a gate file changed: tools/ci/selftest_closures.json): 133 selected steps run through governance.yml's instrument-self-tests run: bodies via selftest_step.sh; 132 rc 0, app-approval rc 1 (tools/pr|audit app_approve.sh --self-test: 'FAIL CARRY on a head of ours: a delivery-row commit (got 1, want 0)', 363 checks, 1 failed). Re-run of that step alone afterwards: rc 0, 363 checks, 0 failed. First run overlapped the full gate suite on the same host, so a load/timing flake is likely but unproven.
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

owed-reds (print only): governance / policy-docs, governance / wave-script, hassfest / hassfest, pr-contract / pr-contract, tests / arch-instrument, briefs, browser, closure-scope, closures, coverage, coverage-ratchet, fast (3.14), mutation, typing, validate / validate-hacs (list as printed; tail only)

--- app-approval log, last 60 lines (first run) ---
ok   NO CARRY: a ci: subject by a seat that edits a merge-driver file
ok   refused naming the driver file
ok   NO CARRY: a merge from main whose merge-driver file is resolved by hand
ok   refused naming the driver file
ok   NO CARRY: a commit of the branch's own that edits the driver file a carried bot commit wrote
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
FAIL CARRY on a head of ours: a delivery-row commit (got '1', want '0')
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
app_approve self-test: 363 checks, 1 failed
