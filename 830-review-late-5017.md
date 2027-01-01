Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-late-5017

Model: opus because it is an adversarial review of merged product code that no independent seat has judged
Decision: whether what #5017 (merged head d2536ff8611e) put on main must be repaired before v12.0.0.

tvofi/heatpump_optimizer. #5017 (merged head d2536ff8611e) is merged, and the seat that made its final commit also wrote its approving verdict, so its last state never had an independent review. No full test run was made before the merge. Subject: batch P: options schema, zone set-up flow, simplifications; the policy-docs check was red on GitHub at the merge; SIMPLIFY-P11 is recorded as done there although its removals are missing. You wrote none of it.

Follow dev/governance/roles/fix-review.md from main, but judge what is on main NOW (5f85c2f1743fcf3e5db7ce83e10010721040c5d1): a fault repaired since is a note. Full history first (`git fetch --unshallow --tags origin`).
1. The diff the pull request brought to main (`git diff <merge>^1 <merge>`), product code first. Compare it with the branch's earlier heads and with main before it: did resolving conflicts lose, revert or double anything, from this work or from another merge? Name each case with both commits.
2. Product behaviour: wrong results, crashes, an installation kind made worse, a setting that stopped working, an upgrade from the version before. Reproduce each finding with a small harness; no finding rests on reading alone if it can be run.
3. Tests: checks loosened, deleted, or pinned to a wrong value; claims in the pull request's text that main does not hold.
4. Compare with what its groups asked for: refs/heads/handoff/audit-r12-roster, dev/programme/rosters/wave-r12-groups.json.
Main's red checks known today, not findings: tests/features_plan.py two-floor reference, tests/stress.py evaluations and tests/doc_claims.py from #5026; tests/features_model.py seams and tests/harness_headers.py's sysid harness, waiting for Batch R + Combi.

No pull request, no comment, no push but your result ref. PYTHONPATH=tests/hastub for scripts run outside tests/run.sh. A security or privacy fault: write only `private` and its file in the record, nothing else about it. Publish to refs/heads/probe/pre-t-late-5017 an orphan commit with RESULT.md and your harnesses: first line `clean`, `repair-before-tag` or `repair-later`, then findings worst first (file:line on main, what happens, which houses, the number, how to see it, size of the repair), then what you did not cover. Mark it INCOMPLETE in the first lines until the end. Replace home and temporary paths by a placeholder. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-late-5017`