Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-tank-recovery-2

Model: opus because it is physics and control: when a tank must start warming before a stated return.
Decision: the blocked repair of #4749's class goes to its second review.

tvofi/heatpump_optimizer, full history; dev/governance/roles/fixer.md. Your base is the reviewed commit 65651c194eadc1d09f5065b6805948343584cf72 (main merged in only on a conflict). Read refs/heads/probe/pre-t-review-r13-tank-recovery at 2e94f04bba whole; its harness/ is yours to run.
1. Blocking point 1: the reheat estimate must count the share of a charge that warms the heating part of a combi store. Use the model's own inverse (`dhw_added_power_kw` or the function under it), no second formula. Failing test first: a `uniform` store with share 0.7, the estimate against the tank model stepped at full power; and a check that kills the mutant that drops the exchanger.
2. Note 2: keep the start signal until the return while the stated return is unchanged. Take it if it stays simple; show starts and switchings before and after on the reviewer's cases.
3. Note 6: the sentence in docs/how-it-works.md.
4. Every house of the review's table again: none colder at the return than on main, none that lost what round 1 won.
Tests of the closure, structure, entities, policy_lint --pr-body on BODY.md. Claim files, VERSION and budgets untouched.
Push to refs/heads/handoff-wip/r13-tank-recovery-2; RESULT.md and BODY.md on refs/heads/probe/pre-t-fix-r13-tank-recovery-2, first line INCOMPLETE until done, then `Fix done: <sha40>`. No pull request, no attribution lines.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-tank-recovery-2`