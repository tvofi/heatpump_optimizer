Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# brc-hygiene-hold

Model: opus because it is hygiene in the control loop and decides whether a release's largest merge needs one more repair.
Decision: may pull request 5033 merge at e8abc421c1b92c34d0c03020c4e1b03354bd2833 as it is, or must the disinfection hold of one-store combi tanks come back first?

You wrote none of it. tvofi/heatpump_optimizer, full history. Head e8abc421c1b92c34d0c03020c4e1b03354bd2833 (refs/heads/feat/r12-batch-r-combi); compare with tag v11.3.5 and origin/main. Change nothing on those branches. First answer within 40 minutes.
Found by the joining seat (8588771ce7 on refs/heads/probe/pre-t-brc-on-m2-final, repro/hold_steps.py): `dhw_charges.hold_steps` answers 0 for every combi store, because it asks for a field `limited` that DhwStore no longer has. In v11.3.5 a combi store's disinfection charge stayed on for DHW_LEGIONELLA_HOLD_MINUTES more, "which the heating draws down within the hour". tests/features_plan.py:11107 calls 0 right for the layered store. Nothing says it for the stores that stay one body of water (uniform, tank in tank: `one_store`).
1. For layered, uniform and tank in tank, on at least 30 cold and mild houses each, a disinfection cycle due: plan it at the head and at v11.3.5 as the program does, play it on the house, and judge it by the product's own credit rule (legionella.py, running_cycle.py), not by the plan. Report how many cycles are credited, how many attempts and hours it takes, the longest time without a credited cycle over 14 days, and the electricity.
2. Null control: a separate tank, unchanged between the two.
3. If a one-store combi is worse than v11.3.5: what else holds it (the credit's margin, the retry, the live hold in the arbiter), is a cycle ever never completed, and write the smallest general repair (the store's own property decides, no special case), with its failing test first, a fault that turns it red, and guard_pins, features_dhw, features_plan and structure green. Push it to refs/heads/handoff-wip/r12-brc-hygiene-hold on top of the head.
4. If it is not worse: the branch in hold_steps is dead; say so and what to delete in round 13. No push.
RESULT.md on refs/heads/probe/pre-t-brc-hygiene-hold, first line INCOMPLETE until done, then `HOLD NOT NEEDED` or `REPAIR <sha40>`. No pull request, no comment.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `brc-hygiene-hold`