Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-m2-heat-fe8fa4f6

Model: opus because it reviews repairs of faults that reached users
Decision: whether the late repairs merge before v12.0.0.

tvofi/heatpump_optimizer. Full history (`git fetch --unshallow --tags origin`). Role: dev/governance/roles/fix-review.md; you wrote none of this. Head: fe8fa4f60fc878a3f49cb28bae8e34de30d080ef (refs/heads/handoff/r12-late-repairs, an early checkpoint; a second commit follows, reviewed as a difference). Base: a5b4956115a9a399e00bf0a157b2f22779569653.
Part HEAT: the valve curve and the pump (observe_valve_shift, emitters.loop_stopped, circulation.observe_flow, VALVE_PROBE_WARMUP_H, ValveCurveShift) and the hybrid step (_lift_substeps, _prep_lift, _step_series_lift in valve_store.py; the new scenario winter/1z/space/valve-hybrid in tests/stress.py and stress_budgets.json: is its budget a measured cost, and does the hybrid solve stay within the old time?). These two harm houses on main today, so ask: is the cold house of late review #5016 and the wrong heat of #4967 really cured, over the matrix valve mode x pump on, off, no sensor x one and two zones x outdoor -8 to 12 C, scalar and batch? What do houses without such a valve get: the same plan, bit for bit? Findings to check against: refs/heads/probe/pre-t-late-5016*, -late-4967*, -late-4962*.
For every repair: the finder's harness red on the base and green here; a mutant of the repair turns a test red; a null control. Look for the same fault one step further (another valve mode, the batch twin, the published plan, the learner). No repair of your own.

Publish early and often to refs/heads/probe/pre-t-review-m2-heat-fe8fa4f6, RESULT.md, first line exactly `Fix review: approve fe8fa4f60fc878a3f49cb28bae8e34de30d080ef` or `Fix review: changes needed fe8fa4f60fc878a3f49cb28bae8e34de30d080ef` or INCOMPLETE. Then findings, worst first: file:line, which house, how to see it, smallest repair, `Carry: #<number>` or `Carry: dismissed: <reason>`. Every command with return code; what was not covered. No push elsewhere, no comment on GitHub. Placeholders for home and temporary paths. Post DONE with the ref and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-m2-heat-fe8fa4f6`