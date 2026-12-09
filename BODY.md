`set_thermal_parameters` now refuses `dhw_windows` or `dhw_tank_volume` when a targeted entry has no hot water, before anything is written to any target. Before this change it dropped them on that entry and stored the rest. This builds carry 0 of R11-D12-apply-schedule-dhw (body item add2e33b), under the orchestrator ruling of 2026-12-09 (mandate 6893738184). Group R11-D12-apply-schedule-dhw, part 2.

Both keys are presence keys (`thermal_model.dhw_enabled_from_config`). Part 1 (#4118) stopped them being stored on such an entry. With this ruling the call is refused rather than accepted with the keys dropped. The refusal runs through one shared check, `services._refuse_hot_water_without_tank`. `handle_set_boost`'s hot-water channel already refused this way (`boost_no_hot_water`), and it now calls the same function. The new check is `services._refuse_presence_without_tank`, called by `handle_set_thermal_params`. Its error type is the same `ServiceValidationError`, its message starts with the same "No hot water is configured for {entry_ids}:", and its translation key is new: `set_thermal_params_no_hot_water`, worded in strings.json, en, de and sv. Because the refusal comes before the write, `handle_set_thermal_params` no longer passes its parameters through `_hot_water_kept`. `apply_schedule` still calls it.

Alternatives considered:
- Keep the drop and only tell the user. That would leave a call that looks accepted but did not store its keys, which the ruling decided against.
- Make `apply_schedule` refuse as well. The ruling assumed it already refuses. At this base it drops (see Friction), and changing it is outside this ruling.
- Copy the boost refusal inline. The ruling asks for one check, not a copy.

## Head

4bab59620acf755d705f71bdf26175b1d8ca81f0, against merge base 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe (origin/main as of 2026-12-09 01:36 UTC). The production and test figures below were measured at b739c145a9 (services.py, translations, features_surface.py); the commits since add only the `_ET_KEYS` entry in `tests/features.py` (re-run at 7b0a0f3189) and the stale ledger pin's removal.

## Mutation proof

Hand mutants of the guard lines added in `custom_components/heatpump_optimizer/services.py`, each applied alone to the worktree at the head and restored with `git checkout`. The driver is `$HOME/handmut.sh` (scratch). `mutant_run.py --diff` drew the same sites (`--list`: 781 GUARD_OFF, 782 RETURN_DEL, 800 GUARD_OFF, 887 GUARD_OFF, 919 CALL_DEL) but printed no verdict lines in this container, so it is not cited as proof.

Kill command for the set_thermal sites: `PYTHONPATH=tests/hastub python3 tests/features_surface.py`. Kill command for the boost sites: `PYTHONPATH=tests/hastub python3 tests/boost_duration.py`.

- `_refuse_hot_water_without_tank`, `if not tankless:` -> `if True:` (the check never refuses): `9 of 576 FEATURE CHECKS (surface) FAILED`, for example `FAIL set_thermal_parameters, hot water absent by presence, dhw_windows alone: refused, nothing stored, hot water still off [stored {'dhw_windows': '05:00-06:00'}, refused None]`. The same mutant under boost_duration gives `2 of 72 BOOST DURATION CHECKS FAILED`: `a hot-water boost on an entry with no tank is refused for that entry` and `D12 X3 tankless: a hot-water block is refused like a hot-water boost, nothing blocked`.
- `_refuse_presence_without_tank`, `if presence:` -> `if False:`: `9 of 576 FEATURE CHECKS (surface) FAILED`, with the same rows.
- `handle_set_thermal_params`, `_refuse_presence_without_tank(params, targets)` -> `pass` (the fix reverted, since the drop through `_hot_water_kept` is gone too): `9 of 576 FEATURE CHECKS (surface) FAILED`. The keys were stored and hot water was switched on.
- `_refuse_presence_without_tank`, `params.get(k) is not None` -> `is None`: FAILED. The null arm `house_thermal_mass alone: accepted and stored` turns red, and each refusal row names the wrong key.
- `handle_set_boost`, `if active and channel == boost.CHANNEL_DHW:` -> `if False:`: `2 of 72 BOOST DURATION CHECKS FAILED`, the same two rows.

The 9 failing rows are exactly the rows that fail at the merge base (Null control), so the kills are for the reason the fix states.

## Null control

At the merge base, with this PR's `tests/features_surface.py` section "set_thermal_parameters on an install with no hot water (carry 0)": `PYTHONPATH=tests/hastub python3 tests/features_surface.py` printed `9 of 576 FEATURE CHECKS (surface) FAILED`. The 9 failures are the 8 tank-less refusal rows plus the two-entry row, each showing `refused None`. Every null arm passed at the base: a tank-less entry with `house_thermal_mass` alone is accepted, and a tank or a combi store stores both keys as sent. At the head the same command printed `ALL 576 FEATURE CHECKS (surface) PASSED`, and `tests/boost_duration.py` printed `ALL 72 BOOST DURATION CHECKS PASSED`. That covers the `boost_no_hot_water` refusal now routed through the shared check.

D12 matrix (axis: DHW; no other axis is reached, because the check reads only `has_hot_water` and the two keys). Each row is a check in that section:

| hot water | `dhw_windows` | `dhw_tank_volume` | neither key | 
|---|---|---|---|
| absent by presence | refused, nothing stored, still off (alone, and beside `house_thermal_mass`) | same | accepted, stored |
| absent by the switch (`dhw_enabled: false`) | same | same | accepted, stored |
| a tank | accepted, stored as sent | same | (unchanged path) |
| a combi store | accepted, stored as sent | same | (unchanged path) |
| a tank entry plus a tank-less one, both keys | refused naming only the tank-less entry, nothing stored on either | | |

Goldens: no golden fixture reads a service call; `tests/golden.py` ran in scope under `GOLDEN_MODE=drift`.

## Figures

- Scoped gate: `D=$(mktemp -d); python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` printed `MODE: SCOPED -- 21 script(s) run, 19 scoped out.` Each script in `$D/scope.run` was run with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift`: 20 of the 21 exited rc 0. These are `arch_score_head`, `block_duty`, `boost_duration`, `config_flow_steps`, `deployment_shape`, `doc_claims`, `entities`, `env_drift`, `features_actuation`, `features_model`, `features_plan`, `features_surface`, `finite_boundary`, `golden` (`NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`), `harness_headers`, `manual_plan`, `plan_view`, `card.mjs`, `structure` and `typing_ruler`. The 21st, `tests/features.py`, exited rc 1 at the first commit pair with `1 of 6462 FEATURE CHECKS FAILED`: `every raised exception key exists in strings.json and every translation`. Its hand-written `_ET_KEYS` registry lacked the new key. The third commit registers `set_thermal_params_no_hot_water` with its placeholders `entry_ids` and `keys`, and the re-run reads `ALL 6462 FEATURE CHECKS PASSED`.
- `python3 tests/structure.py`: rc 0 at the head. The first commit moved `functions_cc_over_15` to 26 > 25. That was paid in the second commit by moving the presence check out of `handle_set_thermal_params` into `_refuse_presence_without_tank`, not by a re-record.
- `python3 tools/audit/archscore/score.py --diff 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe`: `Architecture score: dS +0.0000 NULL`.

## Red checks

- `tests / mutation` (predicted by `prepr.sh` step 6d at b739c145a9): it predicts the four `ADDED UNPINNED` sites listed under Unpinned sites. Each is killed by hand (see Mutation proof), so `mutation-autofix`'s pin commit repairs the red (`ci-autofix.md`). Cheaper detector: `prepr.sh`'s own prediction, which already ran locally in about 6 s before the push. It is in place; no further countermeasure.

## Unpinned sites

Each key below is the inventory's. Disposition for all four: pinned by `mutation-autofix`, killed as shown under Mutation proof.
- `custom_components/heatpump_optimizer/services.py:781 GUARD_OFF` (`if not tankless:`): killed by `tests/features_surface.py` and `tests/boost_duration.py`.
- `custom_components/heatpump_optimizer/services.py:800 GUARD_OFF` (`if active and channel == boost.CHANNEL_DHW:`): killed by `tests/boost_duration.py`.
- `custom_components/heatpump_optimizer/services.py:800 BOOLOP` (same line, `and` -> `or`): killed by `tests/boost_duration.py`. By hand: `2 of 52 BOOST DURATION CHECKS FAILED`, namely `_set_boost_service runs` and `_block_panel_service runs`, each `[ServiceValidationError: No hot water is configured for tankless: there is no tank to boost]`.
- `custom_components/heatpump_optimizer/services.py:887 GUARD_OFF` (`if presence:`): killed by `tests/features_surface.py`.

The stale pin `handle_set_boost GUARD_OFF 45656435` (old line `if active and channel == boost.CHANNEL_DHW and tankless:`) is removed in 4bab59620a, because its site no longer exists.

## Forward-carry

none

## Friction

ruling-premise: contradiction: the ruling says `set_thermal_parameters` should refuse "the way `apply_schedule` already refuses it", with the same text and error type. At 2d1d24a48c `handle_apply_schedule` drops its hot-water keys through `_hot_water_kept`; nothing there refuses a tank-less entry. `tests/features_surface.py` "apply_schedule on an install with no hot water" pins `{"updated": {...}}` with no refusal. The only existing tank-less refusal is `handle_set_boost`'s, so this PR shares that one. `apply_schedule` is left dropping, pending orchestrator confirmation that the two services may differ (refuse here, drop there). Carry: dismissed: no receivable destination exists (R11-D12-apply-schedule-dhw is carries-open and no live group owns services.py), so the question is put to the orchestrator in this body for its ruling at review

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
