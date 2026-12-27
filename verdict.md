Design review: revise 88e598b86f95f72608bfb914560e8265a12be297 harness: post-r3-fix m5_level multi-phase/null and non-vacuous m6_solver rows remain unrun

All round-2 code points are resolved and verified against live `origin/main` `aa618b5ad1461b66b60f3ced11609eff1dbfab0d`: `_feedback_bounds` ceiling clamp, `#4654` `rec`/`EntryConfig` threading, `_learn_offset` hold expiry, Decisions 1-4 figures, `m5_level.py` parity (`diff=+0.000000`), full-archive `archscore` (`dS +0.0000 NULL`, admissible), `m6_solver.py` harness repair, and zero production code on the design branch. This third note still draws `revise` on `harness` solely because the post-r3-fix heavy evidence runs listed as pending in `design.md:44,86` and `results.txt:109-112` were not executed before handoff. Per `design-review.md`, this third `revise` routes to a minimal re-cut (or execution of the pending runs before fixer dispatch) with the remaining items carried below.

## Points

1. **Post-r3-fix `m5_level.py` matrix and null control are unrun.** `design.md:86` and `results.txt:23,39,110` still quote pre-r3-fix numbers (before the outer `hi` clamp fix at `m5_level.py:204` and hold-expiry clear at `m5_level.py:186-187`). Parity on `9303-0`, `9304-6`, and `9303-11` is verified here at `diff=+0.000000`, but the post-fix 24 Flow rows, multi-phase Flow/Return matrix (`phases=[0,10,20]`), and `--null` control have not been run. Wanted: run `m5_level.py` on the r3 harness/law (`24` Flow rows, `phases=[0,10,20]` matrix, `--null`) and record the outputs in `results.txt` and Decisions 1-4.
Carry: R12-SEAM-actuation-feedback
2. **Non-vacuous `m6_solver.py` rows and `--null` are unrun.** `design.md:41,44,62-63,68,70,82,86` and `results.txt:86-104,111` properly reclassify r2's `0.000` rows as `VACUOUS`, explain the `25.0 C` Flow gate vs `ROOM_C=21.0` interaction, remove `os.fork()`, reset `m4.Pump.DHW_KW`, and add `ENTITY_MIN`, `qual`, `psteps`, and `gstarts` (smoke-tested cleanly here: `floor/winter_moderate`, `flow`, `cycle=120`, `settle=0`, `hours=1`, `wall=17.0s`, zero deprecation warnings). However, zero post-r3-fix rows with `active_passes > 0` exist yet for Flow `cycle=30` (including settled `radiators/winter_moderate` and the remaining matrix setups named in r2 verdict `79c539057537`), `combi`, burning `wood_4way`, or `m6_solver.py --null`. Wanted: run those active partial-load rows (`active_passes > 0`) plus `--null` and record `qual`, `psteps`, `gstarts`, and one-number deltas in `results.txt`.
Carry: R12-SEAM-actuation-feedback

## Decisions open

No fixer is dispatched before every open ruling is quoted on this verdict.

- **Decision 1 (`flow_unread`, `decision: owner`):** no loop where supply is unread (`flat=6/5` worse, max `+0.319 +- 0.021` at `3-0`, `mov=5/6` max `+0.954`). Default keeps the 25 Dec ruling.
Carry: R12-SEAM-actuation-feedback
- **Decision 2 (`flow_prog3.0`, `decision: owner`):** `flat=4/7` worse, max `+0.538 +- 0.124` (`3-0`), `first +0.199 +- 0.017`, `4x1 +0.043 +- 0.005`; `mov=4/4` worse, max `+0.548` (replaces phase-0 `0.31`). Default: accept under no-special-case rule.
Carry: R12-SEAM-actuation-feedback
- **Decision 3 (Flow `radiators/winter_moderate`, `decision: owner`):** `m6_solver` `cycle=30` `settle=0` `+0.065 +- 0.022` (`starts 215->170`, `boundn +0.075 +- 0.012`), plus `m5_level` `9304-1` (`+0.082 +- 0.017`) and `9303-2` (`+0.034 +- 0.005`). Default: accept without a radiator- or rounding-specific branch.
Carry: R12-SEAM-actuation-feedback
- **Decision 4 (`flow_off+1`, `flow_mcp0.5`, nominal `flow`, `decision: owner`):** multi-phase one-price worse rows promoted from verdict `79c539057537` (`flow_off+1` `flat=3/8`, `4x1 +0.123 +- 0.054`, `3x3 +0.089 +- 0.031`, `first +0.041 +- 0.015`, `mov=3/7` max `+0.563`; `flow_mcp0.5` `flat=2/5`, `3-0 +0.030 +- 0.004`, `first +0.010 +- 0.008`; nominal `flow` `flat=2/9`, `4x1 +0.017 +- 0.014`, `first +0.009 +- 0.005`). Pending post-r3-fix multi-phase re-run (Point 1).
Carry: R12-SEAM-actuation-feedback
- **Decision 5 (small real-solver hot-water deltas, `decision: orchestrator`):** holds for cited `cycle=120` rows; Flow `cycle=30` `floor_dhw/winter_moderate` was `VACUOUS` and awaits Point 2.
Carry: R12-SEAM-actuation-feedback

## Notes for the fixer

- **Clock step-back in `_learn_offset` (`spike.patch:346`, `m5_level.py:178`):** drops `origin/main:919`'s `max(0.0, ...)` clamp, so a backward clock jump yields negative `minutes` and drives `offset_k` backwards (probed on `aa618b5ad146` + `spike.patch`: `before=0.06`, `after=-0.06`, `delta=-0.12`). Restore `max(0.0, ...)` and add a backward-clock regression test.
Carry: R12-SEAM-actuation-feedback (item dr-p2-r3-1)
- **Latched split after re-solve shrinks `dhw` below `duty_floor_kw` (`spike.patch:72,462`):** when `rec.order` holds a two-leg tuple and a later re-solve drops `dhw=0.4 < duty_floor_kw=1.0`, `step_duty` returns `"space"`, `heating_level_kw`/`_step_kw`/`_feedback` return `2.4` (`35.5 C`), while `_served_split_kw` skips `step_duty == "both"` and returns `2.0` (matching `served_leg` at `duty_switch.py:737`). Also `heating_level_kw` reads `rec.order` without checking `rec.loaded` (matching `duty_switch.py:735`). Pin or align both paths.
Carry: #4654 (item dr-p2-r3-2)
- **1-minute stop-hold offset (`spike.patch:282-290` vs `m5_level.py:186-197`):** disclosed in `design.md:55`; probed at minute 5 stopped: `spike.patch` returns `(40.0, off=0.30)` and `m5_level` returns `(42.0, off=0.24)`. Parity on `9303-0`, `9304-6`, and `9303-11` remains `diff=+0.000000`.
Carry: R12-SEAM-actuation-feedback (item dr-p2-r3-3)
- **Neutral `rec.ask_k = 0.0` on stop (`spike.patch:299,347`):** when `level == draw` sets `ask_k = 0.0`, a subsequent stop still steps `offset_k` up via `FEEDBACK_DOWN_K` (`0.06` at minute 1), matching `m5_level.py:189`. Pin this as intended in `tests/features_actuation.py` if kept.
Carry: R12-SEAM-actuation-feedback (item dr-p2-r3-4)
- **Gap-reset test comment (`m6_feedback_checks.py:245-250`):** comment says `# Mutate offset` without mutating `held.offset_k` and asserts `0.0`. Probed with nonzero `offset_k=0.06`, a 5-minute gap correctly preserves `0.06`. Mutate `held.offset_k` and assert persistence in `tests/features_actuation.py`.
Carry: R12-SEAM-actuation-feedback (item dr-p2-r3-5)
- **`const.py` citation (`design.md:56,72`):** `def topology_layout_valid` starts at `const.py:461` and ends at `492`, not `482-492`.
Carry: dismissed: prose start-line offset only (item dr-p2-r3-6)
- **`archscore` delta (`design.md:20`):** full-archive measurement on `aa618b5ad146` -> `+ spike.patch` gives `Architecture score: dS +0.0000 NULL` (admissible, zero rises; down from r2's `+0.0006 IMPROVES` after threading `rec`/`cfg`).
Carry: dismissed: admissible NULL score, dS >= 0 (item dr-p2-r3-7)
- **Roll-up and inbox carries:** `#4747` remains open (`#4405` open, `#4654` closed by this part). The three non-`note_stop` carries from `6006c868a80a` remain outside `spike.patch`.
Carry: #4747

## Checked and confirmed

- **Byte-identity and patch applicability (`aa618b5ad146`):** `arbiter_record.py` (`8943b1a52c`), `duty_switch.py` (`aa7c89ebb9`), `pump_arbiter.py` (`b7c4072183`), and `duty_legs.py` (`6045d9b900`) are byte-identical between `cc12b094e7bc` and `aa618b5ad146`. `git apply --check spike.patch` passes cleanly on `aa618b5ad146`. Zero production code exists in the design branch (only `design.md`, `results.txt`, `spike.patch`, and `dev/audit/harnesses/{m4_*,m5_level,m6_feedback_checks,m6_solver}.py`). `arbiter_record.py` leaves `held_at` and `interval_from` untouched.
- **Ceiling clamp (r2 Point 1 fixed):** `m6_feedback_checks.py` passes `point1_ceiling_outer_clamp`, `point1_ceiling_outer_clamp_offset_and_step`, and `point1_m5_bound_matches`. Additional probes on `aa618b5ad146` + `spike.patch`: `water=47, heat_c=45, high_limit=50 -> out=45.0, w_c=45.0`; `water=47, high_limit=44.2, step=0.5 -> out=44.0, w_c=44.2`; `offset_k=1.0, water=44.5, high_limit=44.0 -> out=44.0, w_c=44.0, bounds=(45.2, 44.0)`.
- **`#4654` `rec`/`EntryConfig` threading (r2 Point 2 fixed):** `m6_feedback_checks.py` passes `point2_default_10min_collapse` (`2.0` not `3.5`), `point2_collapsed_latch` (`2.0` vs `3.0`), `point2_split_latch` (`2.4` vs `2.0`), and `served_split_kw_invariants` (`3.5`/`3.5`/`3.5`/`0.0`, closed `2.0`). All callers of `_step_kw`, `_level_kw`, `_flow_target`, `_space_target`, `_map_inputs`, `_feedback_on`, `_feedback`, `_feedback_bounds`, `served_kw`, `_note_pass`, `_pass_record`, and `heating_level_kw` match `aa618b5ad146` (`coordinator.py:4430-4453,9394,9436,9476`).
- **Hold expiry and `pass_origin`:** `m6_feedback_checks.py` passes `pass_origin_and_gap_reset` and `learn_offset_hold_expiry` (`min1=0.06`, `min5=0.3`, `min6=min15=min29=0.3`, `ask_k=None`).
- **`m5_level.py` parity (`aa618b5ad146` + `spike.patch` vs `m5_level.LAWS["bound"]`, `plant=floor`, `unit=flow`, `phase=0`):** `9303-0` `30.236000 (16)` vs `30.236000 (16)` `diff=+0.000000`; `9304-6` `30.653000 (62)` vs `30.653000 (62)` `diff=+0.000000`; `9303-11` `10.601000 (20)` vs `10.601000 (20)` `diff=+0.000000`.
- **Full-archive `archscore` (`aa618b5ad146` `custom_components`, `tests`, `tools`, `dev` -> `+ spike.patch`):** `Architecture score: dS +0.0000 NULL`.
- **`m6_solver.py` smoke test:** `floor/winter_moderate`, `flow`, `cycle=120`, `settle=0`, `hours=1`, `phase=0`, `jobs=1` exited 0 (`wall=17.0s`), zero `os.fork()` deprecation warnings, printed `VACUOUS` with `qual=0/0:0/0`, `psteps=0/0`, `gstarts=0/0`.
- **Cited files, sibling designs, and privacy:** `tests/features_actuation.py` exists; `tests/features.py:66282,80192,95950`, `docs/configuration.md:722,902`, `strings.json:901,915`, `translations/{da,de,en,fi,nb,sv}.json`, and `tests/mutation_ledger/` `_sampled*` entries verified on `aa618b5ad146`; `m2_priced_bothstep.py` confirmed absent. No overlap with `_feedback`, `arbiter_record.feedback`/`offset_k`, `heating_level_kw`, or `served_kw` across 9 open sibling `design/*` refs (`r12-seam-actuation-release-r2`, `r12-owner-slow-device-fallback`, `r12-owner-circulation-planning`, `r12-owner-combi-layered`, `r12-seam-cycle-lifecycle`, `r12-seam-inputs-freshness-r3`, `r12-move-m6-solve-frame`, `r12-move-m8-learner-state`, `r12-one-engine`). `ref_privacy.py --check` at `88e598b86f95`: `0 refused`. (`policy_lint.mjs` timed out in this shell and was not completed; no policy files changed. `brief_lint.mjs` checks JSON carry files, none changed here.)

Token count: not reported by this seat's harness.
