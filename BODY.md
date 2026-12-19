<!-- `pr-contract` requires every heading below; each but the licence is content
or an explicit `n/a: <reason>`. Run `tools/pr/prepr.sh <this body>` first. -->

Room heat sources, part 2: the masonry heater's surface coefficient and decay time are learned while their options are empty, and a configured room source has its place in the process view's plant. Requested by joonas141 in #4244; thank you, joonas141, for the masonry-heater report this whole seam answers. Roster group R11-OUTSIDE-WOOD-MASONRY-HEATER-P2, design `design/r11-outside-wood-masonry-heater` at ce705debc4810074e69e3d4c8bb2dd995101f25a, section 3 D3b and section 8 (verdict 4c09497f04, approve).

Closes #4244

Base: origin/main 88f91c73b8, which holds the predecessor #4301 as merged. This head merges it into the earlier stacked head 19644267e6 (cut on an earlier #4301 head). The merge resolved without a conflict: the repo's merge drivers folded `tests/closures.json` and `tests/structure_budgets.json`. Every diff and figure below is three-dot against 88f91c73b8.

What it does:
- **Coefficient** (`room_source.fold_coefficient`, called after `fold_house_heat_loss` on the house learner's accepted dark residual). The source heat the residual implies, `residual * capacity / dt + k * excess`, is regressed on the slot's mean surface excess over a running window of `COEFF_WINDOW_SAMPLES` intervals. The slope is k and the intercept absorbs the house loss's error. It folds only while exactly one slot releases, and only where the residual's zone sees the source.
- **Why a regression and not a per-sample Newton step.** A per-sample step `k += a * y / x` was tried first. Both learners took the same residual, low-excess intervals carried mostly the house error, and from x0.5 the coefficient fell to 0.0065 while the scale fell to 0.72 (scratch run, superseded by the regression; not reproduced in the tree).
- **Only a surface-only slot learns k.** With a flag, the core lead (`firing_kwh * elapsed / burn - k * rise * tau`) fixes the release after a firing whatever k is, so the residual carries no k signal. The harness's forced arm measures this (## Figures). So a flag slot keeps the entered or preset coefficient, which is the design's "or the coefficient stays entered-only" for that input.
- **Tau** (`room_source._fold_tau`, inside `observe_cycle`) comes from the surface's log cooling slope over intervals that are flag-off at both ends. It needs a surface sensor, a flag and the option empty.
- **Store.** `room_source` gains `surface_coeff`, `coeff_samples`, `decay_hours` and `tau_samples` per slot. A slot that never learned writes part 1's keys byte for byte. An unknown slot that has learned writes zero charge and keeps its learned values. Restart decays stored heat on the learned tau.
- **Plant** (roster carry 0, #4301 body item 7f22d122): `process_plant._add_hosted` drew `room_heat_source` only from `external_heat_enabled` without a wood tank, so a configured masonry heater had no place in the plant. `room_source.specs`, the one owner of an active slot, now places it, beside a wood tank too. A source heating only the lower floor is hosted at `lower_zone` while the plant draws that zone, else at `upper_zone`.
- **D4 unchanged:** the saving baseline still excludes room-source heat.

## Head

`148d90f96a1517cbbe5a7321d1d07bd64c0e4db3` is the repair of review block `probe/rev-4349-3550f2d7` (mutation-vacuous), cut from `5a0fe7e3878c032cd7d2303e776a7985feb8c1c1`. It adds checks only: `git diff --stat 5a0fe7e3878c032cd7d2303e776a7985feb8c1c1 148d90f96a1517cbbe5a7321d1d07bd64c0e4db3 -- custom_components/ www/` prints nothing, so no production line moved and the room-source behaviour, null control included, is the previous head's. The changes are three new checks in `tests/features_inputs.py` and `tests/features_surface.py`, plus the ledger pins under ## Unpinned sites.

`5a0fe7e3878c032cd7d2303e776a7985feb8c1c1` merges main `734967f` into the previous head: an automatic merge by the orchestrator, no resolution. The reviewed code is unchanged.

`53a80f2a5ce3a9d7865ab0fdc174f17a502bd015` merges main `bd62f09` into the previous head: an automatic merge by the orchestrator, no resolution. The reviewed code is unchanged.

`5643b2773563307d943179340af2d18a9e7787be` merges main `ac252be` into the previous head: an automatic merge by the orchestrator, no resolution. The reviewed code is unchanged.

`e5e85b5613378f09cd7c8127ab55fe9fe38a0bc5` is the orchestrator's recarry of main into the previous head. It is not a clean merge of the live head and main (parent 1 74a208ce is not the live pull-request head d0663f79), so prepr checked this head.

`e5e85b5613378f09cd7c8127ab55fe9fe38a0bc5` is the orchestrator's recarry of main into the previous head. It is not a clean merge of the live head and main (parent 1 74a208ce is not the live pull-request head d0663f79), so prepr checked this head.

`d0663f7957fed7c8e7cdfc8a7f96dcd4c751f84a` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4349.md`. The authored code head is `e02a18573725d2653f59f65c8bf9657457fa7b7b`.

e02a18573725d2653f59f65c8bf9657457fa7b7b, measured 2026-12-18T16:45:49Z against origin/main 88f91c73b8. Commits after 04d5c92121, where the scoped gate ran, change only a ledger pin, a test comment and `tests/closures.json` (## Red checks).

## Mutation proof

Each line is `python3 tools/audit/seat/mutant_run.py --probe --diff 88f91c73b8...HEAD --mutant '<site>' --cmd '<check>'`'s own output. The check is `env PYTHONPATH=tests/hastub python3 tests/features_inputs.py` for the learner sites and `env PYTHONPATH=tests/hastub python3 tests/features_surface.py` for the plant sites. The learner sites were probed at 27d863ea7b, whose room_source.py and coordinator.py the later commits leave untouched; the plant sites at 04d5c92121:

```
PROOF custom_components/heatpump_optimizer/coordinator.py:5792 CALL_DEL: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/room_source.py:572 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/room_source.py:687 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/room_source.py:688 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/process_plant.py:21 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/process_plant.py:192 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/process_plant.py:194 CALL_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/process_plant.py:191 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/process_plant.py:193 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
```

The coordinator line is the call that folds the coefficient: deleted, the convergence check goes red (the coefficient stays at its misset start). `process_plant.py:21` reverted drops the `room_source` import and `_add_hosted` raises; `:192` forced off leaves no room heat source on the kind-keyed cells.

**Repair of the review block (`probe/rev-4349-3550f2d7`).** The reviewer's driver `ev/mut.py` was run unchanged except for its worktree path (read from `MUT_WT`), once on a checkout of `5a0fe7e3878c032cd7d2303e776a7985feb8c1c1` and once on this head. Each mutant is applied in place, the named script runs, and the result is `KILLED` on rc != 0:

| mutant (site) | at 5a0fe7e3 | at this head | killing check (features_inputs / features_surface) |
|---|---|---|---|
| `room_source.py:551` coefficient CLAMP_DROP (`_clamp(...)` removed) | SURVIVED | KILLED (-0.024 against 0.005) | "a negative-slope window folds the coefficient to 0.005 kW/K, a steep one to 2.0, never past either bound" |
| `COEFF_RANGE_KW_PER_K = (-1e9, 2.0)` | SURVIVED | KILLED (-0.024) | same |
| `COEFF_RANGE_KW_PER_K = (0.005, 1e9)` | KILLED (store check only) | KILLED by the fold as well (3.076 against 2.0) | same, and the store round-trip check |
| `room_source.py:519` inner CLAMP_DROP (target unclamped) | SURVIVED | KILLED (14.4937 against 11.9) | "decay-time target clamped to 48 h on slow cooling and to 0.25 h on fast cooling; tau never leaves the range" |
| `TAU_RANGE_H = (0.25, 1e6)` | SURVIVED | KILLED (14.4937 against 11.9) | same |
| `TAU_RANGE_H = (1e-6, 48.0)` | SURVIVED | KILLED (9.50902 against 9.5125) | same |
| `process_plant.py:194` `all(spec.zone == "lower" ...)` -> `any(...)` | SURVIVED | KILLED (`b upper` reads `lower_zone`) | "#4244 part 2: two room-source slots, one lower and one upper, host the room heat source at the upper zone; both lower, the lower" |
| `room_source.py:519` outer CLAMP_DROP | SURVIVED | SURVIVED: equivalent, argued and measured under ## Unpinned sites | none |

The inputs: a coefficient window of 100 samples, excess mean 10 K, variance 25 K^2 (over `COEFF_MIN_EXCESS_SPREAD_K`), slope -2 and +60 kW/K, from 0.08. Decay steps of 15 min from 20 K excess to 19.95 K (target about 100 h) and to 5 K (target 0.18 h), from tau 10, 48 and 0.25 h. The expected values are literals (11.9 = 10 + 0.05 x (48 - 10); 9.5125 = 10 + 0.05 x (0.25 - 10)), so a mutated range constant cannot move the expectation with it. The plant cell is the two-tank cell with slot a lower, plus slot b (stove) upper or lower.

## Null control

- **No room source, or an entered coefficient and decay time:** in all 84 learned-off rows of the D12 census, every slot state equals the run with `_fold_tau` replaced by identity. `fold_coefficient` returns before folding when `coeff_learned` is False (`learned_spec` then returns the spec unchanged). The census check is "D12 matrix: 168 rows ... entered rows equal part 1".
- **Entered x0.5 coefficient (harness null arm):** the coefficient is never folded, and the house scale absorbs the release error (## Figures).
- **Zero evidence:** an unfired week folds no coefficient, and `learned_spec` returns the preset spec (check "zero evidence: ...").
- **Plant, installs with no room-source key:** `describe_setup(config)["plant"]` dumped at 27d863ea7b (before the plant change) and at 04d5c92121 over 182 cells (every `enumerate.py d12-installs` install plus layout x zones x wood x hot water, each bare and with pv, external room heat, cooling and hybrid), none of which sets a `room_source_*` key: `cmp` of the two dumps printed nothing and the command's `&& echo BYTE-IDENTICAL` printed `BYTE-IDENTICAL`. The dump script is a scratch probe, not in the tree; the in-tree census is the features_surface check named under ## Mutation proof, which reads `None` for the room source on the two-tank cell without a kind key.
- **Goldens:** `GOLDEN_MODE=drift python3 tests/golden.py` at 04d5c92121 printed `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`; `tests/card_drift.mjs` printed `card_drift: identical in all 50 states`. Both claim files are byte-identical to the base: `git diff 88f91c73b8...HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` prints nothing.

## Figures

- Convergence: `PYTHONPATH=tests/hastub:tests python3 -I dev/audit/harnesses/room_source_learned_coeff.py` prints house scale, k, k samples, tau and tau samples after 7 fixture days (true k 0.08, tau 10 h, scale 1.0). At 04d5c92121 (`log` columns: scale, k, k samples, tau, tau samples): k x0.5 → 0.9998 / 0.0800 / 642; k x2 → 1.0002 / 0.0800; k preset → 1.0000 / 0.0800; k x0.5 with scale 1.25 → 1.0012 / 0.0801; k x2 with scale 0.8 → 0.9989 / 0.0799; tau x0.5 and x2 with a flag → 10.0001 h over 595 samples. Null arm (entered k x0.5): scale 0.7887, k unlearned. Forced flag arm: k 0.0501 and 0.0644 against a true 0.08. The residual's least-squares slope on the excess at the true k: surface-only -0.000001 kW/K over 642 intervals, surface plus flag -0.001991 kW/K.
- Both clamps, `tests/features_inputs.py` check "learned decay time converges ... from x0.5, x2 and both clamps": tau from 0.25 h and from 48 h ends within 0.05 h of 10 h. A coefficient started at the 2.0 kW/K clamp ends at 0.0907 after 7 days and 0.0799 after 14 (house scale 1.7768, then 0.9989). That was a scratch run of the harness's `run(14, {"room_source_a_flag_entity": None}, {"coeff_kw_per_k": 2.0})` by the previous seat on this group: the house scale carries the error for about a week, and recovers.
- D12 census size: 168 rows = 7 kinds x 3 inputs x 2 furnace x 2 emitter layouts x learned on/off, check "D12 matrix: 168 rows ...". Its precondition, that every row read its inputs (no unknown slot), is asserted per row.
- Plant census: `tests/features_surface.py`'s process-view cells gain two hosted-part toggles, "masonry heater" and "masonry heater, lower zone", on both bases; every cell stays complete and distinct ("ALL 824 FEATURE CHECKS (surface) PASSED" at 04d5c92121).
- Scoped gate: `python3 tests/closure.py select --diff 88f91c73b8` printed `MODE: SCOPED -- 33 script(s) run, 10 scoped out`. Each named script ran at 04d5c92121 with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift`, plus `tests/layout.py`, `tests/env_drift.py --claims-only 88f91c73b8` and the harness. All exited 0 but `tests/doc_claims.py`, whose comment ratchet refused this diff's one comment sentence over 40 words. 566f777fd9 split it, and `doc_claims.py` then printed `ALL 475 checks PASSED`. `tests/stress.py` printed `ALL 123 STRESS CHECKS PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` at the head; against the base's budgets, 3 rows +1 (## Raise justification), every other row flat.
- Architecture score: `python3 tools/audit/archscore/score.py --diff 88f91c73b8` → `Architecture score: dS -0.0006 WORSENS (inadmissible: coord_footprint 2520->2521)`, the same before and after the plant commit.

- Repair, at 148d90f96a: `env PYTHONPATH=tests/hastub python3 tests/features_inputs.py` printed `ALL 157 FEATURE CHECKS (inputs) PASSED` (155 at 5a0fe7e3). `env PYTHONPATH=tests/hastub python3 tests/features_surface.py` printed `ALL 825 FEATURE CHECKS (surface) PASSED` (824). `tests/entities.py` printed `ALL 3228 ENTITY CHECKS PASSED`, and `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`. `tests/closure.py select --diff 5a0fe7e3` printed `MODE: SCOPED -- 4 script(s) run, 39 scoped out` (doc_claims, entities, features_inputs, features_surface). `tests/doc_claims.py` at 38a2fd7d05 printed `1 of 475 checks FAILED`, on the comment ratchet. At 148d90f96a, `comment_ratchet.gate("origin/main")` printed `long_units_base=2255 long_units_head=2255`, ok.
- Repair mutants: the reviewer's driver `probe/rev-4349-3550f2d7:ev/mut.py` (on the verdict ref, not in the tree), worktree path from `MUT_WT`, run on 8 named mutants. On a checkout of 5a0fe7e3 it printed 7 SURVIVED and 1 KILLED (the coefficient upper bound). On this head it printed 7 KILLED and 1 SURVIVED (the outer tau clamp). Table under ## Mutation proof.
- Round-note vacuous probe at 38a2fd7d05: `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)`. Scoped prepr at 148d90f96a (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`) returned rc=0, with `CI PREDICT: no closures, fast, governance or instrument red predicted against b284abb1ea4d`.

## D12 combination matrix

The part 1 rows re-run with the learned coefficient on and off (`tests/features_inputs.py`, section "room source part 2"), and the plant rows (`tests/features_surface.py`):

| axis | rows | learned on | learned off (entered) |
|---|---|---|---|
| kind: masonry, stove, fireplace, other-stored | x input {surface, flag, both} | surface: learns k, not tau; both: learns tau, not k; flag: nothing | nothing learned; states equal part 1 |
| kind: air-to-air, electric-panel, other-instant | x input {power, flag, both} | nothing learned | nothing learned; states equal part 1 |
| wood furnace (`external_heat_entity`) configured / absent | every row | unchanged by the axis | unchanged by the axis |
| emitter layout `no_valve` / `slab_shunt` | every row | unchanged by the axis | unchanged by the axis |
| zone (two-zone, lower) | `fold_coefficient` unit check | no fold: the upper residual does not see a lower source | n/a |
| two releasing slots | `fold_coefficient` unit check | no fold: the heat has no single owner | n/a |
| plant: room source kind set / unset x wood tank present / absent x source zone lower / both | the "#4244 part 2: a room source's kind key places the room heat source" check | set: `room_heat_source` at `upper_zone`, or at `lower_zone` when the source heats only the lower floor and the plant draws that zone; unset: as before (external heat without a wood tank only) | n/a |

Row added by the repair, zones axis: **two slots, one lower and one upper, plant drawing `lower_zone`**: hosted at `upper_zone` (both lower: `lower_zone`). Tested by the check named for `process_plant.py:194` under ## Mutation proof.

## Architecture score

- coord_footprint 2520 -> 2521: the coefficient folds on the house learner's accepted residual, which exists only inside `_async_learn_house_heat_loss`, so its call is one line there. Moving it out would route the residual through a side channel.

## Raise justification

`class_excess_loc`, `max_class_loc` and `module_excess_loc` each +1 against the base 88f91c73b8 (`git diff 88f91c73b8...HEAD -- tests/structure_budgets.json`: 16415 -> 16416, 7445 -> 7446, 21508 -> 21509; re-recorded in commit 99e332c1b3, with the reason in its message). The cause is the same one call line in `coordinator.py`.

Payments tried: an unused-local and assign-then-return sweep, a dead-method search, moving the fold out of the house learner, joining lines, and the archscore rises the diff itself caused (each below).

- An AST sweep of `coordinator.py` for unused locals and assign-then-return pairs found none (previous seat).
- A search for dead coordinator methods: every method of `HeatPumpOptimizerCoordinator` whose name occurs at most once across `custom_components/`, `www/` and the tracked Python outside the mutation ledger. It printed `[]`.
- Folding inside `fabric_learning`, or in `room_source.observe_cycle` on the next cycle, would carry the residual through a side channel: worse.
- Joining lines is formatting, not a payment.
- Literal clones (+2) and computed attribute access (+1) were paid in the diff itself: one `_clamp` helper, explicit carried fields, one count domain in `store.py`.

Architecture score: dS -0.0006 WORSENS (inadmissible: coord_footprint 2520->2521, explained under ## Architecture score)

The raise is approved under mandate 7761231887 (scope all), CLAUDE.md rule 2.

## Unpinned sites

Each site `python3 tools/pr/ci_predict.py` lists as ADDED UNPINNED at e02a185737:

- custom_components/heatpump_optimizer/process_plant.py:192 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_surface.py's "#4244 part 2: a room source's kind key places the room heat source" check, which `mutant_run.py --probe` showed killing it (## Mutation proof).
- custom_components/heatpump_optimizer/room_source.py:69 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:70 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:71 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:72 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:74 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:75 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:76 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:78 CONST: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:280 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:282 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:283 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:284 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:418 CLAMP_DROP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:506 CLAMP_DROP*2: killed by a value check, measured by hand at 148d90f96a: `return (bounds[1])` and `return min(bounds[1], (bounds[0]))` each turn tests/features_inputs.py red (4 of 157), on "a negative-slope window folds the coefficient to 0.005 kW/K, a steep one to 2.0, never past either bound" and "decay-time target clamped to 48 h on slow cooling and to 0.25 h on fast cooling; tau never leaves the range", the two convergence checks besides. mutation-autofix pins it.
- custom_components/heatpump_optimizer/room_source.py:511 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:513 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:516 CLAMP_DROP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:516 CMP_BOUND*3: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:516 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:520 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:535 CMP_BOUND*2: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:535 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:537 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:542 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:542 CMP_BOUND*2: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:542 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:547 CLAMP_DROP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:550 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:550 CMP_BOUND*2: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:550 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:554 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:555 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:681 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:684 BOOLOP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:684 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:687 CLAMP_DROP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:688 CLAMP_DROP: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:700 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:702 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:704 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:710 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:712 GUARD_OFF: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.
- custom_components/heatpump_optimizer/room_source.py:714 RETURN_DEL: pinned by mutation-autofix (its lane mutates custom_components/); the line's behaviour is driven by tests/features_inputs.py's "room source part 2" checks.

**Repair addition: `room_source.py:519` outer clamp (`tau = _clamp(tau + TAU_ALPHA * (... - tau), TAU_RANGE_H)` with the outer `_clamp` removed), equivalent, no ledger row possible.** `mutation_table.py --list CLAMP_DROP` draws no site on lines 519 or 551: those calls go through the bounding helper, whose own drawn site at line 506 is killed (above). So a `survivor_triage` row has no anchor to key the line-519 call on. The equivalence argument: `_fold_tau` starts from `learned_spec(spec, prev).decay_hours`, and that value is always within `TAU_RANGE_H` (0.25, 48.0), for three reasons:
- With no learned tau it is the kind's preset `tau_h`. A slot learns tau only while its decay option is empty, so an entered decay never folds. The stored presets read masonry 10.0, stove 1.5, fireplace 0.5, other-stored 4.0, all inside the range (`_PRESETS`, printed by the sweep below).
- A restored `decay_hours` outside the range is dropped by `_restore_learned`.
- A folded tau is the output of this line.

With the inner clamp in place, the update `(1 - TAU_ALPHA) * tau + TAU_ALPHA * target` is a convex combination of two in-range values, so it stays in range. Measured with a scratch sweep, which is not in the tree; the reviewer's driver is likewise evidence only. The grid is tau in {0.25, 0.3, 0.5, 1.5, 4, 10, 20, 47.9, 48} x excess pairs x0 > x1 >= 3 from {3, 3.01, 5, 10, 19.99, 20, 50, 200} x dt in {0.001, 0.25, 0.5, 4} h. It printed `grid 1008 in-range (tau, x0>x1>=3, dt) points: head != outer-drop at 0; outer-drop out of range at 0`. Null control, from an unreachable out-of-range start tau 100 h: `control tau0=100 h: 48.0 vs outer-drop 97.4`, so the comparison does read a difference where the clamp binds. The only route to a kill is an out-of-range `SlotState` built directly, which no production path builds. Deleting the clamp is a production change this repair leaves alone: the brief keeps the diff to tests and triage.

**Repair pin run.** `python3 tests/mutation_table.py --pin-killed --base origin/main` ran twice at this repair, and neither run wrote a pin. At 38a2fd7d05 it printed `MUTATION TABLE INCONCLUSIVE`: the baseline of `tests/doc_claims.py` was red on the comment ratchet. 148d90f96a fixes that comment. At 148d90f96a, under a 3300 s bound, it finished its driver baselines (env_drift 189 s, structure 44 s, features_surface 63 s, each with the NULL_COMMENT null control surviving) and was stopped at the bound (rc=124) before any of its 50 mutants ran. The seven reviewed mutants are killed by the checks named under ## Mutation proof, which mutation-autofix can pin.

## Red checks

- `tests / stress` (if red at this head; the sweep line "the sweep as a whole costs what it has always cost", 68.91x against a 68.54x budget at the ciproxy of 5a0fe7e3): environmental. The timed region (`tests/stress.py` `sweep_solve_ms`, `optimizer.optimize(...)` between the `time.process_time()` reads) imports neither `room_source` nor `process_plant`; the reviewer measured `room_source loaded: False process_plant loaded: False` after importing `heatpump_optimizer.optimizer`, `.presets` and `.thermal_model` (`probe/rev-4349-3550f2d7:ev/stress_reach.txt`). This repair changes tests only. Cheaper detector: none; a timing budget on a shared runner is read only where it is measured.

- `budget-raise-gate / budget-raise-gate`: red because this part raises `class_excess_loc`, `max_class_loc` and `module_excess_loc` by 1 each against its merge base 88f91c73b8 (`git diff 88f91c73b8...HEAD -- tests/structure_budgets.json`). The raise stands after the merge with #4301: the same coordinator call line causes it. Every payment tried is under ## Raise justification with its `Architecture score: dS` line. It merges under mandate 7761231887 (scope all), CLAUDE.md rule 2. Cheaper detector: `python3 tests/structure.py` and `git diff` of the budget file name the raise locally before the push at no added standing cost, so there is none further to build.
- `arch-score / arch-score`: `score.py --diff 88f91c73b8` reads `WORSENS (inadmissible: coord_footprint 2520->2521)`. The same one coordinator line, explained under ## Architecture score, raised under the mandate above. Cheaper detector: the same `score.py --diff`, run locally here; none further to build.
- `tests / mutation`: `python3 tools/pr/ci_predict.py` predicts it red at this head. The 44 sites under ## Unpinned sites are mutation-autofix's to pin (ci-autofix.md). The two stale process_plant pins it also predicted were deleted here (c0665d7420), and `mutation_table.py --pin-killed --base origin/main` pinned one site (ebdcc6515f) before its 75-minute budget left 50 not started. The cheaper detector is `ci_predict.py` itself, which named every arm locally before the handoff at no added standing cost: none further to build.
- `tests / closures`: not predicted at this head. `ci_predict.py` predicted UNDER-SCOPED for `tests/stress.py` at c0665d7420, whose recorded closure omitted `room_source.py` and `learning_freeze.py`, now imported through `process_plant.py`. `tests/derive_closures.sh --single tests/stress.py` re-recorded it in e02a185737 (two entries added), and `ci_predict.py` at that head printed `no closures, fast, governance or instrument red predicted against 88f91c73b847`.
- `tests / coverage-ratchet`: red at its `actions/download-artifact` step: the upstream coverage artifact was not produced in run 50349554500 (job 155382349934), so the ratchet read nothing; no coverage measured at this head. Cheaper detector: none; it is an artifact-availability failure of the starved CI queue, the same cause as on #4336.
- `tests / nightly-status`: reports the conclusion of main's last scheduled nightly run (job 155323725730), not anything at this head; this PR cannot change it.
- No other red predicted: `ci_predict.py` printed no fast, governance or instrument red against 88f91c73b8, and every script `tests/closure.py select` names is green at the head (## Figures).

## Forward-carry

- Roster carry 1 (#4301 body item 53f6faa5): publishing the six `room_source_{a,b}_{flag,power,surface}_entity` roles as `setup_topology` slots, today in `tests/entities.py` `_UNPUBLISHED_ROLES` as `_ROOM_SIDE`, measured unchanged at this head. Not built here. It adds six `_SLOTS` rows and their places to `topology.py`, the slot table that R11-OWNER-ROLE-SLOT-PICKERS owns (in-progress, `topology.py` in its files, carries receivable). That table is where entities.py's `_FANOUT` reason already prices a const fan-out move, and it is unrelated to this part's learner. The precondition to carry: a slot whose place is `upper_zone` shows on every install, so publishing them moves `setup_topology` for installs that set no room-source key unless the slot is gated on `room_source.specs`. Re-measure `_UNPUBLISHED_ROLES` at that group's merge base. Carry: R11-ROOM-SOURCE-ROLE-SLOTS
- Curve tracker and sysid (design 5b, item room-term-in-curve-and-sysid): dismissed. Lifting either freeze needs a room-heat regressor in that model's own fit (the curve tracker's flow-versus-target law, sysid's identification), which neither has. Without one, a warmed room teaches a curve too low for an unfired day. That is design 5b's reason, unchanged by this part, which adds no such term. `docs/configuration.md` states that both stand down while a source releases, and why. Carry: dismissed: no room term in either model; adding one is a model change outside D3b's scope, and the freeze is the documented behaviour.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.



