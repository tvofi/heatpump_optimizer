Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-ha-selftest-step

Model: sonnet because the check names the file and the step's form is copied from its neighbours.
Decision: the three Home Assistant changes land together, with every self-test green.

tvofi/heatpump_optimizer, full history; dev/governance/roles/fixer.md at main. Head ad52e4eac46d552367e43d6f1be98c066fa14075 (refs/heads/handoff-wip/r13-ha-deps-pr3).
`governance / instrument-self-tests` is red on the second change (8c190ab5ae, contained in this head), run 52970939414: "UNWIRED dev/audit/harnesses/dependabot_stale_hash.py: code under tools/ names it and no workflow run line names its self-test" (tools/ci/ha_typing_bump.py imports it).
1. Add its step to .github/workflows/governance.yml in the form of `d14-gh-inputs` and `early-red-replay`: a scoped id, pipefail, and a grep on the self-test's last line that a run of zero checks cannot pass (its line is `self-test OK`; if that says nothing about a count, give the self-test one).
2. What a new step owes elsewhere: tools/ci/selftest_scope.py and tools/ci/selftest_closures.json (record it the documented way, on Linux), tests/closures.json, tests/entities.py. Read how early-red-replay entered (git log -S).
3. Prove: tools/audit/seat/selftest_wiring.py --check red before and green after; the step's own command; every other self-test the job would select for the diff against 718a1296a7, each run, in parts side by side; tests/entities.py; prepr.sh scoped.
4. The body of refs/heads/probe/pre-t-build-r13-ha-deps-pr3 with the new head, the licence box ticked as in its present form on GitHub, a line on this red under its red-checks heading, and that the pull request carries the second change's commits too, so that pull request 5042 lands with it.
Commit on top of that head, no rebase, no merge of main unless there is a conflict. Push to refs/heads/handoff-wip/r13-ha-deps-pr3b. RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-ha-selftest-step, first line INCOMPLETE until done, then `Fix done: <head in 40>`. No pull request, no attribution lines. The first changes wait for this: aim at 30 minutes.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-ha-selftest-step`