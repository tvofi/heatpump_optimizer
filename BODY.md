R11-D12-apply-schedule-dhw (survey P2-G2, handoff-body/r11-d12-survey-p2 at 3a1d949694). The card's what-if **Save as my schedule** called `apply_schedule` with `dhw_windows` and `dhw_min_temperature` on every install. `dhw_windows` is a presence key (`thermal_model.dhw_enabled_from_config`), so on an entry with no hot water the save configured a tank the plan then heated. Two halves, one rule: "this install has no hot water" is `dhw_enabled_from_config` on the backend and its published copy `setup_topology.dhw` on the card (`topology.describe_setup` publishes `p.dhw_enabled`).

- `services.handle_apply_schedule` validates the call as sent, as before: windows parse, comfort band, deadband and quiet overlaps. It then stores per entry `_hot_water_kept(updates, stored, _HOT_WATER_SCHEDULE_KEYS)`, which is the call less `dhw_windows`, `dhw_min_temperature` and `dhw_setpoint` where `dhw_enabled_from_config(stored)` is false. An entry left with nothing is not written. A call that writes no entry answers `nothing to apply`.
- `services.handle_set_thermal_params` (Carry 0) validates the call as sent, as before, then hands each coordinator `_hot_water_kept(params, coord.effective_config, _HOT_WATER_PRESENCE_KEYS)`: the call less `dhw_windows` and `dhw_tank_volume` where that coordinator's config has no hot water. One helper, two key sets: each service drops exactly its hot-water keys.
- The card adds `PlanSource.hotWaterAbsent()`, true only for a published topology with `dhw === false`. Unpublished topology claims nothing. The hot-water lane (`ManualPlan.laneSpecs`), the hot-water windows group, the hot-water minimum slider with its hints, and both payloads' hot-water fields (`WhatIfPanel.hotWaterFields`, shared by `overrides()` and `onSaveSchedule`) are dropped there. The draft seeds no hot-water windows, so the save's and the simulation's window checks judge no window the panel does not show.

Alternatives considered, and why each was not taken:
- **The options flow's `_DHW_PRESENCE_PAIR_DEFAULTS` rule, as the brief routes.** That rule drops a presence key only at its form default: an untouched page. The what-if save carries whatever windows the draft holds. That is the plan's published windows, not necessarily the default, so the defaults-only rule leaves the flip open. The matrix row "non-default windows" pins this: at the merge base it stores `dhw_windows: 05:00-06:00` on a tank-less entry. The canonical presence owner (`dhw_enabled_from_config`) is shared instead, never copied. Switching hot water on stays `apply_topology`'s `dhw` field.
- **Refusing the call**, as `set_boost` refuses a hot-water boost on a tank-less entry (`boost_no_hot_water`). An older card build, or an automation saving a whole schedule, would lose its day-hour and comfort half over keys that cannot apply. Dropping keeps those halves.
- **Card-only.** A cached older card and any direct service call would still flip.

Three existing checks stored hot-water keys on an entry without hot water, and their fixtures are repaired, each keeping what it pins:
- `entities.py`'s setpoint persistence check runs with hot water switched on for its span; `apply_topology` had just switched it off.
- `entities.py`'s pre-5.1.7 band check gets `dhw_enabled: True`. Its comment describes a hot-water install's nightly `dhw_windows` automation.
- `features.py`'s D10-s1-51 null control applies `day_start_hour`, which every entry stores. The frozen file's line count is unchanged.

`card.mjs`'s link census now renders a hot-water topology (`setupTopo({ dhw: true })`). It had published `dhw: false` beside a plan with a hot-water channel whose lane and window editor it presses.

## Head

`28757ac41a5057bd168a71d6e5dee406ef63115e`, one merge commit on `e8d95bd0091e1dfac12be607a0abae77deaabf56` (the previous head) with origin/main `3deb75ef5484b98c6538d51ecb619c0946935181` (the `## Repair: conflict` below). origin/main was 3deb75ef5484b98c6538d51ecb619c0946935181 at 2026-12-07T06:55:03Z (`date -u`), and `git merge-tree --write-tree origin/main HEAD` exits 0.

The figures below that name `c960e48643`, `ecc324b53f` or `2ca0490d9a` were taken there and are not re-taken, except those `## Repair: conflict` lists: the merge changes no line this branch authored.

## Repair: conflict

`git merge-tree --write-tree origin/main e8d95bd0` reported a content conflict in `tests/features_surface.py` only: both sides appended a section at the end of the script, this branch the `apply_schedule` and `set_thermal_parameters` (carry 0) sections, main the `R11-MUTPIN-name-match` section. Resolved as a union, this branch's sections first, then main's, before the closing `sys.exit(R.close(...))`. Every other path merged without conflict; `tests/golden/card_claimed_drift.txt` was resolved by the `claimnotes` merge driver (`MERGE-CLAIM: resolved`).

Figures at `28757ac41a`:
- Union, by rule: for each side S in {e8d95bd0, origin/main}, the lines `git diff $(git merge-base origin/main e8d95bd0) S -- tests/features_surface.py` adds (`^+[^+]`, sorted unique), less the merged file's lines (`comm -23`), count 0 for both sides. Null control: the same count with one line of each side's section filtered out of the merged file (`grep -v 'R11-MUTPIN-name-match\|R11-D12-apply-schedule-dhw (survey'`) prints 1 for each side.
- `grep -c 'R.check('` over `tests/features_surface.py`: 81 at the merge base 004f30d3f5, 88 at e8d95bd0 (+7), 91 at origin/main (+10), 98 at the head (81+7+10). No conflict marker remains (`grep -c '^<<<<<<<\|^=======$\|^>>>>>>>'` prints 0).
- Scripts whose recorded closure reads `tests/features_surface.py` (`tests/closures.json`: doc_claims, entities, features_surface), run with `PYTHONPATH=tests/hastub` at the head: `tests/features_surface.py` prints `ALL 541 FEATURE CHECKS (surface) PASSED`, both this branch's sections and main's name-matcher section among them; `tests/doc_claims.py` prints `ALL 449 checks PASSED`; `tests/entities.py` prints `ALL 2899 ENTITY CHECKS PASSED`. `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`.
- Gate scope: `python3 tests/closure.py select --diff 3deb75ef54` prints `MODE: SCOPED -- 21 script(s) run, 19 scoped out` over 14 changed files; the rest of `scope.run` is left to CI, as the merge changes no line this branch authored.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` at 28757ac41a exits 0 (`PRE-PR: 28757ac41a50... rc=0`): `ci predict` no red predicted against 3deb75ef5484, `merged structure` STRUCTURE RATCHET PASSED, `pr-body` 0 errors.
- The merge shifts `services.py` by 28 lines, so the two drawn `LINE_REVERT` proofs are re-taken at the head (`## Mutation proof`). `vacuous_probe.py` (`proto/vacuous-probe`) `--base 3deb75ef54` with this body: see `## Figures`.
## Repair: comment-displaced

The delta from `e2f6bd19` is comments only, in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`git diff e2f6bd19 c960e48643 --stat`: 1 file, 4 insertions, 3 deletions):
- `/** Everything the draft changes, as service call arguments. */` moves back directly above `WhatIfPanel.overrides()`; `hotWaterFields(draft)` had been inserted between them, orphaning it onto `hotWaterFields`.
- The `dhw_min_temperature` comment in `hotWaterFields` named only `SERVICE_SCHEMA_SIMULATE_PLAN`; it now names both calls the fields feed: `SERVICE_SCHEMA_SIMULATE_PLAN` (applied to the coordinator's scratch parameters) and `SERVICE_SCHEMA_APPLY_SCHEDULE` (`handle_apply_schedule` stores it into the entry's options).

Figures at `c960e48643`:
- `git diff -w e2f6bd19 c960e48643 | grep '^[-+] ' | grep -v '^[-+] *\(//\|/\*\*\)'` prints nothing: every changed line is a comment. Null control: the same filter over `git diff -w $(git merge-base origin/main HEAD) e2f6bd19 -- custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js | grep ... | wc -l` prints 39: the hot-water code this branch adds.
- Scope of the delta: `python3 tests/closure.py select --diff e2f6bd19` prints `MODE: SCOPED -- 9 script(s) run, 31 scoped out`. Run with `PYTHONPATH=tests/hastub`: `tests/card.mjs` prints `ALL CARD CHECKS PASSED` (after `tests/plan_view.py`); `tests/card_drift.mjs` prints `card_drift: 2 state(s) moved and claimed, 48 identical`; `tests/entities.py` prints `ALL 2896 ENTITY CHECKS PASSED`; arch_score_head, deployment_shape, doc_claims, harness_headers exit 0. `tests/features.py` is left to CI: no Python line moved.
- `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`.
- `vacuous_probe.py --base e2f6bd19` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`; `--base` the merge base prints `PASS -- 1 changed production file(s); rule A 0, B 0, C 0`.
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh BODY.md` at c960e48643 exits 0 (`PRE-PR: c960e48643... rc=0`): `ci predict` no red predicted against 8a9c9a5e54b9, `pr-body` 0 errors.

## Mutation proof

- Drawn `LINE_REVERT` (Carry 0): `python3 tools/audit/seat/mutant_run.py --probe --diff 2ca0490d9a...HEAD --mutant 'custom_components/heatpump_optimizer/services.py:1295 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_surface.py'` prints `PROOF custom_components/heatpump_optimizer/services.py:1295 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`. The revert filters by `_HOT_WATER_SCHEDULE_KEYS` again, so `set_thermal_parameters` stores `dhw_tank_volume` on a tank-less entry. Re-taken at 28757ac41a.
- Drawn `LINE_REVERT` (apply_schedule): `python3 tools/audit/seat/mutant_run.py --probe --diff 3deb75ef54...HEAD --mutant 'custom_components/heatpump_optimizer/services.py:1264 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_surface.py'` prints `PROOF custom_components/heatpump_optimizer/services.py:1264 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`. The revert answers `updated` with the call as sent, not what the entry stored. Re-taken at 28757ac41a.
- Every drawn `.py` mutant: `python3 tools/audit/seat/mutant_run.py --diff 3d17024009...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_surface.py'` exits 0 with no `SURVIVED` line over the 13 that `--list` draws (`--list ... | grep -c '^MUTANT'`).
- The fix's own lines, each mutated by hand in a git-archive copy of the head, then `PYTHONPATH=tests/hastub python3 tests/features_surface.py`:
  - Carry 0, `handle_set_thermal_params`' call `_hot_water_kept(params, coord.effective_config, _HOT_WATER_PRESENCE_KEYS)` -> `params`. This is Carry 0 reverted. 8 FAIL: every absent-hot-water row with a hot-water key, each storing it. Its drawn `services.py:875 STMT_DEL` is killed in the drawn-mutant run; step 6d lists it as no unpinned site.
  - Carry 0, `_HOT_WATER_PRESENCE_KEYS` less `CONF_DHW_TANK_VOLUME`: 4 FAIL, the `dhw_tank_volume` absent rows. Less `CONF_DHW_WINDOWS`: 4 FAIL, the `dhw_windows` absent rows.
  - Carry 0, `coord.effective_config` -> `{}` (judge every entry tank-less): 4 FAIL, the tank and combi null-control rows of `set_thermal_parameters`.
  - `handle_apply_schedule`'s `own = _hot_water_kept(...)` -> `own = dict(updates)`. This is the apply_schedule fix reverted. 9 FAIL: every absent-hot-water row and the two-entry row.
  - `_hot_water_kept`'s `if dhw_enabled_from_config(stored):` -> `if False:`, and its `return dict(updates)` -> `pass`. 9 FAIL each: the tank and combi null-control rows of both services and the two-entry row.
  - The filter `return {...}` -> `pass`: 13 FAIL and a `TypeError` that ends the run.
  - `_HOT_WATER_SCHEDULE_KEYS` less `CONF_DHW_WINDOWS`: 7 FAIL, the stored windows.
  - `if not own:` / `if not updated:` -> `if False:`: 2 FAIL each, the two hot-water-keys-only rows.
- Card hand mutants, each on a git-archive copy of 2ca0490d9a (this pass changes no card line), then `node tests/card.mjs`. Each fails exactly one check, `D12 hot-water axis, absent: ...`, and its detail vector names the element it moved, in the order lane, window editor, minimum, save keys, simulate keys:
  - `hotWaterAbsent` returns `false`: `[true,true,true,true,true]`.
  - The `laneSpecs` filter is removed: `[true,false,false,false,false]`.
  - The windows group's `noDhw` -> `false`: `[false,true,false,false,false]`.
  - The minimum row's `noDhw` -> `false`: `[false,false,true,false,false]`.
  - `hotWaterFields`' early return is removed: `[false,false,false,true,true]`.
  - The draft seed always reads `currentDhwWindows()`: the save never fires, `saved: []`.
- No pinned check passes with the fix reverted. With `services.py` at 2ca0490d9a (Carry 0 reverted), the new `set_thermal_parameters` section reads 8 of 531 FAILED: every absent row with a hot-water key. Its null arm and its four with-tank rows pass there. At the merge base 3d17024009, the apply_schedule section read 9 FAILED, and the card check fails its `absent` row (1 CARD CHECK FAILED).

## Null control

- On an install with hot water, the saved schedule is byte-identical to the base's. In `features_surface.py`, the tank and combi-store rows, with and without windows, store exactly the call's keys and answer `{"updated": {"e0": <the call>}}`. Both pass at the merge base and at the head.
- `set_thermal_parameters` (Carry 0): `house_thermal_mass` alone persists on both tank-less entries, and beside each hot-water key it persists there too. On the tank and combi-store entries each key is stored as sent and hot water stays on. These rows pass with Carry 0 reverted and at the head.
- The survey harness's `dhw_entry` arm reads `dhw_before=1 dhw_after=1 model_dhw_enabled=1` at both ends. Its `explicit_off` and `no_windows_field` arms read 0 at both ends.
- Card: the `tank`, `combi` and `unpublished` rows of `D12 hot-water axis` pass at the merge base and at the head, with the lane, editor, minimum, save keys and simulate keys all present.
- `tests/card_drift.mjs`: 48 of 50 states are identical to origin/main. The 2 moved states are claimed: the two whose topology publishes `dhw: false` under an editing chart.
- `GOLDEN_MODE=drift python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s)`. `tests/golden/claimed_drift.txt` is untouched.

D12 combination matrix (`D12.md`). The axes this change reaches are DHW and the control surface (the card, `apply_schedule`, `set_thermal_parameters`). Every row is tested at the head:

| DHW | surface | payload | stored | where |
|---|---|---|---|---|
| absent, no key (presence) | service | the card's save | day keys only, hot water stays off | `features_surface.py` |
| absent, no key | service | non-default windows | day keys only | same |
| absent, no key | service | save without windows | day keys only | same |
| absent, no key | service | hot-water keys only | nothing, `nothing to apply` | same |
| absent, `dhw_enabled: False` | service | the four payloads above | as the four rows above | same |
| tank (180 L) | service | the card's save; without windows | every key as sent (null) | same |
| combi store (`dhw_combi_tank_enabled`, buffer store) | service | the card's save; without windows | every key as sent (null) | same |
| tank + absent, one call | service | the card's save | each entry its own | same |
| absent, no key (presence) | `set_thermal_parameters` | `dhw_windows`; `dhw_tank_volume`; each alone and beside `house_thermal_mass` | the physics field only, hot water stays off | `features_surface.py` carry 0 section |
| absent, `dhw_enabled: False` | `set_thermal_parameters` | the four payloads above | as the row above | same |
| absent, both kinds | `set_thermal_parameters` | `house_thermal_mass` alone | stored (null arm) | same |
| tank (180 L); combi store | `set_thermal_parameters` | each key beside `house_thermal_mass` | every key as sent, hot water on (null) | same |
| `dhw` false | card | lane, editor, minimum, save, simulate | all absent | `card.mjs` `D12 hot-water axis, absent` |
| `dhw` true, tank / combi | card | same | all present (null) | `card.mjs` `tank`, `combi` |
| topology unpublished | card | same | all present (null) | `card.mjs` `unpublished` |

The other D12 axes are not reached. The change reads only the hot-water flag (`dhw_enabled_from_config` on the backend), and the wood lane keeps its own gate (`showWoodLane`). Buffer, secondary heat, mixing valve, emitters, zones, cooling and the optional sensors (present or absent) leave `dhw_enabled_from_config` and `setup_topology.dhw` unchanged. The combi row carries a buffer store.

## Figures

- Survey harness, backend: `PYTHONPATH=tests/hastub python3 $EXPORT/apply_schedule_dhw.py`, where `$EXPORT` is Appendix A of `git show 3a1d949694:BODY.md` (sha1 03e88111e9d5fe6fe62188c9d97376efee59df1b). It prints `RESULT phantom_dhw_flips=1` at the merge base 3d17024009 (`presence_entry dhw_after=1 model_dhw_enabled=1`), and `RESULT phantom_dhw_flips=0` at 2ca0490d9a and at ecc324b53f. The other three arms are unchanged.
- Carry 0, in the tree: `PYTHONPATH=tests/hastub python3 tests/features_surface.py`, section `set_thermal_parameters on an install with no hot water (carry 0)`, 14 checks. With `services.py` at 2ca0490d9a it prints `8 of 531 FEATURE CHECKS (surface) FAILED`, the 8 absent rows with a hot-water key, each `stored {'dhw_windows': ...}` or `stored {'dhw_tank_volume': ...}`. At ecc324b53f it prints `ALL 531 FEATURE CHECKS (surface) PASSED`. The null arm and the with-tank rows pass at both ends.
- Survey harness, card: `node $EXPORT/dhw_absent_card.mjs dev/audit/rounds/round11/D12/s1/out/dump/states.json` (sha1 93989528fb90dbeb18f2ec27204a00a478264e46). It prints `dhw_controls_without_dhw=134` of `plants_dhw_absent=134` at the merge base and `dhw_controls_without_dhw=0` at 2ca0490d9a. The null control `dhw_plants_with_controls=203` of 203 holds at both. This pass changes no card line.
- Gate scope of this pass: `python3 tests/closure.py select --diff 2ca0490d9a` prints `MODE: SCOPED -- 17 script(s) run, 23 scoped out` over 4 changed files. What it names, run with `PYTHONPATH=tests/hastub` at ecc324b53f:
  - `tests/entities.py` prints `ALL 2896 ENTITY CHECKS PASSED`.
  - `tests/features.py` prints `ALL 6461 FEATURE CHECKS PASSED`. Before the two fixture repairs below it printed `4 of 6461 FEATURE CHECKS FAILED`: the #321 corner-window checks and the valid-windows check called `set_thermal_parameters` with `dhw_windows` on `_LC_DATA`, an entry with no hot water. Each fixture now carries `dhw_enabled: True`, which keeps what it pins (the windows land on a hot-water entry). The file's line count is unchanged.
  - `tests/features_surface.py` prints `ALL 531 FEATURE CHECKS (surface) PASSED`.
  - `tests/doc_claims.py` prints `ALL 449 checks PASSED`.
  - `GOLDEN_MODE=drift tests/golden.py` prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`.
  - The rest of `scope.run` exits 0: arch_score_head, block_duty, boost_duration, config_flow_steps, deployment_shape, env_drift, finite_boundary, harness_headers, manual_plan, md_tables, structure, typing_ruler.
  - The card scripts of the full branch scope (`card.mjs`, `card_drift.mjs`, `plan_view.py`) are not reached by this pass. Their figures from 2ca0490d9a: `ALL CARD CHECKS PASSED`; `2 state(s) moved and claimed, 48 identical`.
- Kernels: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_surface.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, `ALL 531 FEATURE CHECKS (surface) PASSED` under each.
- `python3 ~/vp.py --repo . --head HEAD --base 3d17024009... --body BODY.md` (`proto/vacuous-probe`) prints `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0`. Before the 1236 `LINE_REVERT` proof was added it printed `C 1`. At 28757ac41a (the merge), `--base 3deb75ef54 --body BODY.md` prints `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (1 line revert(s), 0 hand-owed)`; with the previous body, whose proof named the pre-merge line 1236, it printed `C 1`.
- `PREPR_SKIP_CLOSURES=1 MUTANT_CMD='env PYTHONPATH=tests/hastub python3 tests/features_surface.py' tools/pr/prepr.sh BODY.md` at ecc324b53f exits 0 (`PRE-PR: ecc324b53f20... rc=0`): `ci predict` no red predicted, `diff mutants` no survivor among the diff's first 40 mutants, `unpinned sites` the 4 above disposed. Closures are left to closures-autofix, as fixer.md step 5's scoped prepr runs.
- `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`. `python3 tools/audit/archscore/score.py --diff 3d17024009` and `--diff 2ca0490d9a` each print `Architecture score: dS +0.0000 NULL`.
- Seams that store a hot-water presence key from a service. Rule: `grep -n "CONF_DHW_WINDOWS\|CONF_DHW_TANK_VOLUME\|CONF_DHW_TEMP_ENTITY\|async_update_entry" custom_components/heatpump_optimizer/services.py`, plus the writers it reaches. Each seam with its disposition:
  - `handle_apply_schedule`: closed in this diff.
  - `handle_set_thermal_params` (through `coordinator.async_update_thermal_params`, which persists params into options): closed in this diff, Carry 0.
  - `handle_apply_topology`: writes the explicit `dhw_enabled` switch, and seeds a tank volume only when `dhw` is true. Guarded by design.
  - `handle_assign_entity`: writes `dhw_temp_entity`, a presence key. Already guarded. The card offers the slot only where `describe_setup` publishes the `dhw_tank` place, which it does only with hot water, and a direct assignment of a hot-water thermometer is a deliberate answer.

## Red checks

- `tests / mutation` at 2ca0490d9a8a: red by construction on the 4 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push. No cheaper detector exists: the red is the pin ledger lacking rows for lines this diff adds. The rows are written by the lane after the push, and each site's kill is shown under `## Mutation proof`.
- `gate`: cancelled, not failed, at e2f6bd19: runs 47577792200 and 47577246387 were cancelled at 2026-12-06T01:38Z by the CI-priority cancel that frees runners for critical-path pull requests. Not a defect of this branch; no cheaper detector exists, because no failure occurred: the answer is a re-run. Carry: dismissed: a cancelled run, not a failure on this branch.
- `tests / mutation`: red on 77170fc0 (the delivery-row commit), where the job refused this branch's newly added unpinned sites; the `mutation-autofix` job then pushed their kills as e2f6bd19 (`ci: pin killed mutants`), and `tests / mutation` is green at the head. This is the repair path `ci-autofix.md` describes; the cheaper detector, `prepr.sh`'s ci predict, already exists, so no new one is owed. Carry: dismissed: repaired by the mutation autofix at e2f6bd19, green at the head.

## Unpinned sites

- `custom_components/heatpump_optimizer/services.py:1260 GUARD_OFF` (`if not own:`): pinned by mutation-autofix. `tests/features_surface.py` kills it by hand: 2 FAIL, the hot-water-keys-only rows.
- `custom_components/heatpump_optimizer/services.py:1266 GUARD_OFF` (`if not updated:`): pinned by mutation-autofix. Killed the same way: 2 FAIL, the same rows.
- `custom_components/heatpump_optimizer/services.py:1293 GUARD_OFF` (`if dhw_enabled_from_config(stored):`): pinned by mutation-autofix. Killed by hand: 9 FAIL, the tank and combi rows of both services and the two-entry row.
- `custom_components/heatpump_optimizer/services.py:1295 RETURN_DEL` (the filter's return): pinned by mutation-autofix. Killed by hand: 13 FAIL and a `TypeError`.

## Carry 0

Carry 0: built in this pull request, as the ruling (option A, mandate 6893738184) routes. On an entry with no hot water, `set_thermal_parameters` drops `dhw_windows` and `dhw_tank_volume` after validating the call as sent, exactly as `apply_schedule` drops its hot-water keys: drop, not refuse. The physics fields of the same call are stored. Each coordinator is judged on its own config (`coord.effective_config`), as the handler's quiet-window check already reads it. The other hot-water fields of the service (`dhw_setpoint`, `dhw_min_temperature`, `dhw_cooling_rate` and the rest) are not presence keys and are stored as before: the ruling names the two keys that switch hot water on. Code: `_hot_water_kept`, `_HOT_WATER_PRESENCE_KEYS` in `services.py`. Check, matrix, mutation proof and figures are in the sections above.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

