Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md. PRODUCTION, critical. After #4872 (main 7fb57fa3) three heads conflict in coordinator.py; you resolve them as ONE stack, merge order A, B, C.
A: #4855's live head e9454efe08a7 (refs/pull/4855/head) + origin/main (7fb57fa3 or newer) -> refs/heads/handoff/r12-fix-4855-m1 (first parent e9454efe).
B: the #4854 rebuild 060eeb51f211 (refs/heads/handoff/r12-fix-4854-rebuild2) + A -> refs/heads/handoff/r12-fix-4854-rebuild3 (a new pull request; first parent 060eeb51).
C: #4809 (live b779d7ff lineage, with its reviewed bf9422e6b2e7) + B -> refs/heads/handoff/r12-merge3-4809; class_ratchet.json is the union with what #4876 (dc840245) and #4878 (3ba4f05c) record, since both land before it.
In the finally of _async_update_data: #4872 moved `self._refresh_task = None` below the awaited disinfection follower, so the task handle stays set while that await runs; #4854's hand-back also awaits, so it belongs above that line. Expected order: hand-back (if not actuated and not released), follower, `self._refresh_task = None` (exactly once), take_trailing. Prove with a check that the handle is still set during the hand-back.
Both sides' content is kept; each pull request's own product diff stays unchanged (print the patch id per PR before and after); measure the structure budgets at each step (a value is never raised over both parents: stop and say so). Publish a RESULT per step as soon as it is finished (push the handoff and its body with tools/audit/seat/body_push.sh, body noting `stacked on <predecessor>`), so A does not wait for C. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or handoff push. Open and edit no pull request. Install the merge drivers first (python3 tests/env_drift.py --install-merge-driver). Never rebase. Instrument freeze: no new tooling. Post DONE with the three heads and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `coord-stack-r12`