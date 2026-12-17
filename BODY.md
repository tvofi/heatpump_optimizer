<!-- `pr-contract` requires every heading below; each but the licence is content
or an explicit `n/a: <reason>`. Run `tools/pr/prepr.sh <this body>` first. -->

Room heat sources, part 2: the masonry heater's surface coefficient and decay time are learned while their options are empty. Requested by joonas141 in #4244; thank you, joonas141, for the masonry-heater report this whole seam answers. Roster group R11-OUTSIDE-WOOD-MASONRY-HEATER-P2, design `design/r11-outside-wood-masonry-heater` at ce705debc4810074e69e3d4c8bb2dd995101f25a, section 3 D3b and section 8 (verdict 4c09497f04, approve).

Closes #4244

Stacked start (owner order 2026-12-17T06:15Z): built on the predecessor, PR #4301 at 01d0862e04da5db345060e42a50d5a7deb346dfa, merged into origin/main 173db73555 at 5899cbc411. Every diff and figure below is measured against 5899cbc411. Files the predecessor PR owns that this diff changes, each because the design's D3b lands there: `custom_components/heatpump_optimizer/room_source.py`, `custom_components/heatpump_optimizer/coordinator.py` (one line), `custom_components/heatpump_optimizer/store.py`, `docs/configuration.md`, `tests/structure_budgets.json`, `tests/closures.json`, and two of its ledger pins and one triage under `tests/mutation_ledger/` (deleted: their lines are rewritten here, and `ci_predict.py` read each as a stale pin). The new checks are in `tests/features_inputs.py`, the span's seam home; `tests/entities.py` registers the three new `room_source` functions in the confounded-learner census (`fold_coefficient` and `_fold_tau` guarded, `learned_spec` read-only).

What it does:
- **Coefficient** (`room_source.fold_coefficient`, called after `fold_house_heat_loss` on the house learner's accepted dark residual). The source heat the residual implies, `residual * capacity / dt + k * excess`, is regressed on the slot's mean surface excess over a running window of `COEFF_WINDOW_SAMPLES` intervals. The slope is k and the intercept absorbs the house loss's error. It folds only while exactly one slot releases, and only where the residual's zone sees the source.
- **Why a regression and not a per-sample Newton step.** A per-sample step `k += a * y / x` was tried first. Both learners took the same residual, low-excess intervals carried mostly the house error, and from x0.5 the coefficient fell to 0.0065 while the scale fell to 0.72 (scratch run, superseded by the regression; not reproduced in the tree).
- **Only a surface-only slot learns k.** With a flag, the core lead (`firing_kwh * elapsed / burn - k * rise * tau`) fixes the release after a firing whatever k is, so the residual carries no k signal. The harness's forced arm measures this: k forced to learn on a flag slot ends at 0.0501 from 0.04 and at 0.0644 from 0.16, against a true 0.08. So a flag slot keeps the entered or preset coefficient, which is the design's "or the coefficient stays entered-only" for that input.
- **Tau** (`room_source._fold_tau`, inside `observe_cycle`) comes from the surface's log cooling slope over intervals that are flag-off at both ends. It needs a surface sensor, a flag and the option empty.
- **Store.** `room_source` gains `surface_coeff`, `coeff_samples`, `decay_hours` and `tau_samples` per slot. A slot that never learned writes part 1's keys byte for byte. An unknown slot that has learned writes zero charge and keeps its learned values. Restart decays stored heat on the learned tau.
- **D4 unchanged:** the saving baseline still excludes room-source heat.

## Head

19644267e6cd0125468edb84b7ed57bb80da664f, measured 2026-12-17 (UTC), base 5899cbc411 (origin/main 173db73555 merged with #4301's head 01d0862e04).

## Mutation proof

Killing check: `env PYTHONPATH=tests/hastub python3 tests/features_inputs.py` (`python3 tools/audit/seat/mutant_run.py --probe --diff 5899cbc411...HEAD --mutant '<site>' --cmd ...`). Each line below is the probe's own output:

```
PROOF custom_components/heatpump_optimizer/room_source.py:572 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/room_source.py:687 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/room_source.py:688 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:5774 CALL_DEL: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
```

The coordinator line is the call that folds the coefficient: deleted, the convergence check goes red (the coefficient stays at its misset start).

## Null control

- **No room source, or an entered coefficient and decay time:** in all 84 learned-off rows of the D12 census, every slot state equals the run with `_fold_tau` replaced by identity. `fold_coefficient` returns before folding when `coeff_learned` is False (`learned_spec` then returns the spec unchanged). The census check is "D12 matrix: 168 rows ... entered rows equal part 1".
- **Entered x0.5 coefficient (harness null arm):** the coefficient is never folded, and the house scale absorbs the release error (0.7887). The learned arm from the same start ends at scale 0.9998 and k 0.0800.
- **Zero evidence:** an unfired week folds no coefficient, and `learned_spec` returns the preset spec (check "zero evidence: ...").
- **Goldens:** `GOLDEN_MODE=drift python3 tests/golden.py` is green at the head. Both claim files are byte-identical to the base 5899cbc411 (prepr's claim-file step reads a change against origin/main, which is the predecessor's own claim): `git diff 5899cbc411 HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` prints nothing.

## Figures

- Convergence: `PYTHONPATH=tests/hastub:tests python3 -I dev/audit/harnesses/room_source_learned_coeff.py` prints house scale, k, k samples, tau and tau samples after 7 fixture days (true k 0.08, tau 10 h, scale 1.0). Results: k x0.5 → 0.9998 / 0.0800 / 642; k x2 → 1.0002 / 0.0800; k x0.5 with scale 1.25 → 1.0012 / 0.0801; k x2 with scale 0.8 → 0.9989 / 0.0799; tau x0.5 and x2 with a flag → 10.0001 h over 595 samples. Null arm (entered k x0.5): scale 0.7887, k unlearned. Forced flag arm: k 0.0501 and 0.0644, not 0.08.
- The residual's least-squares slope on the excess at the true k, same harness: surface-only -0.000001 kW/K over 642 intervals; surface plus flag -0.001991 kW/K.
- Both clamps, `tests/features_inputs.py` check "learned decay time converges ... from x0.5, x2 and both clamps": tau from 0.25 h and from 48 h ends within 0.05 h of 10 h. A coefficient started at the 2.0 kW/K clamp ends at 0.0907 after 7 days and 0.0799 after 14 (house scale 1.7768, then 0.9989). That was a scratch run of the harness's `run(14, {"room_source_a_flag_entity": None}, {"coeff_kw_per_k": 2.0})`: the house scale carries the error for about a week, and recovers.
- D12 census size: 168 rows = 7 kinds x 3 inputs x 2 furnace x 2 emitter layouts x learned on/off, check "D12 matrix: 168 rows ...". Its precondition, that every row read its inputs (no unknown slot), is asserted per row.
- Scoped gate: `python3 tests/closure.py select --diff 5899cbc411` printed `MODE: SCOPED -- 32 script(s) run, 10 scoped out`; each script named is green at the head ; `doc_claims.py`'s one red (a 40-word sentence) and `entities.py`'s census and stale-mark reds were repaired in this diff.
- `python3 tests/structure.py`: 3 rows +1 (see Raise justification), every other row flat.
- Architecture score: `python3 tools/audit/archscore/score.py --diff 5899cbc411` → `Architecture score: dS -0.0006 WORSENS (inadmissible: coord_footprint 2514->2515)`.

## D12 combination matrix

The part 1 rows re-run with the learned coefficient on and off (`tests/features_inputs.py`, section "room source part 2"):

| axis | rows | learned on | learned off (entered) |
|---|---|---|---|
| kind: masonry, stove, fireplace, other-stored | x input {surface, flag, both} | surface: learns k, not tau; both: learns tau, not k; flag: nothing | nothing learned; states equal part 1 |
| kind: air-to-air, electric-panel, other-instant | x input {power, flag, both} | nothing learned | nothing learned; states equal part 1 |
| wood furnace (`external_heat_entity`) configured / absent | every row | unchanged by the axis | unchanged by the axis |
| emitter layout `no_valve` / `slab_shunt` | every row | unchanged by the axis | unchanged by the axis |
| zone (two-zone, lower) | `fold_coefficient` unit check | no fold: the upper residual does not see a lower source | n/a |
| two releasing slots | `fold_coefficient` unit check | no fold: the heat has no single owner | n/a |

## Architecture score

- coord_footprint 2514 -> 2515: the coefficient folds on the house learner's accepted residual, which exists only inside `_async_learn_house_heat_loss`, so its call is one line there. Moving it out would route the residual through a side channel.

## Raise justification

`class_excess_loc`, `max_class_loc` and `module_excess_loc` each +1 (re-recorded in commit 99e332c1b3, with the reason in its message). The cause is the same one call line in `coordinator.py`.

Payments tried: an unused-local and assign-then-return sweep of coordinator.py (none found); moving the fold out of the house learner (refused, a side channel); joining lines (refused, formatting); the archscore rises the diff itself caused, paid (below).

- An AST sweep of `coordinator.py` for unused locals and assign-then-return pairs found none.
- Folding inside `fabric_learning`, or in `room_source.observe_cycle` on the next cycle, would carry the residual through a side channel: worse.
- Joining lines is formatting, not a payment.
- Literal clones (+2) and computed attribute access (+1) were paid in the diff itself: one `_clamp` helper, explicit carried fields, one count domain in `store.py`.

Architecture score: dS -0.0006 WORSENS (inadmissible: coord_footprint 2514->2515, explained under ## Architecture score)

The raise is approved under mandate 7761231887 (scope all), CLAUDE.md rule 2.

## Unpinned sites

Each site `python3 tools/pr/ci_predict.py` lists as ADDED UNPINNED at 7372a464b3 (room_source.py has not changed since):

- custom_components/heatpump_optimizer/room_source.py:69 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:70 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:71 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:72 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:74 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:75 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:76 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:78 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:280 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:282 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:283 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:284 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:418 CLAMP_DROP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:506 CLAMP_DROP*2: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:511 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:513 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:516 CLAMP_DROP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:516 CMP_BOUND*3: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:516 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:520 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:535 CMP_BOUND*2: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:535 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:537 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:542 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:542 CMP_BOUND*2: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:542 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:547 CLAMP_DROP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:550 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:550 CMP_BOUND*2: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:550 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:554 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:555 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:681 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:684 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:684 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:687 CLAMP_DROP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:688 CLAMP_DROP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:700 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:702 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:704 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:710 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:712 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:714 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_model.py's "room source part 2" checks.

## Red checks

- `tests / mutation`: `python3 tools/pr/ci_predict.py` predicts it red at this head. The 43 sites under ## Unpinned sites are mutation-autofix's to pin (ci-autofix.md), and the five stale room_source pins it also predicted were deleted here (a176351dfc, 3c72ef584c). The cheaper detector is `ci_predict.py` itself, which named every arm locally before the handoff at no added standing cost: none further to build.
- `tests / fast (3.14)`, through `tests/entities.py`: 2 of 3113 checks fail at this head, the freeze check ("tests/features.py keeps the freeze") and its copy null control. Both name the predecessor's span 'R11-OUTSIDE-WOOD-MASONRY-HEATER: room heat in the planner, the walks and the valve laws' in `tests/features_model.py`, whose home is `tests/features_surface.py`. The same 2 fail at the base 5899cbc411 (`PYTHONPATH=tests/hastub python3 tests/entities.py` at both: `2 of 3113 ENTITY CHECKS FAILED`), so this diff does not cause them. The predecessor PR #4301 owns the span. Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER
- `tests / coverage-ratchet`, `gate` and `tests / coverage` (cancelled): red on the predecessor's head 01d0862e04 (`gh api repos/tvofi/heatpump_optimizer/commits/01d0862e04da5db345060e42a50d5a7deb346dfa/check-runs`), which this branch merges, and on no main commit (173db73555 has no failed run). They come with the stacked start; this diff runs no step of either and changes neither's inputs beyond the files named above. The predecessor PR #4301 answers them, and this PR opens only after it merges. Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER
- No other red: every script `tests/closure.py select --diff 5899cbc411` names is green at the head.

## Forward-carry

- Curve tracker and sysid (design 5b, item room-term-in-curve-and-sysid): measured or dismissed, here dismissed. Lifting either freeze needs a room-heat regressor in that model's own fit (the curve tracker's flow-versus-target law, sysid's identification), which neither has. Without one, a warmed room teaches a curve too low for an unfired day: design 5b's reason, unchanged by this part, which adds no such term. `docs/configuration.md` now states that both stand down while a source releases, and why. Carry: dismissed: no room term in either model; adding one is a model change outside D3b's scope, and the freeze is the documented behaviour.

## Friction

- fixer.md-step5: cost: `python3 tests/mutation_table.py --pin-killed --base origin/main` (the coordinator's pre-handoff order) mutates every site of the stacked predecessor's diff too. It printed no pin in 70 minutes and was stopped; this diff's own sites are under ## Unpinned sites, for mutation-autofix. Carry: dismissed: a stacked start's base is origin/main by order, and the predecessor's sites are its own PR's.
- frugal-routing: cost: the session's routing guard counts reads of this seat's own result logs as discovery, so each log read went through a subagent. Carry: dismissed: an environment hook outside this repository.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
