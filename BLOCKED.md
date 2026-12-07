Question: two reds this branch causes need a ruling before a repair. (A) tests/features.py's flat-fee null control fails at the head on 3 of 4 kernels. The head's fee solve reaches a lower objective than main's, and the no-fee solve misses that basin. Do you want a solver-side repair (out of this group's seed scope), a rewritten null control, or a narrower seed set? (B) The replay fixture owner-2026-10-30-away.json costs more per cycle at the head. Is that inside the mandate, or does it need its own ruling? Figures below. (C) The seven sub-2.0 allowance rows: keep them (CI's SkylakeX draw needs three of them), or drop them as the CONTINUATION's item (2) reads?

Seat: fixer-r11-reintake-dhw-seeds-4174-red, group R11-REINTAKE-dhw-seeds. Code head: 6d04ae288f426bc05d8c5ba9304512ad6535371b (refs/heads/handoff/r11-reintake-dhw-seeds-4174-red), prepr clean (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, rc=0); body on handoff-body/r11-reintake-dhw-seeds-4174-red. Items (1)-(6) of the CONTINUATION are repaired; (7) and the reds below wait on these rulings.

(A) The refusing check: `tests/features.py` "a flat fee moves no energy INTO either half of the day — the null control". CI fast 3/4 (job 146341097456, `blas SkylakeX`) printed `FAIL ... [day 42.97 -> 46.65 kWh, night 18.78 -> 16.63 kWh under a uniform fee]`. The CONTINUATION named a different check for fast 3/4. That check is entities.py's budget-table check, and it is repaired.
Driver: golden flat-price scenario, `optimize()` with and without +0.25 on every price, kWh per half-day (the check's own arithmetic).
- Head: SkylakeX FAIL (day 46.65), Sandybridge FAIL (46.65), Nehalem FAIL (46.65), Haswell PASS (43.06).
- Main 578ebe43c3 (the merge base; the null control): PASS on all four kernels (day 41.99).
- SkylakeX objectives. No fee: 91.208254 at both ends. With the fee: main 109.396637 (60.713 kWh), head 109.328011 (63.285 kWh).
- Main's fee costs 18.188 over 60.713 kWh, so 0.2996 per kWh. Using that rate, the head's fee plan without the fee would score about 90.37, below the no-fee solve's 91.208. This is inferred from the two objectives; nobody has evaluated that plan directly. The fee solve finds the better plan, and the no-fee solve stops in a worse basin.
- Options: (1) the no-fee solve reaches that basin too, a solver change past this group's seed scope; (2) the check compares the two plans on equal footing, which rewrites a null control and needs your sign-off; (3) a narrower seed set (variants A and C in the body) gives up objective.

(B) Replay, `tests / replay` (not in `merge_train.py owed-reds`). CI job 146341097441, owner-2026-10-30-away.json: `cpu_ratio 1330 over its budget 589.7` at ref_ms 20.67. COST_DRAWS' clean owner draws at main read 392.8-441.9 (tests/replay_cost_draws.tsv, 2026-11-18), so the head is about 3x per cycle. Locally, `OPENBLAS_CORETYPE=SkylakeX PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/owner-2026-10-30-away.json`, main and head run side by side on this 4-core box: main cpu_ratio 576.38 (ref_ms 29.41, 1535.8 s), head 1575.08 (ref_ms 22.95, 3023.9 s). That is 2.73x the ratio and 1.97x the wall clock: this branch's seeds cost the fixture about 2x per cycle. It is not the box, because main read inside its 589.7 budget beside it. This is a different scenario from the shoulder/tariff+pv allowance, so I have not raised `COST_BUDGETS`.

(C) The allowance rows. With main's CPU and memory columns restored, budget_raise_gate.file_raises lists 30 RAISE lines, every one an allowance leaf: eight rows, shoulder/tariff+pv at 2.10/2.11 among them. The other seven sit under 2.0 (1.86-1.93). The earlier BLOCKED.md (d8ad745ac2) measured that CI's SkylakeX kernel needs flat/2z/dhw (1.818/1.826) and the three summer DHW rows (1.857 evals) over the 1.80x factor. Without those rows, the merge push's stress run goes red.

(D) The CPU budgets. With main's table and SOLVE_BUDGET_RATIO 244.07 restored, CI's main reads shoulder/tariff+pv+cycle at 165.4x (Haswell, job 146325140460). The head adds about 1.8x on that scenario (capture_work_rows, Haswell evals 1.812), so the merge push may read about 300x against the live ceiling of 268.5x. This box does not reproduce main's figures (main read 206.6x here), so the documented re-record rule cannot be applied on it. Re-recording on the hpo-ci container, or a ruling, is owed before the merge push.

---

Second stop: `bash tools/audit/seat/body_push.sh r11-reintake-dhw-seeds-4174-red <BODY.md>` exits 4. The body passed `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` first (`PRE-PR: 6d04ae288f426bc05d8c5ba9304512ad6535371b 00000000000000000 rc=0`), and the vacuous probe reads `PASS ... rule A 0, B 0, C 0`. Its last lines:

    review-packet handoff: no group at 6d04ae288f42, 0 live, 0 dispatched carries, 0 refused
    CARRY-MISSING R11-REINTAKE-dhw-seeds body item e951bb1c: not in its brief or carries: '- The flat-fee null control, the owner replay cost, the seven sub-2.0 allowance rows and the CPU cei'
    CARRY-LANDED: 1 missing
    body_push: a carry above is not in its group's brief or carries; land it on the round's roster branch (carry_audit.py land-ops), then push the body
    body_push: REFUSED CARRY-LANDED
    body_push: refused body kept at handoff-wip/r11-reintake-dhw-seeds-4174-red-body 9a4cbf7a5277d97d81ac86967964e25ac735b4af

The carry names this group, pending the orchestrator's rulings on questions (A)-(D) above. The relay folds it and re-runs body_push.sh. The code head stays 6d04ae288f426bc05d8c5ba9304512ad6535371b on refs/heads/handoff/r11-reintake-dhw-seeds-4174-red.
