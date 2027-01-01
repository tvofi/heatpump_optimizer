Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-m2-pieces-early

Model: opus because it judges product repairs and the tests that pin them.
Decision: which of the finished pieces of the late repairs need no second reading in the last review tonight.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Fetch the refs named below. No pull request, no push to any branch but your own result ref. Publish a checkpoint after each part; the first line of RESULT.md is INCOMPLETE until you are done. You did not write any of it. Review only, dev/governance/roles/fix-review.md at main.

The late repairs stand at 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d. Five finished pieces are being joined on top; read each against its own base (`git merge-base 3321d46ddb <sha>`): d21651edf9, bf5863b844, 1a48707ef8, 129ff01183 (with 2ccffb1567) and 6299060a26. bf5863b844 and d21651edf9 or 3321d46ddb touch the same lines of tools/audit/seat/closeout.py: say how that is to be joined.
1. Production lines: what changes for which house, and is it right? First start, restart, upgrade from v11.3.5.
2. Every new test fails without its repair; every ledger pin's mutant dies.
3. 6299060a26: is every changed sentence true of the code, in all seven languages, and are they the same statement?
4. 2ccffb1567 and 129ff01183 change what tests/stress.py compares with: can a slower tree pass because of it?
5. For each piece: the scripts it reaches, run whole, with rc and last line.
End with one line per piece: `<sha> clean` or `<sha> <finding>`. If the final head holds a piece unchanged, your line stands for it.

Two more pieces, the same questions: 277b32a5ae (handoff-wip/r12-cloud-m2-rest-3-5) and 7175ebbb1d (handoff-wip/r12-cloud-m2-houses-456). They cure findings of probe/pre-t-review-m2j-rest-3321d46d and probe/pre-t-review-m2j-houses-3321d46d: re-run those harnesses.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-m2-pieces-early`