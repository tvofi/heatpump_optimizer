# P-R11-80: a self-caused non-required red leaves the merge with an owner (root-cause seat, 2026-11-19)

**Defect.** #3602 (merge 2c84a85c8c) merged with its own `tests / replay` check red on six heads. The check measured `cpu_ratio` 383.2 to 439.3 against a budget of 332.8. The PR body said "This red is the solve's cost on this branch ... no repair in this pull request" and named no carry. Main's push suite skips replay, so the red first showed up on main in the next Nightly `slow` at 2026-11-17T02:10Z. Main's slow job then stayed red for 43.0 h, until #3725 merged at 2026-11-18T21:08Z.

**State (c).** Two rulings were obeyed: "non-required reds never block" (tvofi 11-07) and "nightly still owes a fix". Under them, the obligation to fix is keyed on main's Nightly red, and the orchestrator owns that lane. The key lags the PR's own signal by one nightly (7.1 h here). It also drops the PR's diagnosis: #3725 re-derived the cause from scratch, starting 42.1 h after the merge.

**Countermeasure (narrow rung; no block, no new refusal).** Add a `nonreq` step to `postmerge.py`. For each check that is red at the merged head and is outside `merge_train.py owed-reds` (main graders excluded), it gives one of four results:
- OWNED: the body's line naming the check carries `Carry: <KEY>` or `hotfix|follow-up|fixed by #N`.
- INHERITED: the check is red on main's own push run, or every masked FAIL line is on main's last Nightly.
- OWED: anything else. The step opens a `postmerge-owed` ledger event, which the board already surfaces each sweep.

The step reads `UNREAD` and exits 2 when a log cannot be read, and is never green by skipping.

**Prototype.** `r11/proto/nonreq-red-owner/nonreq_red_owner.py`; the fixed arm is `fixed_arm.py`. Sample results are in `shadow-last20.txt` and `shadow-sample.txt`: 85 merged PRs since 11-07, a sample. The prototype is OWED on #3602 only, with 0 false OWED and 0 UNREAD on the other 84, at 2.3-4.4 s and about 4 core API calls per PR. Full analysis: `r11/local-reports/rca-replay-red.md`.

**Mid-round overlay.** The merge seat runs `python3 -I r11/proto/nonreq-red-owner/nonreq_red_owner.py <PR>` after each landing. An OWED line is acted on in the same turn: a hotfix dispatch or a Carry onto the group.
