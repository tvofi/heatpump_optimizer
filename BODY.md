R11-D12-apply-schedule-dhw (survey P2-G2, handoff-body/r11-d12-survey-p2 at 3a1d949694). The card's what-if **Save as my schedule** called `apply_schedule` with `dhw_windows` and `dhw_min_temperature` on every install. `dhw_windows` is a presence key (`thermal_model.dhw_enabled_from_config`), so on an entry with no hot water the save configured a tank the plan then heated. Two halves, one rule: "this install has no hot water" is `dhw_enabled_from_config` on the backend and its published copy `setup_topology.dhw` on the card (`topology.describe_setup` publishes `p.dhw_enabled`).

- `services.handle_apply_schedule` validates the call as sent, as before: windows parse, comfort band, deadband and quiet overlaps. It then stores per entry `_schedule_for(updates, stored)`, which is the call less `_HOT_WATER_SCHEDULE_KEYS` (`dhw_windows`, `dhw_min_temperature`, `dhw_setpoint`) where `dhw_enabled_from_config(stored)` is false. An entry left with nothing is not written. A call that writes no entry answers `nothing to apply`.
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

`2ca0490d9a8a7a1d725f299102b94b0f340de543`, cut from origin/main 3d17024009b483b193bb7418f2eb9c3c14dcc109 (the merge base). origin/main was 004f30d3f57ac9e9c82076b3eeba6d30821c2e62 at 2026-12-05T16:48:54Z (`date -u`), and `git merge-tree --write-tree origin/main HEAD` exits 0.

## Mutation proof

- Drawn `LINE_REVERT`: `python3 tools/audit/seat/mutant_run.py --probe --diff 3d17024009...HEAD --mutant 'custom_components/heatpump_optimizer/services.py:1234 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_surface.py'` prints `PROOF custom_components/heatpump_optimizer/services.py:1234 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`.
- Every drawn `.py` mutant: `python3 tools/audit/seat/mutant_run.py --diff 3d17024009...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_surface.py'` exits 0 with no `SURVIVED` line over the 11 that `--list` draws.
- The fix's own lines, each mutated by hand in a git-archive copy of the head, then `PYTHONPATH=tests/hastub python3 tests/features_surface.py`:
  - `services.py` `own = _schedule_for(...)` -> `own = dict(updates)`. This is the fix reverted. 9 FAIL: every absent-hot-water row, each storing `dhw_windows` and `dhw_min_temperature`.
  - `_schedule_for`'s `if dhw_enabled_from_config(stored):` -> `if False:`, and its `return dict(updates)` -> `pass`. 5 FAIL each: the tank and combi null-control rows and the two-entry row lose their hot-water keys.
  - The filter `return {...}` -> `pass`: 7 FAIL. `_HOT_WATER_SCHEDULE_KEYS` less `CONF_DHW_WINDOWS`: 7 FAIL, the stored windows.
  - `if not own:` / `if not updated:` -> `if False:`, and the `nothing to apply` return -> `pass`: 2 FAIL each, the two hot-water-keys-only rows.
  - `options = {...}` -> `pass`: `NameError` at the write inside the new section.
- Card hand mutants, each on a git-archive copy of the head, then `node tests/card.mjs`. Each fails exactly one check, `D12 hot-water axis, absent: ...`, and its detail vector names the element it moved, in the order lane, window editor, minimum, save keys, simulate keys:
  - `hotWaterAbsent` returns `false`: `[true,true,true,true,true]`.
  - The `laneSpecs` filter is removed: `[true,false,false,false,false]`.
  - The windows group's `noDhw` -> `false`: `[false,true,false,false,false]`.
  - The minimum row's `noDhw` -> `false`: `[false,false,true,false,false]`.
  - `hotWaterFields`' early return is removed: `[false,false,false,true,true]`.
  - The draft seed always reads `currentDhwWindows()`: the save never fires, `saved: []`.
- No pinned check passes with the fix reverted. At the merge base, the new `features_surface.py` section reads 9 of 517 FAILED (every absent row and the two-entry row). The new card check fails its `absent` row (1 CARD CHECK FAILED).

## Null control

- On an install with hot water, the saved schedule is byte-identical to the base's. In `features_surface.py`, the tank and combi-store rows, with and without windows, store exactly the call's keys and answer `{"updated": {"e0": <the call>}}`. Both pass at the merge base and at the head.
- The survey harness's `dhw_entry` arm reads `dhw_before=1 dhw_after=1 model_dhw_enabled=1` at both ends. Its `explicit_off` and `no_windows_field` arms read 0 at both ends.
- Card: the `tank`, `combi` and `unpublished` rows of `D12 hot-water axis` pass at the merge base and at the head, with the lane, editor, minimum, save keys and simulate keys all present.
- `tests/card_drift.mjs`: 48 of 50 states are identical to origin/main. The 2 moved states are claimed: the two whose topology publishes `dhw: false` under an editing chart.
- `GOLDEN_MODE=drift python3 tests/golden.py`: `NO UNCLAIMED DRIFT: 56 scenario(s)`. `tests/golden/claimed_drift.txt` is untouched.

D12 combination matrix (`D12.md`). The axes this change reaches are DHW and the control surface. Every row is tested at the head:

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
| `dhw` false | card | lane, editor, minimum, save, simulate | all absent | `card.mjs` `D12 hot-water axis, absent` |
| `dhw` true, tank / combi | card | same | all present (null) | `card.mjs` `tank`, `combi` |
| topology unpublished | card | same | all present (null) | `card.mjs` `unpublished` |

The other D12 axes are not reached. The change reads only the hot-water flag, and the wood lane keeps its own gate (`showWoodLane`). Buffer, secondary heat, mixing valve, emitters, zones, cooling and the optional sensors (present or absent) leave `dhw_enabled_from_config` and `setup_topology.dhw` unchanged. The combi row carries a buffer store.

## Figures

- Survey harness, backend: `PYTHONPATH=tests/hastub python3 $EXPORT/apply_schedule_dhw.py`, where `$EXPORT` is Appendix A of `git show 3a1d949694:BODY.md` (sha1 03e88111e9d5fe6fe62188c9d97376efee59df1b). It prints `RESULT phantom_dhw_flips=1` at the merge base 3d17024009 (`presence_entry dhw_after=1 model_dhw_enabled=1`) and `RESULT phantom_dhw_flips=0` at 2ca0490d9a. The other three arms are unchanged.
- Survey harness, card: `node $EXPORT/dhw_absent_card.mjs dev/audit/rounds/round11/D12/s1/out/dump/states.json` (sha1 93989528fb90dbeb18f2ec27204a00a478264e46). It prints `dhw_controls_without_dhw=134` of `plants_dhw_absent=134` at the merge base and `dhw_controls_without_dhw=0` at 2ca0490d9a. The null control `dhw_plants_with_controls=203` of 203 holds at both.
- Gate scope: `python3 tests/closure.py select --diff 3d17024009` prints `MODE: SCOPED -- 20 script(s) run, 20 scoped out` over 9 changed files. What it names, run with `PYTHONPATH=tests/hastub` at 2ca0490d9a:
  - `tests/entities.py` prints `ALL 2896 ENTITY CHECKS PASSED`.
  - `tests/features.py` prints `ALL 6461 FEATURE CHECKS PASSED`.
  - `tests/features_surface.py` prints `ALL 517 FEATURE CHECKS (surface) PASSED`.
  - `tests/card.mjs` prints `ALL CARD CHECKS PASSED`.
  - `tests/card_drift.mjs` prints `2 state(s) moved and claimed, 48 identical`.
  - `tests/doc_claims.py` prints `ALL 449 checks PASSED`.
  - `GOLDEN_MODE=drift tests/golden.py` prints `NO UNCLAIMED DRIFT: 56 scenario(s)`.
  - The rest of `scope.run` exits 0: arch_score_head, block_duty, boost_duration, config_flow_steps, deployment_shape, env_drift, finite_boundary, harness_headers, manual_plan, md_tables, plan_view, typing_ruler.
- `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`. `python3 tools/audit/archscore/score.py --diff 3d17024009` prints `Architecture score: dS +0.0000 NULL`.
- Seams that store a hot-water presence key from a service. Rule: `grep -n "CONF_DHW_WINDOWS\|CONF_DHW_TANK_VOLUME\|CONF_DHW_TEMP_ENTITY\|async_update_entry" custom_components/heatpump_optimizer/services.py`, plus the writers it reaches. Each seam with its disposition:
  - `handle_apply_schedule`: closed in this diff.
  - `handle_apply_topology`: writes the explicit `dhw_enabled` switch, and seeds a tank volume only when `dhw` is true. Guarded by design.
  - `handle_assign_entity`: writes `dhw_temp_entity`, a presence key. Already guarded. The card offers the slot only where `describe_setup` publishes the `dhw_tank` place, which it does only with hot water, and a direct assignment of a hot-water thermometer is a deliberate answer.
  - `handle_set_thermal_params` (through `coordinator.async_update_thermal_params`, which persists params into options): measured open. The scratch probe `stp_probe.py` (sha1 765ca966bba9d35f311c79e8476d513f01aefb39) reads `dhw_windows: dhw_before=0 dhw_after=1` and `dhw_tank_volume: dhw_before=0 dhw_after=1` on a tank-less entry. Its null arm, `house_thermal_mass`, reads `0 -> 0`. The disposition is under `## Forward-carry`.

## Red checks

- `mutation` at 2ca0490d9a8a: red by construction on the 4 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push. No cheaper detector exists: the red is the pin ledger lacking rows for lines this diff adds. The rows are written by the lane after the push, and each site's kill is shown under `## Mutation proof`.

## Unpinned sites

- `custom_components/heatpump_optimizer/services.py:1230 GUARD_OFF` (`if not own:`): pinned by mutation-autofix. `tests/features_surface.py` kills it by hand: 2 FAIL, the hot-water-keys-only rows.
- `custom_components/heatpump_optimizer/services.py:1236 GUARD_OFF` (`if not updated:`): pinned by mutation-autofix. Killed the same way: 2 FAIL, the same rows.
- `custom_components/heatpump_optimizer/services.py:1257 GUARD_OFF` (`if dhw_enabled_from_config(stored):`): pinned by mutation-autofix. Killed by hand: 5 FAIL, the tank, combi and two-entry rows.
- `custom_components/heatpump_optimizer/services.py:1259 RETURN_DEL` (the filter's return): pinned by mutation-autofix. Killed by hand: 7 FAIL, every absent-hot-water row with a day key.

## Forward-carry

- `set_thermal_parameters` stores `dhw_windows` or `dhw_tank_volume` on a tank-less entry and turns hot water on (figure above). Its schema documents both as tank parameters of an expert service, and the options flow's own rule reads a deliberately entered non-default value as an answer. So whether an explicit `dhw_tank_volume` there should configure hot water, or be dropped or refused as `apply_schedule` now does, is a ruling, not a fix this group may choose. No live group but this one owns `services.py`. Carry: R11-D12-apply-schedule-dhw

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
