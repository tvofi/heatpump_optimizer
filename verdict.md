Fix review: blocked c87d798fb67571703d9c75557e8a538f446b34f0 class-open: axis d12 unenumerated (e.g. two_zone_mode on x zone upper at slab_settlement_cap and the floor-demand walk; emitter floor slab_shunt fired-vs-removed slab estimate)

bus-nonce: 75f256ff868d4e9363a43da2eec22816

Round 1 (full review; no `--reviewed-head`). Head measured: `c87d798fb67571703d9c75557e8a538f446b34f0`, detached worktree, merge base `870a610b01`.

## Block

The owner order (tvofi 2026-12-04/05) and `fixer.md` step 17 require D12 matrix rows the change reaches to be tested. Here the matrix is the approved design's section 6 (`design/r11-outside-wood-masonry-heater` ce705debc4, approved at 4c09497f). Two of its rows that the change reaches have no test that drives their behaviour:

1. **Row "two_zone_mode off / on / auto x zone upper / lower / both", at the planner's slab and floor-demand sites.** The production two-zone rule is that only the lower-floor column of room heat relieves the slab. It is written at two added lines:
   - `optimizer.py:3600` in `slab_settlement_cap`: `_deduct_room_heat(q_raw, room_heat_kw, lower_only=True)`.
   - `optimizer.py:994` in the floor-demand walk: `room_step = float(rk[1]) if two_zone else float(rk[0] + rk[1])`.

   No check gives either site upper-placed heat on a two-zone install. Each mutant below survives every room-source driver at this head (`ev/mutants.txt`, `ev/mutants_round2.txt`). Each prints `ALL 775 FEATURE CHECKS (surface) PASSED`, `ALL 246 FEATURE CHECKS (MODEL SEAM) PASSED` and `ALL 141 FEATURE CHECKS (inputs) PASSED`:
   - m8: `lower_only=True` -> `lower_only=False`. Upper-floor heat then lowers the slab's settlement cap, which the docstring above it says the slab never feeds.
   - m7: `room_step = float(rk[1]) if two_zone else ...` -> `room_step = float(rk[0] + rk[1])`.

   The mutation table draws no mutant on these lines, because neither carries a ledger anchor. So `ci_predict.py`'s `0 ADDED UNPINNED` and `vacuous_probe.py`'s PASS (both re-derived, see Evidence) do not cover them.
2. **Row "emitter floor (layout slab_shunt, valve_upper_direct_slab)".** The design's named test is: fired day vs release removed moves the slab estimate through `_propagated_slab` via `_replay_interval`, with the null arm byte-identical.
   - No room-source check names `slab_shunt` (0 hits in the room-source sections).
   - Of the 16 `_propagated_slab` lines in `tests/`, none is in a room-source check.
   - `valve_upper_direct_slab` is covered only at the valve law (`features_model.py:4971`, "a direct-slab valve's flow set drops with the room heat"), not at the slab estimate.

Repair owed: add value checks that drive both rows. Upper-only room heat on a two-zone install must leave `slab_settlement_cap` and the floor-demand walk where `None` leaves them, while lower-only heat lowers them; this kills m7 and m8. Add the design's fired-vs-removed slab-estimate check for `slab_shunt`, with its zero-release null arm. Give each check its mutant/clean rc pair in the body.

## Findings

- Residual: a hand mutant drops the 4 h cap on the observation step at `room_source.py:451`, `min(4.0, max(1e-3, ...))` -> `max(1e-3, ...)` (m4). It survives `features_inputs.py`, `features_model.py` and `features_surface.py`. The ledger's `observe_cycle CLAMP_DROP 323ab5b5` row records the generator's two drops (the whole call to `(4.0)`, and the inner `max` to `(1e-3)`), neither of which is this one. So the cap a long gap (e.g. a restart past 4 h) hits has no killing check. Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER
- Residual: the check named "active room source leaves external_heat_active False and never feeds wood_furnace_inferred; pump observe writes nothing" (`tests/features_model.py:4883`) asserts the wood/hot-water flags and that `room_sources` is in the payload, but reads no actuator write. Its "observe writes nothing" half pins nothing, and matrix row "compressor_modulation, pump_duty_mode, ... observe and off write nothing" has no other room-source check. `tests/features_plan.py`, which the design names for that row and for the combi/hot-water row, holds 0 room-source lines. Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER
- Residual: the design's section 7 places the freeze-row pins in `tests/features.py`, but they are in `tests/features_inputs.py:2517`, run on the stored "both" configuration only. Surface-only and flag-only stored slots, and the instant kinds, are not run through the 17-caller freeze table, and no freeze-row zero-release null arm was found. Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER

## Evidence

- Head: `ev/HEAD.txt`. The PR's live head (REST `pulls/4301`) is `c87d798fb67571703d9c75557e8a538f446b34f0`, the head measured.
- Merge: `git merge-tree --write-tree origin/main c87d798fb6` returns rc 0, `LEDGER-MERGE: resolved tests/closures.json` (`ev/merge_tree.txt`). Its merge base `870a610b01` is behind main `a4f1fc60c8`; no conflict.
- `VERSION`, `manifest.json` and `RELEASE_NOTES.md`: `git diff --stat 870a610b01...HEAD` prints nothing for them, so they are untouched.
- Claims: `tests/golden/claimed_drift.txt` claims `config_flow` only, which is float-free; `config_flow.json` is recorded as well as claimed. No plan or solver fixture moves. I did not run `env_drift.py --all` locally; I rely on CI `governance / env-matrix` success and ciproxy `VERDICT: PASS`.
- Structure: `tests/structure_budgets.json` moves only down (`class_excess_loc` 16583->16452, `max_class_loc` 7490->7471, `module_excess_loc` 21626->21539), so no raise is involved.
- Head drivers re-run clean: `features_inputs.py` `ALL 141 FEATURE CHECKS (inputs) PASSED`; `features_model.py` `ALL 246 FEATURE CHECKS (MODEL SEAM) PASSED`; the surface run inside each mutant pass printed `ALL 775 FEATURE CHECKS (surface) PASSED`. These match the body's figures at dcb65056ce.
- Vacuous probe (round note): `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (41 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`), which matches the body.
- Mutants (`ev/mut_driver.py`; each applied in place in the worktree, then the file restored):
  - Killed (rc 1):
    - m1, B1's 0.8 energy fraction;
    - m2, B2's 24 h truncation;
    - m3, the upper zone weight in `interval_kw` (by `features_surface.py` and `features_model.py`, not `features_inputs.py`);
    - m5, `persist_room_source`'s hourly throttle;
    - m6, the `room_source` freeze row;
    - m9, `_buffer_survival`'s deduction;
    - m10, the `room_source_unmodelled` row;
    - m11, `_fill_horizon`'s all-zero None.
  - Surviving (rc 0): m4, m7 and m8, as above.
- D12 matrix mapping: the 16 rows of design section 6 were checked against the head's room-source checks. Rows 6 (shared-entity refusal) and 7 (stale/stuck unknown) are fully tested; the rest partially. The two rows in Block are the ones where a reachable level has no driving check, confirmed by the surviving mutants and the 0-hit greps above.
- CI: classify at this head prints `WAIT ... pending: gate red: none` on every poll from 04:12 to 04:25 UTC (`ev/classify_poll.log`). ciproxy `ciproxy/4301-c87d798f`: `VERDICT: PASS` (`ev/ciproxy_RESULT.md`), which the brief takes as standing in for CI. The block rests on code and tests, not CI.
- Architecture score per body: `dS +0.8875 WORSENS (inadmissible: coord_footprint 2485->2512; params_over_10 6->8 ...)`. CI `arch-score / arch-score` reads success. I did not re-run the score.
