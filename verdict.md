Design review: approve a4d4a60e502713cf7eb8d4078d393a2b294d1376

Delta design review of `R12-SEAM-actuation-feedback` part 2 (r4 re-cut) against prior verdict `0a8720b03646bd289fb8dbf17a0c70cd84cea361` (`probe/design-review-actuation-p2-88e598b8-local`), `origin/main` `aa618b5ad1461b66b60f3ced11609eff1dbfab0d`, and current `origin/main` `df1b732a1bc45d6b2878ac481414872bb517ddec`. Target ref `design/r12-seam-actuation-feedback-p2-fresh` has not moved (`a4d4a60e502713cf7eb8d4078d393a2b294d1376`). All prior r3 blockers and code notes are resolved, `spike.patch` applies cleanly on `aa618b5ad146` with byte-identical base blobs on `df1b732a1bc4`, independent `m6_feedback_checks.py` (11/11) and `m5_level.py` parity (6/6, `diff=+0.000000`) pass, zero production files exist on the design branch, and privacy checks pass.

## Decisions quoted

All open rulings required before fixer dispatch are recorded here:

- **Decision 1 (`flow_unread`, owner 25 Dec ruling):** no loop where supply is unread (`phases=0,10,20`: `flat=6/5` worse, max `+0.319 +- 0.021` at `3-0`, `mov=5/6` max `+0.954 +- 0.038`).
- **Decision 2.1 (`ret_warm_off-1` / warm-return, owner 2026-12-27):** KEEP (`phases=0,10,20`: `ret_warm_off-1` `flat=1/10`, `4x1|8 +0.091 +- 0.033`; `ret_warm_off+1` `flat=0/10`).
- **Decision 2.2 (`design.md` Decision 2, `flow_prog3.0`, owner 2026-12-27):** ACCEPT (`phases=0,10,20`: `flat=4/7` worse, max `+0.538 +- 0.124` at `3-0`, `first|6 +0.199 +- 0.017`, `4x1|5 +0.043 +- 0.005`, `4x1|8 +0.021 +- 0.009`; `mov=4/4` max `+0.548 +- 0.087`).
- **Decision 2.3 (`design.md` Decision 3, Flow `radiators/winter_moderate`, owner 2026-12-27):** ACCEPT (`m6_solver` `cycle=30` settled `2..8h` `+0.073`, `0..6h` `+0.002`, r2 unsettled `24h` `+0.065 +- 0.022`; `m5_level` `9304-1` flat `+0.082 +- 0.017`, `9303-2` flat `+0.034 +- 0.005`).
- **Decision 2.4 (`design.md` Decision 4, `flow_off+1`, `flow_mcp0.5`, nominal `flow`, owner 2026-12-27):** ACCEPT pending r4 -- r4 post-fix multi-phase Linux sweeps verified in `results.txt` (`flow_off+1` `flat=3/8`, `4x1|8 +0.124 +- 0.055`, `3x3|6b +0.081 +- 0.028`, `first|6 +0.041 +- 0.015`, `mov=3/7` max `+0.545 +- 0.014`; `flow_mcp0.5` `flat=2/5`, `3-0 +0.030 +- 0.004`, `first|6 +0.010 +- 0.008`; nominal `flow` `flat=2/9`, `4x1|8 +0.017 +- 0.014`, `first|6 +0.009 +- 0.005`).
- **Decision 5 (`floor_dhw/winter_moderate` `+0.141`, orchestrator under standing mandate `7995383668`):** accepted provided no code defect causes it. Checked: `bill=+2.498 + comfort=+0.112 + end=-2.469 = +0.141`, `starts 10->2`, `gstarts 1->0`, `qual=180/149:225/223`, `psteps=12/15`, `kwh 8.24->10.87`, `dhw 49.2C/0.00h / 49.2C/0.00h`. The single-phase `00..06h` delta reflects continuous running adding `2.63 kWh` mostly retained in thermal mass with zero DHW deficit; no code defect in `spike.patch`, `m5_level.py`, or `m6_solver.py` causes it.

## Prior r3 blockers verified fixed

- **dr-p2-r3-1 (`_learn_offset` clock step-back):** `spike.patch` restores `min(max(0.0, utc_elapsed_seconds(now, rec.seen)), FEEDBACK_WINDOW.total_seconds())` matching `origin/main:924`; `m5_level.py:178` matches. Verified by `m6_feedback_checks.py` (`PASS clock_step_back: spike=0.06 m5=0.06`).
- **dr-p2-r3-2 (`heating_level_kw` `rec.loaded` and floor gate):** `spike.patch` gates `rec.order[1]` on `rec is not None and rec.loaded` and requires `planned_draw_runs(s, modulation_floor=floor)` and `planned_draw_runs(w, modulation_floor=floor)` (`planned_draw_runs` imported at `duty_switch.py:64`). Verified by `m6_feedback_checks.py` (`PASS latched_split_dhw_below_floor: loaded_dbf=2.0 unloaded_split=2.0 unloaded_collapsed=3.5`).
- **r3 Points 1 & 2 (post-r4 Linux sweeps, non-vacuous `m6_solver.py` runs, `_clone_memo` fix):** `results.txt` records post-r4 Linux `m5_level.py` sweeps (24 Flow rows `bound`/`boundn`, `null 0/96`; `radiators` Flow; 7-unit `phases=0,10,20` matrix) and non-vacuous `m6_solver.py` runs (`_clone_memo` handles `asyncio.Lock`, `asyncio.Future`, and `store._Reads` without `os.fork()`; `null 0/5` daytime and `0/7` active; 7 active Flow `cycle=30` `0..6h` rows with `qual=1365/1180:1410/1396`; settled `radiators/winter_moderate` `2..8h` `+0.073`; burning `wood_4way/winter_typical` `0..24h` `-1.283`; `combi/winter_moderate` honestly flagged `VACUOUS` DHW-only). Row arithmetic and Batch B1 totals cross-check cleanly.
- **dr-p2-r3-5 (gap-reset test mutation):** `m6_feedback_checks.py:246-251` mutates `held.offset_k = 0.06` before the 4-minute gap and asserts persistence; verified in independent run.
- **dr-p2-r3-6 (`const.py` citation):** `design.md:59,76` cite `const.py:461-492`; verified `def topology_layout_valid` at `const.py:461` through `return False` at `const.py:492` on both `aa618b5ad146` and `df1b732a1bc4`.

## Checked and confirmed

- **Patch applicability and base currency:** `git apply --check spike.patch` passes on `aa618b5ad146`. Blob SHAs for `arbiter_record.py` (`8943b1a52c`), `duty_switch.py` (`aa7c89ebb9`), `pump_arbiter.py` (`b7c4072183`), and `duty_legs.py` (`6045d9b900`) are identical between `aa618b5ad146` and current `origin/main` `df1b732a1bc4`.
- **Zero production files and privacy:** `git diff --name-only 5b44b10d95..a4d4a60e50` lists only 13 design/harness files (`design.md`, `results.txt`, `spike.patch`, `dev/audit/harnesses/{m4_*,m5_level,m6_feedback_checks,m6_solver}.py`). `ref_privacy.py guard --strict` over `5b44b10d95..a4d4a60e50` exited `0`.
- **Independent `m6_feedback_checks.py` (11/11):** applied `spike.patch` cleanly to extracted `aa618b5ad146` tree and ran `m6_feedback_checks.py`: `ALL_CHECKS_PASSED` (including `clock_step_back`, `latched_split_dhw_below_floor`, and `pass_origin_and_gap_reset` with `offset_k=0.06`).
- **Independent `m5_level.py` parity (6/6, `plant=floor`, `unit=flow`, `phase=0`):**
  - `9303-0` (`long=False`): `spike=30.236000 (16)` vs `bound=30.236000 (16)`, `diff=+0.000000`
  - `9304-6` (`long=False`): `spike=30.653000 (62)` vs `bound=30.653000 (62)`, `diff=+0.000000`
  - `9303-11` (`long=False`): `spike=10.601000 (20)` vs `bound=10.601000 (20)`, `diff=+0.000000`
  - `9303-0` (`long=True`): `spike=22.024000 (11)` vs `bound=22.024000 (11)`, `diff=+0.000000`
  - `9304-6` (`long=True`): `spike=12.677000 (14)` vs `bound=12.677000 (14)`, `diff=+0.000000`
  - `9303-11` (`long=True`): `spike=12.344000 (9)` vs `bound=12.344000 (9)`, `diff=+0.000000`

## Notes for the fixer

- **1-minute stop-hold offset (`spike.patch` vs `m5_level.py:186-197`):** disclosed in `design.md:56`; parity remains `diff=+0.000000` across all 6 rows.
Carry: R12-SEAM-actuation-feedback (item dr-p2-r3-3)
- **Neutral `rec.ask_k = 0.0` on stop (`spike.patch`):** pin as intended in `tests/features_actuation.py` if kept.
Carry: R12-SEAM-actuation-feedback (item dr-p2-r3-4)
- **`served_leg` `rec.loaded` asymmetry (`duty_switch.py:735`):** `heating_level_kw` checks `rec.loaded` before reading `rec.order`; `served_leg` only writes `rec.order` when `rec.loaded` is true, so `heating_level_kw` is strictly safer. Align or pin if touched.
Carry: #4654 (item dr-p2-r4-1)
- **`m6_solver.py:278` 2-arg `pa._step_kw` call on unpatched main:** `m6_solver.py` invokes `law[0](*a[:5])` against unpatched `aa618b5ad146` (space-only, disclosed in `design.md:96`). `#4654` two-leg combined-level behaviour is verified directly on `spike.patch` by `m6_feedback_checks.py`.
Carry: R12-SEAM-actuation-feedback (item dr-p2-r4-2)
- **`_clone_memo` traversal scope (`m6_solver.py:217-244`):** skips `__slots__`-only objects and dict keys; adequate for current `ArbiterState`/`_Held`/`store._Reads`.
Carry: dismissed: harness helper only, zero production impact (item dr-p2-r4-3)
- **Secondary un-rerun rows & fixer tests:** 9 secondary Flow `cycle=30` `m6_solver.py` setups and 9 secondary `m5_level.py` matrix units are un-rerun in r4 and disclosed in `design.md:90`. Add failing tests first in `tests/features_actuation.py` covering all 11 `m6_feedback_checks.py` cases plus required mutants, update `tests/features.py:66282,80192,95950`, `tests/mutation_ledger/killed_by/pump_arbiter.py/_sampled*`, docs, and translations.
Carry: R12-SEAM-actuation-feedback (item dr-p2-r4-4)
- **Roll-up and inbox carries:** `#4747` remains open (`#4405` open, `#4654` closed by this part); the three non-`note_stop` carries from `6006c868a80a` remain outside this PR.
Carry: #4747

Token count: not reported by this seat's harness.
