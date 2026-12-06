# Re-intake coordinator resume, 2026-12-06 ~18:00Z

Seat scratch: /Users/timmalmstrom/hpo-orch/r10s6/seats/reintake-20261206/ (worktree `wt` there is mine).
Owner order (tvofi, 2026-12-06): findings dropped at intake go to a new verifier and judge; survivors fold into the round.

## Done
- Batch 1 (15 schema rejects): judge b1 at handoff/audit-r11-reintake-judge-b1 1ae846ba9a.
- Folded: groups R11-REINTAKE-dhw-seeds, -unload-reap, -card-slot-floor, -test-barriers on the roster (29a61d88);
  one carry on R11-SEAM-docs; instruments held as P-R11-REINTAKE-INSTRUMENTS in r11/R11-PROPOSALS.md.
- Fixer fires: r11/fires-pending/fixer-r11-reintake-{dhw-seeds,unload-reap,card-slot-floor,test-barriers}.json (sent to main).
- Register patch: handoff/reintake-r11-register e6acf94d8c (b1 only).

## Watching (D3 verifier, cloud box RV-D3, seat D3-rv, opus)
- return:   refs/heads/handoff/audit-r11-reverify-D3
- body:     refs/heads/handoff-body/reintake-r11-v-D3
- progress: refs/heads/handoff-wip/finder-r11-RV-D3 (last HB 17:56Z, 5 checkpoints, all 11 ids present)
- dispatch: dispatch/probe-reintake-r11-v-D3 671053d033; kit dispatch/reintake-r11-kit fc1a7092b8
Re-arm after reboot:  bash /Users/timmalmstrom/hpo-orch/r10s6/seats/reintake-20261206/watch.sh D3  (state in watch.state)
Heartbeat check:      bash /Users/timmalmstrom/hpo-orch/r10s6/seats/reintake-20261206/hb.sh

## Judge batch 2 inputs (11 D3 findings, schema-valid, never registered)
D3-s1-52, D3-s1-62, D3-s1-63, D3-s1-64, D3-s1-65, D3-s1-66, D3-s1-67, D3-s1-68, D3-s1-69, D3-s1-70, D3-s1-71
(finding JSONs in the kit fc1a7092b8; dedup in step0/d3_ledger.out: main's mutation ledger pins nothing on
the mutated lines of 62, 65, 67, 69; same-line pins exist for 63, 64, 66, 68, 70; 71's line moved into
`_usable_day`; 52's `_widen` closure still present; finder recorded 64 and 71 as RED-AS-NULL.)

## Next step, when handoff/audit-r11-reverify-D3 lands
1. cd /Users/timmalmstrom/hpo-orch/r10s6/seats/reintake-20261206/briefs
   BATCH=2 python3 render_judge.py D3=<full sha of handoff/audit-r11-reverify-D3>   -> judge-b2.md
2. bash publish.sh judge b2   -> dispatch/probe-reintake-r11-judge-b2 and r11/fires-pending/reintake-r11-judge-b2.json
3. SendMessage main the fire JSON path (main fires it).
4. Watch: bash watch.sh J2 (handoff/audit-r11-reintake-judge-b2, handoff-body/reintake-r11-judge-b2, handoff-wip/finder-r11-RJ2).
5. On return: fold survivors open at main as in b1 (fold/make_fold.py ROUTE -> D3 destinations; fold/make_groups.py
   pattern; brief_lint; queue lines to main; fixers via fold/fire_fixers.sh, max 4), append b2 rows to the register ref,
   and send main the per-finding summary.
