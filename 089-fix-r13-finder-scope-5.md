Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-finder-scope-5

Model: sonnet because it removes one named exception and its tests, and the review's harness decides.
Decision: the full-coverage rule for finders gets its merge verdict; round 13's finders wait for it.

tvofi/heatpump_optimizer, full history. Base: 573e64a00804b0a5f207af6beaeb242bfeccdb5f (refs/heads/handoff-wip/r13-finder-scope-4). The review that blocks it: refs/heads/probe/pre-t-review-r13-finder-scope-5 (1c1071db3f), harness/ in it.
The lead's re-cut after the fifth round: the exception goes, it is not repaired. Every round owes every bundle the register lists, so a round without one is not an ordinary case, and a D15 step without its bundles stays open like any other step.
1. Remove `--accept-open` and `no-bundle` from tools/audit/seat/closeout.py whole: argument, constant, condition, help, self-test rows, its instrument page, and every text that names it (git grep over the tree). The driver still writes that no bundle was handed over; that line is a reason the step is open and nothing accepts it.
2. A self-test row for each bold row of the review's table and for the control "only the missing bundle": all open, each naming what is missing.
3. The review's own harness (close2.py, e2e.mjs with close_e2e.py): every row open. Notes A and B only if each is one line; else a Carry line in your report.
4. Self-tests of closeout.py, enumerate.py, the wave-script check, policy_lint --budgets, structure.py; joined with main d04c3bef186f3f4df0bc8d4eead12773a32b869c; prepr.sh scoped once. The branch must get smaller: print git diff --stat against the base.
5. BODY.md by .github/PULL_REQUEST_TEMPLATE.md for the whole branch against main, and TITLE.txt (conventional prefix, no version). It changes what finders must do: say so, tvofi's ruling is in dev/programme/RULINGS.md under 2026-12-31. No attribution lines, no opinion.
Push the head to refs/heads/handoff-wip/r13-finder-scope-5; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-finder-scope-5, first line INCOMPLETE until done, then `Fix done: <sha40>`. No pull request.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-finder-scope-5`