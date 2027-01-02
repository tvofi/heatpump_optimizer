Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-tank-recovery-3

Model: opus because it is physics and control: when a tank must start warming before a stated return.
Decision: the blocked repair of #4749's class goes to its third review.

tvofi/heatpump_optimizer, full history; dev/governance/roles/fixer.md. Your base is the reviewed commit ae08b9aed9934a351fa8264578bcf7c3612053a9 (main merged in only on a conflict). Read refs/heads/probe/pre-t-review-r13-tank-recovery-3 at 4e43fd6b37a1e94db2dcb222c17259aa7d21c4aa whole; its harness/ is yours to run. Everything but its blocking point 1 is closed or dismissed: change nothing else.
1. The cause: `away.tank_recovery_hours` divides by `max_electrical_power`, and the planner runs a hot-water block at the level `run_levels` in dhw_charges.py gives (0.8 of it, never under 0.1 or p_min). Take the power from that one place, the full expression and not only the factor. Write no second 0.8: if the expression cannot be called as it stands, give it one owner that both read. Look for every other reader that assumes full power for a hot-water reheat and name each, changed or not, with the reason.
2. Failing test first: a check whose tank is stepped at the power the plan runs at, over the store kinds, with a long reheat (the review's uniform 300 l at 2 kW and -10 C is one). It must fail on the base and kill the mutant that puts full power back. Measure the present check's upper bound (at most 40 % over) against the same power, and say what the bound now is and why.
3. Every house of the review's table again, and round 1's: none colder at the return than on main or on the base; starts and energy before and after, beside main.
4. The sentence in docs/how-it-works.md, "the time it needs at full power", follows the new rule.
5. Null control: a house with nobody away plans byte-identically to main.
Tests of the closure, structure, entities, policy_lint --pr-body on BODY.md. Claim files, VERSION and budgets untouched.
Push to refs/heads/handoff-wip/r13-tank-recovery-3; RESULT.md and BODY.md on refs/heads/probe/pre-t-fix-r13-tank-recovery-3, first line INCOMPLETE until done, then `Fix done: <sha40>`. No pull request, no attribution lines.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix`