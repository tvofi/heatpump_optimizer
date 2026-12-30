Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# brc-surv-a

Model: opus because each surviving fault needs a judgement: a missing check, or code that changes nothing and can go.
Decision: the big batch's mutation check; it refuses the merge while a changed line has a fault no test sees.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Base: 4fed66ae6f6611963f663709678ae1833100a6ca on refs/heads/handoff-wip/r12-brc-tests-last. No pull request. The production code is frozen: change files under tests/ only.
Your sites: in logs/remaining_unpinned.txt of 67f660069425e37f316e40733c88c81597b6dabd (refs/heads/probe/pre-t-brc-tests-last), the lines of custom_components/heatpump_optimizer/zone_physics.py, the first 24 in the file's order. Each line names the place, the kind of planted fault and the scripts it already survived.
For each site, in this order:
1. Try the scripts not yet named there that reach the line (features_model, features_plan, features_dhw, features_inputs, features_surface, physics_metamorphic, optimality, generality_matrix, stress excepted). A kill found is only recorded.
2. Else write a check of what the line is FOR: a physical or planning result a house would notice, red with the fault and green without it, on two processor kernels where it is numerical (OPENBLAS_CORETYPE Haswell and SkylakeX). Several sites may share one check. Never a check that repeats the formula.
3. If the fault cannot change any result, prove it (why, with a run over random inputs) and record it as equivalent in the ledger, in the ledger's own form with its reason. If the line itself is dead, say so in the report; do not delete production code.
Put new checks in ONE new function of tests/guard_pins.py named for this job (_brc_zone_physics_first), so that several jobs join without conflicts; add ledger files only for your own sites.
At the end: tests/mutation_table.py --scope changed with your sites pinned or triaged (show that none of yours is left), guard_pins, entities, comment_ratchet, class_ratchet whole, side by side with a log each. Write a commit every ten sites and push it.
Your result refs are exactly refs/heads/handoff-wip/r12-brc-surv-a and refs/heads/probe/pre-t-brc-surv-a (RESULT.md, first line INCOMPLETE until done; a table of site, kill or reason).


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `brc-surv-a`