# Carry routing, R11-OUTSIDE-HYBRID-SOURCE-P5 and R11-CLOSEOUT-CLEANUP

Seat fixer-r11-carry-route-1218. Measured at main 2f8bf998816f4b9902052054afa004facd88423a, 2026-12-18.
Roster: handoff/audit-r11-roster at 4130960fb821022d26ec7b67c8620d6bdb65262d (one edit: R11-CLOSEOUT-CLEANUP resume.next_step now holds the classification below; lint gate `TOTAL: 0 error(s) from a fresh origin/main checkout`). No pull request opened.

## R11-OUTSIDE-HYBRID-SOURCE-P5: held at carries-open, decision owed

- `roster_edit.py set-stage R11-OUTSIDE-HYBRID-SOURCE-P5 done` refused: `HELD ... at carries-open, not done: it owns open #4001 with no other live owner; wire each to its next owner or close it`. No P5 edit was pushed.
- #4330 (merged at fc92a3a725) routes two carries to dev/programme/carries/carry-4001.json. Both are still unbuilt at main:
  - entry 1 (wood_fuel_from_parts prices pump heat at compute_cop): the entry's own control prints wood `[2.7125, 2.625, 2.5375, 2.45]` against space_cops `[2.7125, 2.566, 2.5375, 2.45]` under mixing_valve_mode manual; null control, mode none: both lists equal.
  - entry 2 (the chart's hot-water heat price at the bare dhw_cop): `grep -n 'heat_per_cop_kw(self.params, level)' .../dhw_charges.py` prints line 177, `grep -n 'heat_price.heat_prices(result.prices' .../coordinator.py` prints line 4935 with `result.dhw_cop`; the entry says empty output from either would mean the divergence is gone.
- No live group fits: every roster group listing #4001 is done or carries-open, and R11-OWNER-ROLE-SLOT-PICKERS (the one group still not started) owns the options-flow role pickers, not heat_price/wood_fuel. finding-propagation.md's remaining destination is a new group cut for these two carries (`roster_edit.py append-group`). That is a planning decision I did not make: **orchestrator: cut a group for #4001's two carry-4001.json entries (then P5 can go done), or close #4001.**

## R11-CLOSEOUT-CLEANUP, carries 0-43

Already marked before this seat, no change: 0 moved, 1 dismissed, 2 implemented, 3 implemented, 4 moved, 5 moved, 6 dismissed, 7 dismissed, 8 implemented, 9 dismissed, 10 dismissed, 11 moved, 12 moved, 13 dismissed, 14 dismissed, 15 moved, 17 implemented, 18 moved, 19 moved, 22 implemented, 23 implemented, 27 implemented, 28 implemented, 29 moved, 30 dismissed, 32-39 implemented, 42 moved.

- 16: (a) closeout-run step, left. Still open at main: dev/programme/HANDOVER.md:1642-1643's dry-run command has no `--orch-root`, and running it prints `closeout: REFUSE: --orch-root is required` with rc 2. Control: the same command with `--orch-root <dir>` prints no REFUSE line and runs on until a 30 s timeout. The closeout run fixes the command when it edits HANDOVER.md.
- 20: (a) closeout step, left. Item 5: a search of HANDOVER.md at main for running-session state found none; line 13 states that such state is kept out of the file. Item 6 (the D16 escape-row count, the round-start card record) belongs to the next evaluation revision.
- 21: (a) closeout-run step (the class-issue enumerators), left.
- 24: (a)/(b) operator step on the train-log host, left. It is not in the round's only in-tree proposal set, dev/programme/triage/r11-fold-in.md (P796-P800). No round-end proposal file exists in the tree yet, so there was nothing to mark. **Orchestrator: include it in the round-end triage set.**
- 25: (d) owner ruling owed, left. Verbatim ask: "Making `checkPrBody` refuse an id `frictionKey` resolves to no file changes what a seat may write in `## Friction` (the template's `<rule_id>`), so it is a contract change, not a fixer's choice." No Friction-vocabulary ruling is in dev/programme/RULINGS.md, and #3766 is open.
- 26: (d) owner ruling owed, left. Verbatim ask: "Moving either reader changes what a `## Friction` line may say." The same ruling decides it (#3766).
- 31: (a) operator step, left: `roster_queue.py stats` at the orchestrator's HPO_STATE_DIR, which this container does not hold.
- 40: (d) owner ruling owed, left. RULINGS.md does not confirm #3767's widths (the only nearby line, RULINGS.md:110, does not name 3767 or sysid). Measured: the class enumerator dev/audit/rounds/round11/sweep/P5/D14/sweep-P5/enumerate.py fails at main in both modes (default and `--null`) with `TypeError: SysIdConfig.__init__() got an unexpected keyword argument 'enabled'`. It cannot read 0 until it is ported; the port is the closeout run's, after the ruling.
- 41: (c) could not be measured, left. sweep-I4.md at main names `bash dev/audit/rounds/round11/D14/sweep/i4_enum.sh`, but no ref on origin holds that path (exact-path scan of every local and remote ref and archive tag), and handoff/audit-r11-register no longer exists. **Orchestrator: say where the I4 enumerator lives, or have the closeout run rebuild it.**
- 43: implemented (312b6f72), verified. The scheduled Nightly run 50195428148 at 322be4598a (which descends from #4334) reads `a9:no_growth ... max t/l/s=1/47/19` (floor) and `1/93/57` (stable), both ok. #4329's head read `max t/l/s=3/47/19`, red.

Seat notes: the dispatch's seat key names group R11-OWNER-SETUP-PROCESS-VIEW, but the fire text names R11-CLOSEOUT-CLEANUP; the fire text's key was used. Commits use the fire text's identity, hpo-fixer, not the brief's tvofi. Carry: dismissed: dispatch-text mismatch, no tracked file involved
