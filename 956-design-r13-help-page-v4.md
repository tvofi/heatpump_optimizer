Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# design-r13-help-page-v4

Model: opus because the repair decides when the page may say Fine, and the plan's start is a state question.
Decision: the help page's note is approved for builders in round 13's fix phase.

tvofi/heatpump_optimizer, full history; dev/governance/roles/designer.md at main. The note at 59620677ea2dcc8872d50afcf9adda8814984e2e (refs/heads/design/r13-help-page-v3) drew its third revise: refs/heads/probe/pre-t-review-r13-help-page-v3 (7511932cfc), which says a small repair ends it. By design-review.md this version is the minimal shape a fixer can start from: the two points as the review wants them, and what is not needed for them leaves as a Carry line.
1. The store's own sensor through `store_probes(...).direct_dhw`: `hot_water` and the start of `plan_dhw` go by it; the one-sensor combi house in one and two zones added to houses.py.
2. Each accepted plan keeps which of house, lower floor and tank sensor were read for it; the proof is that record. Say in which module it lives (the coordinator class has no headroom; structure.py's budgets), who writes it, and that it is gone after a restart until the first plan. Test: sensor dead, solve, sensor back, publish without a solve.
3. The two checks of test_v3.py that set `reading_ok` by hand set the new fact.
4. Shorten: the note is over the contract's length; cut words, not rules.
Push to refs/heads/design/r13-help-page-v4 with spike/; RESULT.md on refs/heads/probe/pre-t-design-r13-help-page-v4, first line INCOMPLETE until done, then `Design: <sha40>`. No production code, no pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-r13-help-page-v4`