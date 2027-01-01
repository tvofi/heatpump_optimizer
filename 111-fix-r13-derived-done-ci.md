Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-derived-done-ci

Model: sonnet because the failing checks name their arms and each has an oracle.
Decision: pull request 5052 can merge after the finders' version is pinned.

tvofi/heatpump_optimizer, full history; dev/governance/roles/fixer.md. Pull request 5052, head e5a548d3ad7f70d02bdcab77b66fb834d44e9a31, is reviewed, but `governance / instrument-self-tests` is red at that head (run 53000786678, job 164107181721): `tools/pr/ci_predict.py --self-test` 5 failed ("a grammar only the head's copy of the lane registers ..." arms; it predicts `AGREEMENT UNRESTORED tools/audit/seat/verdict_audit.py: no wave-script restore pathspec covers it`), and the pre-PR self-check's fixture "a tree with no raw repository build passes the raw-git check (null control)" (got 1, wanted 0).
Find each cause: is it this branch, or its base 718a1296a7, repaired on main since (3080188d92)? Run both self-tests on the head, on its merge base, on main, and on the head with main merged, side by side. If main has the repair, the merge of main is the fix; else the smallest repair, failing check first.
Push to refs/heads/handoff-wip/r13-derived-done-ci (on top of the head, no rewrite). The commands and exits of the four trees, what changed against the reviewed head, and whether the verdict carries (tools/audit/seat/review_carry.py) in RESULT.md on refs/heads/probe/pre-t-fix-r13-derived-done-ci; first line INCOMPLETE until done, then `Fix done: <sha40>`. No pull request, no attribution lines.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-derived-done-ci`