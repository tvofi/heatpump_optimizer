`set_thermal_parameters` now refuses `dhw_windows` or `dhw_tank_volume` when an entry the call reaches has no hot water, before anything is written to any target. Before this change it dropped them on that entry and stored the rest. The service also takes an optional `entry_id`, as `set_boost` and `apply_schedule` do, so an install with one tank entry and one tank-less entry can still set those keys on its tank entry. This builds carry 0 of R11-D12-apply-schedule-dhw (body item add2e33b), under the orchestrator ruling of 2026-12-09 (mandate 6893738184). Group R11-D12-apply-schedule-dhw, part 2.

Both keys are presence keys (`thermal_model.dhw_enabled_from_config`). Part 1 (#4118) stopped them being stored on such an entry. With this ruling the call is refused rather than accepted with the keys dropped. The refusal runs through one shared check, `services._refuse_hot_water_without_tank`. `handle_set_boost`'s hot-water channel already refused this way (`boost_no_hot_water`), and it now calls the same function. The new check is `services._refuse_presence_without_tank`, called by `handle_set_thermal_params`. Its error type is the same `ServiceValidationError`, its message starts with the same "No hot water is configured for {entry_ids}:", and its translation key is new: `set_thermal_params_no_hot_water`, worded in strings.json, en, de and sv. Because the refusal comes before the write, `handle_set_thermal_params` no longer passes its parameters through `_hot_water_kept`. `apply_schedule` still calls it.

Routing (fix-review block on aa30313654, `functionality-lost`): `SERVICE_SCHEMA_SET_THERMAL_PARAMS` gains `vol.Optional("entry_id"): cv.string`, and `handle_set_thermal_params` resolves `targets = _loaded_coordinators(hass, params.pop("entry_id", None))`, the resolver `apply_schedule` and `set_boost` use. The pop keeps `entry_id` out of the stored options. The field is in `services.yaml`, `strings.json`, en, de and sv. The `set_thermal_params_no_hot_water` message now names the route: "…; switch hot water on first, or pass entry_id to target an entry that has hot water". `_refuse_house_fields_on_two_zones` and `_refuse_zone_fields_on_one_zone` now take the call's `targets` instead of re-reading every loaded entry. Without that, a call naming a one-zone entry would still be refused because of a two-zone sibling it does not touch.

Why option (a) of the block. The block offered three options:
- (a) `entry_id`, refusal kept whole-call. **Taken.** It uses the existing resolver (`_loaded_entries`) and the existing field shape, and adds no parallel mechanism. Its result matches `set_boost`: a call reaching a tank-less entry is refused, and naming the tank entry is the route. A call is either refused or stored as sent, never partly dropped.
- (b) Refuse only when no reached entry has hot water, and keep the per-entry drop for mixed targets. Not taken. It brings back the silent partial acceptance the ruling removed: a mixed call is acknowledged while one entry drops its keys. It also gives the same keys two outcomes, depending on which other entries are loaded.
- (c) The owner accepts the regression. Not needed once (a) lands.

## Head

`c3204f785e0ab292f006f5f956e8739798511043`, two commits on `daa0d633b16d5ebc4b39fd0637e3bff82b221925`. It repairs the two reds that the `entry_id` routing (5fd659c38e) introduced. The docs now say that `set_thermal_parameters` is the twelfth service taking an optional `entry_id`, and that it writes the entry's options. `docs/configuration.md` counts 31 model fields plus `entry_id`. The second commit returns `README.md`'s "all 31 fields of `set_thermal_parameters`" to its original wording, because `doc_claims` counts a named service's fields less `entry_id` (`fields_of_*`, the rule C18 now applies). The first commit's rewording had left the corpus without that count shape: `1 of 461 checks FAILED` at f6825c0c6f. D6 round-4 claim C18 counts the schema less `entry_id`, and `claims.json` and `claims.md` were regenerated. The D1-s2-53 row in `tests/features.py` no longer treats `entry_id` as a state field. Merge base 0f62c9d2cc74fede129f514a484e58f5d0f5da92. `git merge-tree --write-tree origin/main HEAD` reported no conflict, so main was not merged.

`daa0d633b16d5ebc4b39fd0637e3bff82b221925` merges the authored code head `f274ade11aeaad1877f8452d78823962b07eb4f5`.

`f274ade11aeaad1877f8452d78823962b07eb4f5` holds three commits on aa3031365479b80b01ef54a388d5c770492f6bfb: the routing fix with its matrix; `features_surface`'s `_stp_call` passing each payload through `SERVICE_SCHEMA_SET_THERMAL_PARAMS` before the handler, as Home Assistant validates before it calls; and a comment-only split of the matrix's comments under `doc_claims`' 40-word sentence ratchet.

Earlier rounds: aa3031365479b80b01ef54a388d5c770492f6bfb merged the authored head 4e63e3b67782632b45c6540671428aaa730764d5, which deleted the provenance comment line in `tests/features.py`'s `_ET_KEYS`.

## Mutation proof

Red repair at f6825c0c6f (the D1-s2-53 row): in `coordinator.py`'s `async_update_thermal_params`, the options write `options={**self.entry.options, **params}` was mutated to `options={**self.entry.options}`, which drops the persistence. Run alone on a separate worktree, `PYTHONPATH=tests/hastub python3 tests/case_select.py run tests/features.py --sample` read `3 of 6462 FEATURE CHECKS FAILED`. Among them is `FAIL every set_thermal_parameters field that changes state survives a restart (D1-s2-53)  [lost at restart: ['house_thermal_mass', 'house_heat_loss_coefficient', ...`. The row still kills a lost persistence once `entry_id` is excluded. At the head the same command read `ALL 6462 FEATURE CHECKS PASSED`.

This round's sites, in `custom_components/heatpump_optimizer/services.py`. Kill command: `PYTHONPATH=tests/hastub python3 tests/features_surface.py`.

- The fix's own revert. `python3 tools/audit/seat/mutant_run.py --probe --diff aa3031365479b80b01ef54a388d5c770492f6bfb...HEAD --mutant 'custom_components/heatpump_optimizer/services.py:902 LINE_REVERT' --cmd 'python3 tests/features_surface.py'` printed:
  `PROOF custom_components/heatpump_optimizer/services.py:902 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- Every other site `mutant_run.py --list --diff aa3031365479b80b01ef54a388d5c770492f6bfb...HEAD --path custom_components` draws, run the same way with `--probe` (stdin closed):
  `PROOF custom_components/heatpump_optimizer/services.py:839 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/services.py:867 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/services.py:984 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/services.py:985 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/services.py:984 CALL_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/services.py:985 CALL_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/services.py:902 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/services.py:547 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  `ADVISORY custom_components/heatpump_optimizer/services.py:547 STMT_DEL rule C: the mutant edits no line the diff added, so its kill pins a neighbour`
  `PROOF custom_components/heatpump_optimizer/services.py:985 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/services.py:984 CALL_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/services.py:985 CALL_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/services.py:902 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  `PROOF custom_components/heatpump_optimizer/services.py:547 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  `ADVISORY custom_components/heatpump_optimizer/services.py:547 STMT_DEL rule C: the mutant edits no line the diff added, so its kill pins a neighbour`
  The LINE_REVERT kills at :839, :867, :984 and :985 are crashes, not behaviour. The reverted text names `hass` (a parameter these helpers no longer take) or passes `hass` as the target list. They prove the lines are reached, not that routing is right, so the routing reason is carried by the hand mutants below. :547 STMT_DEL deletes the whole schema statement, a neighbour of the added line, as rule C says. The added line's own deletion is the third hand mutant.
- Hand mutants. Each was applied to a git-archive copy of the head and run with the kill command:
  - `_refuse_house_fields_on_two_zones(targets, params)` -> `_refuse_house_fields_on_two_zones(_loaded_coordinators(hass), params)`, which reads every entry again: `1 of 600 FEATURE CHECKS (surface) FAILED`, `FAIL set_thermal_parameters over a one-zone entry and a two-zone one, entry_id e0, house_thermal_mass: stored on e0 only [stored [{}, {}], refused ServiceValidationError(...)]`.
  - `_refuse_zone_fields_on_one_zone(targets, params)` -> `_refuse_zone_fields_on_one_zone(_loaded_coordinators(hass), params)`: `1 of 600 FEATURE CHECKS (surface) FAILED`, the `entry_id e1, upper_floor_thermal_mass` row.
  - The schema line `vol.Optional("entry_id"): cv.string,` deleted: the script dies with `voluptuous.error.MultipleInvalid: extra keys not allowed @ data['entry_id']` on the first `entry_id` row. It is killed because the schema refuses the field, which is the reason the line exists.

Round 1's hand mutants of the shared check (`if not tankless:`, `if presence:`, the `_refuse_presence_without_tank(params, targets)` call, `is not None`, and the boost guard) were all killed in that round. The reviewer re-ran them at aa30313654 (verdict 9c69e470, M1–M7). The lines they target are unchanged in this round.

## Null control

The routing matrix was run against the production code of two older commits, with this head's `tests/features_surface.py` laid over a `git archive` of each:
- Production at aa3031365479b80b01ef54a388d5c770492f6bfb (before this round): `10 of 600 FEATURE CHECKS (surface) FAILED`. Exactly the `entry_id` rows that expect a store fail (`one tank entry, entry_id e0` × 3 keys; `one tank-less entry, entry_id e0, house_thermal_mass`; mixed `entry_id e0` × 3; mixed `entry_id e1, house_thermal_mass`; and the two zone `entry_id` rows). Every row without `entry_id` passes, including each single-entry row and each mixed row. So a call that does not name an entry behaves exactly as before this round.
- Production at merge base 0f62c9d2cc: `26 of 600 FEATURE CHECKS (surface) FAILED`. The single-tank-entry rows without `entry_id` pass, as do the non-hot-water rows and the zone rows without `entry_id`. So a one-entry tank install behaves as on main. The failures are the 8 tank-less refusal rows of round 1 (main drops the keys; this PR refuses), the `entry_id` rows, and the hot-water rows that differ from main by design.
- Head: `ALL 600 FEATURE CHECKS (surface) PASSED`. `tests/boost_duration.py`: `ALL 72 BOOST DURATION CHECKS PASSED`.

D12 combination matrix. Axes reached: DHW (the check reads `has_hot_water`) and the control surface's routing (`entry_id`). The two-zone axis is reached through the zone refusals, which now read `targets`. Every other axis is unread by the changed lines. Each cell is a `R.check` in `tests/features_surface.py`, section "set_thermal_parameters on an install with no hot water (carry 0)":

| install | `entry_id` | `dhw_windows` | `dhw_tank_volume` | `house_thermal_mass` |
|---|---|---|---|---|
| one tank entry | none (null control) | stored on e0 | stored on e0 | stored on e0 |
| one tank entry | e0 | stored on e0 | stored on e0 | stored on e0 |
| one tank-less entry | none | refused naming e0, nothing stored, still off | same | stored on e0 |
| one tank-less entry | e0 | refused naming e0, nothing stored, still off | same | stored on e0 |
| tank e0 + tank-less e1 | none | refused naming e1, nothing stored on either | same | stored on both |
| tank e0 + tank-less e1 | e0 | stored on e0 only | stored on e0 only | stored on e0 only |
| tank e0 + tank-less e1 | e1 | refused naming e1, nothing stored | same | stored on e1 only |

| install (zones) | `entry_id` | `house_thermal_mass` | `upper_floor_thermal_mass` |
|---|---|---|---|
| one-zone e0 (`two_zone_mode: off`) + two-zone e1 | none | refused (`..._house_field_two_zone`), nothing stored | refused (`..._zone_field_one_zone`), nothing stored |
| same | e0 / e1 respectively | stored on e0 only | stored on e1 only |

Round 1's rows stay in place: absent by presence and by the switch × each key, alone and beside `house_thermal_mass`; a tank and a combi store storing each key as sent. In each "stored" cell the stored options also hold no `entry_id`.

Goldens: no golden fixture reads a service call, and the changed lines are in the service glue only.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_surface.py` at the head: `ALL 600 FEATURE CHECKS (surface) PASSED`. The rule behind 600: round 1's 576, minus its one mixed row, plus 21 routing rows (7 routes × 3 keys) and 4 zone rows.
- Scoped gate: `D=$(mktemp -d); python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` printed `MODE: SCOPED -- 21 script(s) run, 19 scoped out.` Under the owner's scoped-only ruling, run here with `PYTHONPATH=tests/hastub`: `features_surface` `ALL 600 FEATURE CHECKS (surface) PASSED`; `boost_duration` `ALL 72 BOOST DURATION CHECKS PASSED`; `entities` `ALL 2926 ENTITY CHECKS PASSED`; `config_flow_steps` `ALL 767 checks PASSED`; `typing_ruler` `ALL 12 typing-ruler source checks PASSED`; `finite_boundary` `ALL 129 FINITE BOUNDARY CHECKS PASSED`; `doc_claims` read `1 of 461 checks FAILED` at ff0cd3f1cc (the comment ratchet: two new matrix comment sentences over 40 words) and `ALL 461 checks PASSED` after the comment split, the null control being the same command one commit apart. The rest of `scope.run` is left to CI, which is the authority.
- Red repair at c3204f785e, each run with `PYTHONPATH=tests/hastub`:
  - `tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`, leaving the tree clean.
  - `tests/case_select.py run tests/features.py --sample`: `ALL 6462 FEATURE CHECKS PASSED`, read at f6825c0c6f; the second commit touches only `README.md`.
  - `tests/doc_claims.py`: `ALL 461 checks PASSED`.
  - `tests/case_select.py run tests/entities.py --sample`: `ALL 2926 ENTITY CHECKS PASSED`.
  - `wc -l tests/features.py`: 106383, unchanged.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tools/audit/archscore/score.py --diff 0f62c9d2cc74fede129f514a484e58f5d0f5da92`: `Architecture score: dS +0.0000 NULL`.
- `vacuous_probe.py --head HEAD --base 0f62c9d2cc --body <this body>`: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0 (5 line revert(s), 0 hand-owed)`
- `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <this body>` (scoped, the owner's ruling) at c3204f785e: `rc=0`, with `STRUCTURE RATCHET PASSED` (merged with origin/main) and `CI PREDICT: no closures, fast, governance or instrument red predicted`.

## Red checks

- `tests / fast (3.14)` at daa0d633b1, job 148285585695 (`tests / fast (3.14, 3/4)`): `tests/harness_headers.py` failed on `dev/audit/rounds/round4/D6/claims.py`, with header 123/0 against printed 121/2 and the committed output left modified. INTRODUCED: 5fd659c38e added an optional `entry_id` to `set_thermal_parameters`. C18 (the 31-field literal) read measured=32. C20 ("eleven services accept an optional entry_id", read from `docs/configuration.md`) read measured=12. The claims were stale against the intended behaviour, so f6825c0c6f updates the text. `docs/configuration.md` now says twelve services take `entry_id` (optional on eleven), lists `set_thermal_parameters` among the services that write the entry's options, and counts 31 model fields plus `entry_id`. `README.md` keeps its 31-field sentence, which is true under `doc_claims`' own count of fields less `entry_id`. C18's claim text and measurement now count the schema less `entry_id`, and C20 keeps the entry_id count. `claims.json` and `claims.md` are regenerated. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` printed `claims_true=123` and `claims_false=0`, the header's values, and `PYTHONPATH=tests/hastub python3 tests/harness_headers.py` printed `ALL 112 HARNESS HEADER CHECKS PASSED` (null control: the job's 121/2 at daa0d633b1). Cheaper detector: `tests/harness_headers.py` was in this PR's scoped set (Figures, `scope.run`), but the earlier round's run predates 5fd659c38e and only `features_surface`, `boost_duration`, `entities`, `config_flow_steps`, `typing_ruler`, `finite_boundary` and `doc_claims` were re-run after it. The detector existed and was not re-run, state (b). It costs nothing new, because prepr's scoped CI predict carries it. No countermeasure.
- `tests / fast (3.14)` at daa0d633b1, job 148285585658 (`tests / fast (3.14, 2/4)`): `tests/case_select.py run tests/features.py --sample` failed at `every set_thermal_parameters field that changes state survives a restart (D1-s2-53)`. INTRODUCED: the row requires a restart value for every key of `SERVICE_SCHEMA_SET_THERMAL_PARAMS`, and 5fd659c38e added `entry_id` (32 keys against 31 values). No field lost persistence. `handle_set_thermal_params` pops `entry_id` (`services.py:902`) before `async_update_thermal_params`, so it is a routing key that changes no state, and the harness's classification was provably wrong for it. f6825c0c6f subtracts `{"entry_id"}` from the row's key set on the same line, so `tests/features.py` keeps 106383 lines. After the fix the command read `ALL 6462 FEATURE CHECKS PASSED`. With the persistence dropped the row turns red (Mutation proof). Cheaper detector: the same as above. `tests/features.py` was in scope and was not re-run after 5fd659c38e, state (b). No countermeasure.
- `tests / nightly-status`: main's nightly slow-lane red (#4183), not this PR's diff. It is outside the owed set `merge_train.py owed-reds` prints.
- `tests / mutation`: named red by `prepr.sh`'s pr-body step for this head's added `services.py` lines. At aa30313654 the check concluded success. Each site `mutant_run.py --list` draws is killed with a `PROOF` line (Mutation proof), so `mutation-autofix`'s pin commit is the repair (`ci-autofix.md`). Cheaper detector: `prepr.sh`'s own local prediction, which ran before the push; no further countermeasure.

## Unpinned sites

none: `prepr.sh`'s unpinned-sites step prints `the diff adds no unpinned mutation site`.

## Forward-carry

none

## Friction

ruling-premise: contradiction: the review's Findings item. `apply_schedule` drops hot-water keys on a tank-less entry through `_hot_water_kept`, and `set_thermal_parameters` refuses. With `entry_id` on both, the refusal is consistent with `set_boost` and gives every caller a route. Making `apply_schedule` refuse too would be the same fix in a service whose card save path (`WhatIfPanel.onSaveSchedule`) sends the default windows on every install. That would turn every card save on a tank-less install into a refusal, so it needs its own ruling and card change. It is not built here. Carry: dismissed: already put to the orchestrator in round 1's Friction and returned with the block for the same ruling; with entry_id on set_thermal_parameters the services no longer differ in reachability, only in refuse-vs-drop, which part 1 (#4118) chose for apply_schedule's card path

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

