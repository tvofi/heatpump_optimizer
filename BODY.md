R11-SEAM-learners part 2 of 3: carries 5-9. Carries 6-9 port draw-map part B (archive/handoff/r10-draw-map-evidence-b 8c1508d9c1, its own diff cc335482ae..59cbdccb57) onto main: the power-response sweep armed only by its own button (owner ruling S1, flat price allowed), the ceiling row's source cell, the probe-only clock reader `DrawRange.probe_since` (r14), and the ceiling probe armed ahead of an unconverged fit where the pump's top is unlearned (S3, [CE] 2). Carry 5's measurement and its destination are under `## Forward-carry`.

Port conflicts resolved against main: the press is `arm_system_identification(sweep=...)`, synchronous and answering its refusal (D10-s1-02), so the sweep button reuses the system-identification button's press through a class flag instead of its own; `SystemIdentification.arm` keeps ADR-003's keyword-only `enabled` beside part B's `sweep`; the ceiling store's cells keep their whole-row refusal (`_DRAW_ROW`), the third cell included; `fold` keeps `ceiling_frozen` (D2-s3-09) around the sourced `observe_ceiling`; `_map_inputs` keeps main's high-limit top with part B's held sweep floor.

By carry:
- Carry 5: the m5_tankfall harness gains the `draw_then_charge` null arm; the measurement and its destination are under `## Forward-carry`.
- Carry 6: [CE] 2 built: `sysid.armable` arms the ceiling probe ahead of an unconverged fit where the store holds no learned top and the probe's clock allows, its armed result naming why (the part B block's [CE] 2 checks).
- Carry 7: owner rulings S1 and S3 built: the sweep arms on a flat price, its armed reason the upper cost bound (levels x 30 minutes x band top) and the metered energy in `last_sweep`; the probe-only clock reader is `DrawRange.probe_since` (r14), the learned-top lapse and the solve band keep `ceiling_since`.
- Carry 8: the routing invariant lives in `draw_range.fold` (`elif not sweep`), and its null mutant fails five checks (`## Mutation proof`).
- Carry 9: the r17 comparison is the `night` arm's `r17` row of `dev/audit/harnesses/draw_map_sweep.py` (`## Figures`).

## Head

`7603fdd5832269c508e1a128c99fdb75df0e6a7d` merges origin/main `da4b59e381` into this PR's previous head `745b7770`, resolved by hand as a union. `pump_arbiter.py`'s imports take `save_held` (main) and `KIND_SWEEP` (this branch); `tests/features_surface.py` keeps this branch's R10-DRAW-MAP-EVIDENCE part B block, then main's R11-SEAM-cycle-reporting block (no top-level name shared between them). The only resolution line outside a test file is that import. Local runs at the merge: `tests/features_surface.py` passed; scoped `prepr.sh` (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) rc=0.

`745b7770215d1149989cb8339257373d27c5d81e` merges the authored code head `6760506d0a1e9bb595a0e2af28179c7d9a0345b8` and then merges origin/main `4ef8f59891` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`70ae6343f908b9a9e1bab76ff6583ae2ea87b09a` merges the authored code head `bf926602c9dfe3162677cbd07bbea2ffb63d60dd` and then merges origin/main `908956ba3c` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`d78a39d574fbf361d8f68339b1d58e2d481497f1` merges the authored code head `50872da2eaffe94a8189975fd2b76085da624b08`.

`50872da2eaffe94a8189975fd2b76085da624b08` merges the pull request's head `9e040bd9ef` (`0b3ed12155` merged with origin/main `7a9d34db47`, so main alone comes in) into the authored code head `338656da88ac6c36c06715b456ed0a7b0fffa0be`. It is taken for the structure budget: main lowered `module_excess_loc` by one (21590 -> 21589) and `338656da88` by one (21976 -> 21975); git read the two -1 edits to the same line as one change, so the merge kept 21975 where `tests/structure.py` measures 21974. The merge re-records `module_excess_loc` 21975 -> 21974; no other row moved.

`338656da88ac6c36c06715b456ed0a7b0fffa0be` is the authored code head: it folds `pump_arbiter._served` back to one conditional expression (same evaluation order, same results), which pays the coordinator read `2cbaa6cc09`'s if-and-two-returns added (`coord_footprint` 2534 -> 2532 against `2cbaa6cc09`), and re-records `module_excess_loc` down by the line it removes (21976 -> 21975), and deletes the `_served` RETURN_DEL pin `416d90ef`, whose old text `ci_predict.py` reads STALE (`mutation-autofix` pins the line afresh). The `_experiment_duty` fold in `2cbaa6cc09` re-keys four `## Unpinned sites` lines to three: `pump_arbiter.py:1491 GUARD_OFF` and `1493 RETURN_DEL` are one `1491 RETURN_DEL`, and `1500` CMP_BOUND/RETURN_DEL are `1498`. The eleven `pump_arbiter.py` keys under `## Unpinned sites` are taken at `50872da2ea`, which holds origin/main `7a9d34db47`, where main's own `pump_arbiter.py` change moves each by one or two lines (`651` -> `652`, `1336`/`1352`/`1354`/`1367`/`1369`/`1376`/`1378` -> `1334`/`1350`/`1352`/`1365`/`1367`/`1374`/`1376`, `1491` -> `1490`, `1498` -> `1497`).

`996a3a2861bd3bcbfd4887f6e9904dfc7b6a31aa` merges the authored code head `2cbaa6cc09fe4d5b0e1d29bcca8724adef1c24cd`.

`04c0e8afeaa01ad0ebd58711510101b50d024a09` merges the authored code head `2cbaa6cc09fe4d5b0e1d29bcca8724adef1c24cd`.

`0b3ed121557e82610a57abe2d3979d6921d5b0e9` merges the authored code head `3ee203dceb7b97ed4ab887715f29a0cee1c12f58` and then merges origin/main `14c2dbc9fb` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`d45d09c27b45ab1b4b13052aa0f987156e4c8d84` merges origin/main `b34a7a2386` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

The `## Unpinned sites` line for `pump_arbiter.py:1351 GUARD_OFF` is moved by hand to `:1352`, the one line the re-key kept because the main merge shifted it by one with a changed neighbour; same site, same kind.

`9cf4016d2005e10f80e861bdee01ce4c24e557c9` merges origin/main `b34a7a2386` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`9cf4016d2005e10f80e861bdee01ce4c24e557c9` re-keys 11 `## Unpinned sites` line(s) the main merge moved from `d0533a3744de3e177f051a66a852e2ab63fb3827`, each to the line at this head with identical text and kind (`ci_predict.py --rekey-body`): custom_components/heatpump_optimizer/pump_arbiter.py:650 RETURN_DEL -> custom_components/heatpump_optimizer/pump_arbiter.py:651 RETURN_DEL; custom_components/heatpump_optimizer/pump_arbiter.py:1335 GUARD_OFF -> custom_components/heatpump_optimizer/pump_arbiter.py:1336 GUARD_OFF; custom_components/heatpump_optimizer/pump_arbiter.py:1353 RETURN_DEL -> custom_components/heatpump_optimizer/pump_arbiter.py:1354 RETURN_DEL; custom_components/heatpump_optimizer/pump_arbiter.py:1366 GUARD_OFF -> custom_components/heatpump_optimizer/pump_arbiter.py:1367 GUARD_OFF; custom_components/heatpump_optimizer/pump_arbiter.py:1368 GUARD_OFF -> custom_components/heatpump_optimizer/pump_arbiter.py:1369 GUARD_OFF; custom_components/heatpump_optimizer/pump_arbiter.py:1375 GUARD_OFF -> custom_components/heatpump_optimizer/pump_arbiter.py:1376 GUARD_OFF; custom_components/heatpump_optimizer/pump_arbiter.py:1377 RETURN_DEL -> custom_components/heatpump_optimizer/pump_arbiter.py:1378 RETURN_DEL; custom_components/heatpump_optimizer/pump_arbiter.py:1490 GUARD_OFF -> custom_components/heatpump_optimizer/pump_arbiter.py:1491 GUARD_OFF; custom_components/heatpump_optimizer/pump_arbiter.py:1492 RETURN_DEL -> custom_components/heatpump_optimizer/pump_arbiter.py:1493 RETURN_DEL; custom_components/heatpump_optimizer/pump_arbiter.py:1499 CMP_BOUND -> custom_components/heatpump_optimizer/pump_arbiter.py:1500 CMP_BOUND; custom_components/heatpump_optimizer/pump_arbiter.py:1499 RETURN_DEL -> custom_components/heatpump_optimizer/pump_arbiter.py:1500 RETURN_DEL.

`d0533a3744de3e177f051a66a852e2ab63fb3827` merges the authored code head `07824f7e5aa90247544e1a2fcb8b67b4c1f96e20` and then merges origin/main `258b090997` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`9bbf14b9b2fd68197516ca2f6521fb7a696bdb8c` merges the authored code head `07824f7e5aa90247544e1a2fcb8b67b4c1f96e20` and then merges origin/main `258b090997` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`875b230f42d8b24a11274cfa21a60363941bcaa8` merges the authored code head `07824f7e5aa90247544e1a2fcb8b67b4c1f96e20` and then merges origin/main `258b090997` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`07824f7e5aa90247544e1a2fcb8b67b4c1f96e20` is `73d8080dab` merged with origin/main `258b090997` (`cc1ad48cdc`, clean: main's side touches `presets.py`, `setpoint_check.py` and `thermal_model.py`, none of this PR's files; the budget file by the ledger merge driver, its result what `tests/structure.py` measures there), then `07824f7e5a`, which deletes `armable`'s four stale mutation pins (`## Unpinned sites`).

`73d8080dab488c8af84819f53e99307f950a9916` merges origin/main `dc6e593d50` (#3882's frost hold among it) and the PR's bot head `141827856b` (`ci: pin killed mutants`) into the fix head `d82cd877b8`, then re-records the structure budgets on the merged tree.

**Semantic resolution, `pump_arbiter.py` (merge `b791e8b748`), for the delta reviewer against both parents.** `ArbiterState` keeps this branch's `sweep_floor_c` beside main's `frost_holding` and `frost`. `desired` serves a frost hold at `_hold_floor_c` as main does; otherwise `_space_target` with both this branch's `sweep_floor_c` and main's `settle` record; the power-feedback loop is skipped under a frost hold, as on main. `_arbitrate` auto-merged with both `_hold_sweep` and main's frost calls. A frost hold during a sweep is served as the hold (the protective floor wins); the sweep's level is not written that pass. `tests/features_frozen_budgets.json` was resolved by `features_freeze.py --record` on the merged tree (main's 105810 + this PR's 1258 = 107068, and the part B span), and `tests/structure_budgets.json` by `structure.py --record` against main's budgets, the line-wise union discarded (`## Raise justification`).

`d82cd877b8e7a288c39e1203420b56c8ff71f257` answers the fix review at `9e745e558d1de6b0989523405a26c223fd41c10e` (verdict/3933 `348af139`, blocked: the probe-first arm starves the fit where the probe cannot learn the top). It is built on `c79ee998ca` (the freeze repair, described below): `4fbdd024a9` is the fix and its three checks, `b98094984a` raises the freeze manifest's `lines` by those checks alone (+61), and the last commit re-records the structure rows the fix moves. The delta reviewer's range is `git diff c79ee998ca d82cd877b8`; `c79ee998ca` against `9e745e558d` changes only `tests/features_frozen_budgets.json`.

**The fix.** `SystemIdentification.probe_missed` records that the last probe armed could not learn the top. Two sites set it. `_begin_bounded` sets it on its no-step abort ("no probe step of two cycles fits within the comfort bound"). `_may_start` sets it where the armed probe is refused by the flat-price rule (`PROBE_FLAT_REASON`) and the fit may arm (`_fit_waits`, the fit's convergence and clock test, split out of `armable` so both read one rule); there it aborts the armed probe with "a flat price has no cheap hour to probe in; the next press arms the fit". `armable` skips the probe-first branch while `probe_missed` is set, so that press arms the fit. A fit's arm clears it, so the press after the fit tries the probe first again. Where the fit cannot arm (converged, or its clock waits), nothing changes: the probe waits armed on a flat price as before (the part B null "the same flat night arms a probe that never starts" still passes, and the `_fit_waits` mutant below fails it). Like `probe_run` and `last_run`, the record lives in the process; a restart forgets it and tries the probe first once more.

Alternatives not taken. (1) Yield in place to the fit at step time, with no second press: `arm` prepares the fit's slab pair, gains prior and #942 identifiability gate only for a fit arm, so an in-place switch would run a fit the gate never admitted, or `arm` would run the fit's gate on every probe arm and hold its refusal: more class lines and a second arm path. (2) Infer the miss from the draw store with no state: the store records samples, not attempts, so this needs a stored attempt row and a store migration. (3) Expire an armed probe after a bound: still spends the nights up to the bound on a probe that cannot run, on a bound with no measurement behind it.

`9e745e558d1de6b0989523405a26c223fd41c10e` merges the authored code head `86b067aff91fffab57f027cc1f9537e4c9e08be8` and then merges origin/main `83cb59373f` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`86b067aff91fffab57f027cc1f9537e4c9e08be8` (`handoff/r11-repair-3933`) carries `744e6cb0e4` (pins `_sweep_level`'s level-index clamps), then `0ce87b3d62`, which merges origin/main `b0a4ae22de` (#3883, R11-OWNER-STEP-KICK). Then `9d6d41c2db` pays the merge's `pump_arbiter.py` lines back and drops main's stale `_space_target` pin, and `72d00505bf` records the structure gain.

**Semantic resolution, for the delta reviewer to check against both parents.** `pump_arbiter.py`: this branch's `sweep_floor_c` and main's `settle` record are both threaded through `_space_target` -> `_flow_target` -> `_map_inputs`. `_map_inputs` uses the held sweep floor while a sweep holds one. Otherwise it uses main's settle-aware floor `min(_floor_on_c(inp, c) for c in (live, anchor))`. `_floor_on_c` is the one floor formula. It also gives `_hold_sweep` the floor it holds and `sweep_band_k` its band, both on the live inlet with no settle. This is sound because a sweep is an experiment, and main's `_settle` already returns no record while an experiment commands the level (I6). `ArbiterState` keeps `sweep_floor_c` and gains main's `served`. `_arbitrate` runs both `_hold_sweep` and `_note_served`. The mutation ledger keeps main's `_settle.RETURN_DEL.b4b71bc2` pin.

`ci_predict.py --rekey-body --from 433dc17553` re-keyed 9 `Unpinned sites` lines to this head, and the 62 keys the repair head moved past re-keying are listed under that section with mutation-autofix as their disposition.

**Features freeze (repaired, delta for review: `git diff 9e745e558d c79ee998ca -- tests/features_frozen_budgets.json`):** `e4a95d4c88` lists the span 'R10-DRAW-MAP-EVIDENCE part B: the power-response sweep and the ceiling evidence' and raises `lines` by this branch's own growth only. That growth is +1197: `tests/features.py` goes from 105273 to 106470 three-dot against the merge base `83cb59373f` (`git diff --numstat`: 1210 added, 13 deleted). Main's own 578 lines over the old 104695 were excluded at that commit. #3946 re-records them. `c79ee998ca` merges `origin/main` `e041ac248e`, which carries #3946 (main's manifest 105273, 252 spans). The one conflict was `tests/features_frozen_budgets.json`. It was resolved by `features_freeze.py --record` on the merged tree: `lines` 105273 -> 106470 (main's + 1197) and the one span added. `git diff origin/main` shows only those two lines. No code line was resolved by hand. At `c79ee998ca`, `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`. The raise is answered under `## Raise justification`. The move to a seam script was measured and refused there. The orchestrator's ruling put a test into that move: `_map_inputs`'s two floor paths, the held sweep floor while a sweep holds one and main's settle anchor with no sweep. That test is not built at this head. It is in the `## Forward-carry` item with the move.

`433dc17553a00c58c9545faa6d26469b7bde2c23` is the handoff's code tip this body is applied against (body-only repair of #3933 at PR head `d70f2ef0fa`: the `## Raise justification` and `## Red checks` entries below; no code changed).

ad02493c1b76bcec94b3eca6b2d7ca155ab16ae3, merge base 7194ff84c09dd9d54a99f8208c906136981fd9dc (origin/main at measurement, 2026-11-27T00:57Z).

## Mutation proof

The fix-review delta: each mutant changes one predicate of `sysid.py` in place, then the part B block runs as below (prelude from `--emit-prelude` at the fix), then the file is restored. Unmutated: `ALL 74 FEATURES BLOCK PASSED`.
- `armable`'s `and not probe_missed` dropped: exit 1, 3 of 74 failed: `[CE] 2's precondition: a probe-first arm that cannot learn the top hands the next press to the fit ...`, `[CE] 2's precondition, the arm: a missed probe skips the probe-first arm only while the fit may arm ...`, `a press after the fit armed tries the probe first again ...`.
- `_begin_bounded`'s `experiment.probe_missed = True` deleted: exit 1, `[CE] 2's precondition: a probe-first arm that cannot learn the top ...`.
- `_may_start`'s flat-price yield predicate made `False and ...`: exit 1, the same check.
- `arm`'s clear `self.probe_missed and kind != KIND_FIT` turned to `self.probe_missed`: exit 1, `a press after the fit armed tries the probe first again ...`.
- `_may_start`'s `_fit_waits(...) is None` turned to `True` (a converged house's probe would yield too): exit 1, `null: the same flat night arms a probe that never starts (only the probe refuses a flat price)`.

The port's own proof:

Carry 8's null mutant, `draw_range.fold`'s sweep exclusion `elif not sweep:` turned to `else:` (a sweep interval reaches `DrawRange.observe`), run as `PYTHONPATH=tests/hastub python3 tools/audit/seat/features_block.py --prelude 'exec(open("<emitted prelude>").read())' "# --- R10-DRAW-MAP-EVIDENCE part B (design" 'R.section("Room history and the identifiability report")'` (prelude from `--emit-prelude` on the same block): exit 1, failing
- the routing invariant (draw_range.fold, the one place): a sweep's interval below the band top reaches no window, no idle reading and no ceiling row; at the band top it is a ceiling row marked sweep
- a sweep's band-top interval is ceiling evidence only by the probe's own rule
- the flag is the interval's: the fold reads and clears it, so the first plan interval after a sweep reaches the window again
- where the night's draws went: the band-top level is the one ceiling row, marked sweep, and the probe's clock is unmoved
- null: the window after the sweep night holds only its plan intervals

Restored: the block passes, 71 checks at `9e745e558d` and 74 at this head, the three added being the fix review's (`ALL 71 FEATURES BLOCK PASSED`; the 71st is `744e6cb0e4`'s `_sweep_level` clamp pin, added after the first count). The remaining added lines are drawn by `prepr.sh`'s mutant step (`MUTANT_CMD` the same block call); its survivors are listed under `## Unpinned sites` where any remain.

## Null control

The fix review's two configurations, with the reviewer's own harnesses (`ev/flat_starve.py`, `ev/abort_starve.py` on verdict/3933 `348af139`, each run as `PYTHONPATH=<tree>/custom_components:<tree>/tests/hastub python3 -P <harness>`):
- merge base `83cb5937`: `flat: kind=fit`, which settles, steps and relaxes; night 0 of the light house arms the fit.
- reviewed head `9e745e55` (the verdict's `ev/flat_starve.out`, `ev/abort_starve.out`): `flat: kind=ceiling_probe`, `armed` on all ten cycles; every night of the light house `ceiling_probe aborted`, no fit armed.
- with the fix: `flat: kind=ceiling_probe`, `aborted` from the first night cycle with "a flat price has no cheap hour to probe in; the next press arms the fit"; light house night 0 `ceiling_probe aborted` ("no probe step of two cycles fits within the comfort bound"), night 1 `kind=fit phase=relax`, night 2 `armed=False kind=fit phase=done` (the fit still relaxing at the press, then its own outcome, as night 1 at the base).
- the null arm, a spread price on the heavy house, runs the probe itself at the reviewed head and with the fix (`spread: kind=ceiling_probe`, `done`, "ceiling probe ran 2.0 h at 4.00 kW"): only a probe that cannot learn the top yields.

The reviewer's flat harness presses once. The part B check `[CE] 2's precondition: a probe-first arm that cannot learn the top hands the next press to the fit ...` presses twice on each configuration and requires the second press to run the fit (the flat night reaches `relax`). It was written first and run at the reviewed head before the fix, where it fails: both configurations end `('ceiling_probe', 'armed' | 'aborted', ...)` on every press.

At the merge base the part B block cannot run (no `sweep_levels_kw`, `KIND_SWEEP`, `PowerResponseSweepButton`, `probe_since` or `SOURCE_SWEEP` exists). The window null is the block's own last check above: the window after a sweep night equals a window fed its four plan intervals alone. Carry 5's null is the harness arm `draw_then_charge` (a real 4 K draw, then the charge it triggers).

## Figures

- `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/rounds/round11/D2/s3/m5_tankfall.py`, at the base and the head: `booked_kwh_unplanned_max` equal at both ends (the full 4 K dip of the largest store, booked as a draw), `booked_kwh_long_max` and `booked_kwh_short_max` zero at both ends; at the head `booked_kwh_draw_then_charge_max` equals the unplanned figure and `unplanned_inputs_equal_draw_then_charge=True` (the rows the learner reads, per store, compared with `==`; the null that would have shown a difference is any row of the two traces differing).
- `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/draw_map_sweep.py`, its `night` arm: the r17 row (carry 9) prints the ceiling store's band-top sample beside the map row's steady-minute `drawn_mean_kw` for the same level, equal to float rounding (the store takes the interval's closing meter reading); the routing row prints the window's plan intervals against the plan-only night's and `sources=['sweep']` for the one ceiling row, `probe_since=None`.
- `PYTHONPATH=tests/hastub python3 tests/features.py`: every check passes at `9e745e558d`. With the fix, the part B block (`features_block.py`, as `## Mutation proof`) prints `ALL 74 FEATURES BLOCK PASSED`; the full script at this head is CI's (`tests / fast`).
- `python3 dev/audit/harnesses/features_freeze.py --check` at this head: `FEATURES FREEZE: HOLDS (0 refusal(s))`; at `c79ee998ca` plus the fix alone it refuses `lines` (106531 over 106470), which `b98094984a` raises.
- `python3 tools/audit/archscore/score.py --diff 9e745e558d` at the fix: `Architecture score: dS +0.0000 NULL`.
- `python3 tools/audit/archscore/score.py --diff 7a9d34db47 HEAD` at this head (three-dot: `7a9d34db47`, origin/main, is the merge base): Architecture score: dS +0.0006 IMPROVES (`coord_footprint` 2533 -> 2532).
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py` at this head: `ALL 101 FEATURE CHECKS (surface) PASSED`.
- At this head, `features_block.py` on the part B block and on the `R11-OWNER-FROST-HOLD` block (each to its next section): part B `ALL 74 FEATURES BLOCK PASSED`, frost hold `ALL 67 FEATURES BLOCK PASSED`.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D`, `MODE: SCOPED`; every script `scope.run` names was run at the head with `PYTHONPATH=tests/hastub` (the two `.mjs` under `node`) and exits 0. `tests/entities.py`'s `a*:`/`hb:` FAIL lines are its own negative arms and print alike at the merge base.
- `python3 tests/structure.py`: `module_excess_loc` re-recorded upward (see `## Raise justification`), then down by one at `338656da88` and by one more at `50872da2ea` (main's own -1); every other row at or under its budget; exits 0 at this head.
- `python3 tools/audit/archscore/score.py --diff origin/main`: see `## Architecture score`.

## Architecture score

Architecture score: dS +0.0006 IMPROVES (`coord_footprint` down by one: the experiment's override action is built in `sysid.override_action`, not inline in the coordinator).

## Raise justification

### The features.py freeze manifest

`tests/features_frozen_budgets.json`: `lines` +1197 against main (105273 -> 106470 at `c79ee998ca`, after #3946's re-record), which is this branch's three-dot growth of `tests/features.py` against `83cb59373f`. One span is listed: 'R10-DRAW-MAP-EVIDENCE part B: the power-response sweep and the ceiling evidence'. Raised under mandate 6893738184 (scope all, in force until 2026-12-15). The reason is in commit `e4a95d4c88`'s message. Main's inherited 578 lines are not in it; #3946 re-recorded them.

Architecture score: dS +0.0006 IMPROVES (three-dot: `score.py --diff 83cb59373f HEAD` at `e4a95d4c88`, whose code `c79ee998ca` keeps; `coord_footprint 2533 -> 2532`; the manifest raise moves no code, so the score is the port's)

Payments tried: four, each measured and refused.
- Move part B to its `--seam` home: `features_freeze.py --seam tests/features.py` homes it to `surface`, but only by the unlisted-module default. The production modules it names are `boost`, `pump_arbiter` (actuation), `sysid`, `thermal_model` (model), `draw_range` (dhw), and `button`, `entry_config`, `store`, which the module table does not list and so counts as `surface`. A `tests/features_surface.py` would be the wrong seam, the defect `P-R11-FREEZE-UNLISTED-MODULES` records for #3907, and correcting it later costs a frozen `seam_pins` raise. Refused.
- Move part B to any seam script: `case_select.static_needs` at this head gives the span 33 earlier spans in its closure (features.py lines 103271-104445 for the span itself). Seven of them bind fixtures it reads: the ceiling-probe plant (`_CP_*`, `_cp_*`, `_CpEntry`), the draw-map part A rows (`_MR_*`, `_mr_*`), the residue-pins plant (`_FbCoord`, `_fb_*` including `_fb_pa`), the pump-duty arbiter (`_PA_AUTO`, `_PaNS`, `_pa_entry`), the R8-P3 coordinator (`_SwCoord`, `_SwEntry`, `_sw_*`) and `FakeHass`. A move copies those fixtures into the new script, a second copy of each, which is worse code. The script would also add 2 to each of `script_runs_per_push` and `script_runs_full_case_pr` in `tests/ci_budgets.json`, itself a budget raise, and need a closure recorded on Linux (`gate-scoping.md`), which this Darwin seat must not derive. Refused.
- Move part B's own helpers (`_sw_cfg`, `_sw_run`, `_SwCoord`, `_SwPump`, `_sw_fold` and the rest) to `tests/harness.py`: they read the `_cp_`/`_mr_`/`_fb_` fixtures above, so they cannot move without those. Also, every test script imports `harness.py`, so touching it widens every closure. Refused.
- Net the growth out elsewhere in `tests/features.py`: that means deleting working checks, which `CLAUDE.md` rule 2 forbids. Refused.

The payment that would make the move sound is the shared test-plant extraction, which needs a design: see `## Forward-carry`.

### The fix review's delta

Raised by its own growth only, under mandate 6893738184 (scope all, in force until 2026-12-15); each reason is in its re-record commit's message.
- `tests/structure_budgets.json`: `class_excess_loc` +4 (`SystemIdentification`: the `probe_missed` attribute, its clause in the attribute comment, `arm`'s call passing it, and the clear) and `module_excess_loc` +23 (`sysid.py`), by `python3 tests/structure.py --record --allow-regression=...`.
- `tests/features_frozen_budgets.json`: `lines` +61 (106470 -> 106531), the three checks, by `features_freeze.py --record` in `b98094984a`; no span id moves. At the merge with origin/main `dc6e593d50` the manifest is 107068 = main's 105810 + this PR's 1258 (1197 part B + 61), plus the part B span.
- At the merge, `tests/structure_budgets.json` against main's: `module_excess_loc` 21607 -> 21993 (+386: the port's +363 and the fix's +23); `class_excess_loc` 17188 -> 17172 and `max_class_loc` 7754 -> 7740 are gains, recorded down. At this head, against the merge base `7a9d34db47`'s budgets: `module_excess_loc` 21589 -> 21974 (+385: the same own growth of +386, less the line `338656da88`'s fold removes), `class_excess_loc` 17187 -> 17171, `max_class_loc` 7754 -> 7740; `python3 tests/structure.py` exits 0.

Architecture score: dS +0.0000 NULL (the delta, `score.py --diff 9e745e558d` at the fix); the whole PR at this head, three-dot `score.py --diff 7a9d34db47 HEAD` (the merge base with origin/main): Architecture score: dS +0.0006 IMPROVES (`coord_footprint` 2533 -> 2532).

Payments tried for the delta:
- taken: the fit's convergence and clock test moved out of `armable` into `_fit_waits`, which `_may_start`'s yield reads too, so the rule is stated once; the docstring and comment cut to the rule; the attribute's description folded into the existing attribute comment; `arm`'s call kept to two lines.
- not taken: the in-place yield and the store-inferred miss (`## Head`, alternatives 1 and 2) each cost more lines in the class or the store than the record.
- not taken: the three checks in a seam script, for the reasons the part B move is refused above; they read `_sw_cfg`, `_SW_FLAT`, `_SW_HEAVY` and `_mr_dr` and move with part B.
- no dead code in `armable`, `_may_start`, `_begin_bounded` or `arm` was found to delete.

### The port

`module_excess_loc` rises by the lines part B adds to `sysid.py` and `pump_arbiter.py`, both past `MODULE_LOC_LIMIT` at the base; `draw_range.py`, under it, costs nothing. Raised under mandate 6893738184 (scope all, in force until 2026-12-15); the reason is in the re-record commit's message.

Architecture score: dS +0.0006 IMPROVES (the port with the raise, `score.py --diff origin/main`).

Payments tried: three, one measured and reverted; each below.
- the sweep's levels, constants and arm refusal moved to a new pure module beside `sysid.py`: dS +0.0006, unchanged from the port, 40 of the lines paid, and `unloaded_package_imports` rose by one; reverted. The rest of the sweep (`sweep_level_count`, `_begin_bounded`, `_sweep_level`, `sweep_hold_reason`, `_may_start`) reads the experiment's phase, comfort predictor and `_finish`, so moving it reads `sysid` privates across a module boundary: a mechanical split, refused by `fixer.md` step 17.
- `pump_arbiter.py`'s additions (the held sweep floor, the experiment's duty, `sweep_band_k`) are the actuator write's own: the write's module owns them.
- no dead code in either module's touched spans was found to delete; the port itself shares `_whole_bound` between the probe and the sweep and folds the night-window and price tests of `conditions_met` into `_hour_price_refusal`, which the sweep's level boundary also reads.

## Red checks

- Merge resolution, a semantic conflict: #3859's minimum mode legs (`duty_switch._kept_leg`) kept the heating leg on every pass of a power-response sweep on a tank below its start temperature. The plan keeps hot water for 0 minutes, under the 10-minute default `mode_leg_dhw_min_minutes`, so the sweep's hot-water stand-down (`pump_arbiter._experiment_duty` returns "dhw") never reached the pump, and "a sweep night on a tank below its start temperature serves hot water on every pass" went red, as it already did at d45d09c27b. The orchestrator ruled, under mandate 6893738184 and flagged to the owner, to exempt the stand-down at `_share`'s existing exemption site, as a boost, a block and a disinfection hold are. The new check in tests/features_surface.py: a sweep pass on a below-start tank serves hot water at once, past a 10-minute minimum and 0 plan-kept minutes, and a plan pass on the same tank, leg and plan keeps the heating leg (the null control). Reverting the exemption reddens both checks. The power-response sweep span moved from tests/features.py (at its frozen 105814 lines; `features_freeze.py --check` HOLDS) to tests/features_surface.py.

- `budget-raise-gate / budget-raise-gate` (job 141061737998, head `d70f2ef0fa`): `REFUSED: tvofi's approval is on 2e97faf4c1d2, not this head d70f2ef0fa38: an approval covers only the commit it was given on`, for the `module_excess_loc` raise in `tests/structure_budgets.json`. At this head the gate also reads the fix review's raises (`class_excess_loc`, `module_excess_loc`, and the manifest's `lines` +61), each under `## Raise justification`. Red by construction while the `module_excess_loc` raise in `tests/structure_budgets.json` awaits an approving review that cites mandate 6893738184 (`## Raise justification`). No cheaper detector: the gate is the deliberate refusal of an unreviewed raise, and `tests/structure.py` already printed it locally before the re-record.
- `tests / mutation` (job 141061737926, head `d70f2ef0fa`): `MUTATION TABLE REFUSED -- 1504 unpinned site(s) against 1392 at the ratchet base a59a1b0d9a, 118 of them added by this diff`. Red by construction on the 114 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.
- `tests / fast (3.14, 1/4)` (job 141155348613, head `9e745e558d`): `5 of 2802 ENTITY CHECKS FAILED`. All five are freeze checks: the unlisted part B span, and 106470 lines over the 104695 freeze. It is repaired at `c79ee998ca`, where the span is listed, this branch's own +1197 is raised (`## Raise justification`) and main's 578 came in with #3946. `features_freeze.py --check` there prints `FEATURES FREEZE: HOLDS (0 refusal(s))`. Cheaper detector: `python3 dev/audit/harnesses/features_freeze.py --check`, which runs in seconds and predicted it before the push.
- `gate` (job 141062182708) and `tests / nightly-status` (job 141061737898): consequences, not causes. `gate` printed `FAIL run(s) [46171699689] at this head are still being judged; their gate decides`, and `nightly-status` printed `NIGHTLY FAILED: mutation-ledger (1-4), mutation-nightly, nightly-ha (2025.2.0), nightly-ha (stable), slow failed last night`, which reads main's nightly runs and no code of this branch. No cheaper detector is owed; the nightly jobs' owner is the nightly lane.
- `tests / closures` and `tests / closures-autofix`: red on an ancestor commit of the branches this head merges, none at `d70f2ef0fa` in `gh pr checks`; `closures-autofix` replaces the committed closures with CI's Linux recording, as `ci-autofix.md` names. Cheaper detector: `ci_predict.py` in `prepr.sh`, which predicts closures reds before the handoff.
- `governance / instrument-self-tests`: red on `cfae1f3aa3`, an ancestor commit, none at `d70f2ef0fa`; the cause is outside this group (the tooling freeze), the same class `check_scopes.py` names for the unit cap.
- local `tools/pr/prepr.sh` `self-test` (`PREPR_SKIP_CLOSURES=1`, at `73d8080dab`; this head `07824f7e5a` changes no file under `tools/`): 572 passed, 4 failed, on three rows: `an ancestry no commit of which carries any check run skips, never refuses`, that row's skip-line check, and `reds_arm refuses a body that leaves an ancestry red unanswered (P351)`. Not reachable by this diff: `git diff origin/main HEAD -- tools/` prints nothing, so the instrument and its self-test are main's own, byte for byte. CI's `governance / instrument-self-tests` grades those rows. This push ran `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, and CI is the authority.
- `codeql / Analyze (python)` (job 141249202410, head `141827856b`, 06:09Z to 07:39Z): its only annotation is `The hosted runner lost communication with the server. Anything in your workflow that terminates the runner process, starves it for CPU/Memory, or blocks its network access can cause this error.`, and its log blob is gone (HTTP 404 BlobNotFound). The runner was lost during analysis. That is not a finding against this code, and the job reruns at the new head. No cheaper detector exists: a runner losing contact is a property of the hosted infrastructure, not of anything a local step could check, and CodeQL on this PR's code is graded by the rerun.

- `tests / fast (3.14, 3/4)` (job 141476590545, head `0b3ed12155`): `tests/features.py` aborted at line 94493 (`_rp2_share`, R10-PROD-RESIDUE-PINS) with `AttributeError: 'types.SimpleNamespace' object has no attribute 'state'` from `pump_arbiter._sweep_tank_cold`, which this branch's `_share` change reached with an input that carries no `state`. The cause is this branch's own code, not main's. It is repaired at `2cbaa6cc09` (`the sweep stand-down is kept in _served, so _share reads no experiment input`), the code tip of this handoff. Cheaper detector: running `python3 tests/features.py` to its end locally, which `prepr.sh`'s code steps run; the push that carried `0b3ed12155` ran with `PREPR_SKIP_CODE=1`, so the detector was skipped, and CI was the authority.
- `tests / coverage-ratchet` (job 141490207924, head `0b3ed12155`): `COVERAGE RATCHET BREACHED`, `6 module(s) below the 95.0 % per-module floor: room_history.py 65.94 %, rooms.py 74.29 %, room_record.py 78.26 %, duty_legs.py 88.82 %, slab_seed.py 89.66 %, comfort_floor.py 90.00 %`. This diff changes none of those six files, and main's `coverage-ratchet` is green. The cause is the `tests / fast (3.14, 3/4)` abort above: `tests/features.py` stopped at line 94493 of 105814, and 134 of its references to those modules sit after that line (3 before it), so the coverage artifact lacks the span that covers them. A consequence, not a cause; it reruns at the repaired head. Cheaper detector: none owed beyond the features run named above; the ratchet reads only the merged coverage of a complete suite, and no local step computes that before the push.
- `tests / fast (3.14, 2/4)` (job 141476590578, head `0b3ed12155`): `1 of 2822 ENTITY CHECKS FAILED` in `tests/entities.py`. It is main's known red: main's own run of this job (141506904252, `1 of 2821 ENTITY CHECKS FAILED`) prints the same 48 distinct `FAIL` lines apart from counts that differ by the added entities (`a3:roster` 84 against 83) and timing readings in `hb:positive_control`. Inherited from main, not caused by this diff; the main-side lane owns it. No cheaper detector is owed here.
- `tests / mutation-autofix` (job 141553433687, head `0b3ed12155`): `mutation-autofix: skip-measure-failed -- THE REPAIR DID NOT HAPPEN`, with `AUTOFIX_SURVIVORS` empty. It is downstream of `tests / mutation`, whose measurement ran while `tests/features.py` was aborted (the 3/4 abort above), so no site could be pinned. The repair is rerun at the repaired head; the sites stay listed under `## Unpinned sites`. Cheaper detector: `ci_predict.py --base origin/main --only mutation`, which produced that list.

## Unpinned sites

Each is a `custom_components/` site the diff adds against origin/main `7a9d34db47`, in `mutation-autofix`'s lane: pinned by `mutation-autofix` after the push. The list is `ci_predict.py --base origin/main --only mutation` at this head (its `ADDED UNPINNED` lines, 95 sites); it replaces the earlier keys, which the merges with main and the fix moved. The fix's own predicates (`armable`'s `not probe_missed`, `_fit_waits`, `_may_start`'s yield, `_begin_bounded`'s mark, `arm`'s clear) are killed by the part B block (`## Mutation proof`). `armable`'s four pins whose lines moved into `_fit_waits` (CMP_BOUND/GUARD_OFF `14a0382a`, `9fa5c399`) were deleted by hand in `07824f7e5a`, as `ci_predict.py` directs.

- `custom_components/heatpump_optimizer/draw_range.py:300 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:308 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:331 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:342 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:352 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:366 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:370 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:370 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:378 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:382 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:1011 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:1063 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:1063 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:1065 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/draw_range.py:1070 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:652 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1334 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1350 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1352 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1365 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1367 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1374 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1376 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1490 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1497 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1497 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:121 CONST`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:124 CONST`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1339 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1342 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1342 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1345 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1378 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1382 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1385 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1389 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1397 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1397 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1400 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1400 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1402 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1408 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1410 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1410 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1428 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1430 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1441 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1441 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1474 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1479 CMP_BOUND*2`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1481 CMP_BOUND*2`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1486 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1488 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1498 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1501 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1501 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1503 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1503 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1518 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1518 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1520 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1520 CMP_BOUND*2`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1520 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1523 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1538 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1541 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1543 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1543 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1555 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1556 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1577 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1580 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1580 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1597 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1601 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1608 CLAMP_DROP`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1612 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1614 CMP_BOUND`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1637 CLAMP_DROP*2`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1638 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1638 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1641 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1643 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1648 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1697 CLAMP_DROP`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1816 BOOLOP`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1817 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1823 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1894 RETURN_DEL`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1986 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:1987 CLAMP_DROP`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:2121 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:2137 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:2144 GUARD_OFF`: mutation-autofix
- `custom_components/heatpump_optimizer/sysid.py:2834 GUARD_OFF`: mutation-autofix

## Forward-carry

- Part B's move out of `tests/features.py` (the features freeze, `## Raise justification`): the move needs the fixtures part B reads to come from an importable test module, so that no copy is made. These are the ceiling-probe `_CP_*`/`_cp_*`/`_CpEntry` plant, the draw-map `_MR_*`/`_mr_*` rows, the residue-pins `_FbCoord`/`_fb_*`, the pump-duty arbiter `_PA_AUTO`/`_PaNS`/`_pa_entry`, the R8-P3 `_SwCoord`/`_SwEntry`/`_sw_*` and `FakeHass`. `case_select.static_needs` at `e4a95d4c88` gives 33 spans in its closure. The pump-duty arbiter plant and `FakeHass` are already in that group's extraction scope. This item widens it by the `_cp_`, `_mr_`, `_fb_` and `_sw_` plants. The move also needs the unlisted modules `button`, `entry_config` and `store` assigned a seam first. The test the orchestrator's ruling put into the move goes with it: `_map_inputs`'s two floor paths, the held sweep floor while a sweep holds one and main's settle anchor with no sweep. Re-measure at the stage's own merge base. Carry: R11-ARBITER-PLANT
- Carry 5 (D2-s3-08's unflagged-charge arm): measured, not built. On the harness's 10-minute trace the learner's whole input (time, reading, plan flag) is identical for the pump's own unflagged charge with its start dip and for a real draw that triggers the charge (`unplanned_inputs_equal_draw_then_charge=True`, and both book the same energy), so no rule over `DhwProfileLearner`'s input books one and not the other: the triggering-draw rule the carry asks for needs an input the learner does not receive, the charge's delivered heat (the heat counter's span, `heat_energy`) set against the tank's net rise, or the pump's own hot-water flag. Precondition for the stage: a design revision choosing that input and what an install without it books; the harness's `draw_then_charge` arm is its null control, re-run at its own merge base. Routed to the group whose design models a hot-water charge as a run, which is where an unflagged charge's delivered heat would be read (#3769's stage). Carry: dismissed: held in roster R11-SEAM-learners at handoff/audit-r11-roster 9cc8a6f6 (carry_audit GROUP_TOK refuses mixed-case group tokens; proposal P-R11-CARRY-GROUPTOK-CASE)
- Carry 6's owner-data figure (`dev/audit/harnesses/draw_map_linearity.py --bundle`'s `experiment_cycles`, `ceiling_store_rows`) stays unmeasured: the owner's bundle is not in the tree. The mechanism it measured is closed here by [CE] 2's checks (an unconverged install with an unlearned top arms the probe first). Carry: dismissed: needs the owner's bundle, which no seat holds; the mechanism's checks are in the part B block

## Friction

none







