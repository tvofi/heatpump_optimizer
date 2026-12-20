R11-DOCS-TRUTH-DELTA part 2: the #4355 residual on room-source presets, plus a check of every docs sentence that the three open stacked product PRs change: #4333 (two-tank coupling), #4359 (two tanks part 3 and the process view part 2) and #4374 (role slot pickers part 3). Main has carried no product merge since 8eca9cb3: origin/main is 8eca9cb3 itself, and `git diff --stat 9bf2e79256 8eca9cb3 -- custom_components www README.md docs` prints nothing. The branch is built on #4359's head 37cb3cce (which carries #4333), with origin/main merged in twice, the last time at 346ae68d (#4374's merge).

after: #4359

This branch's own commits change 13 files: three docs (`configuration.md`, `dashboard-card.md`, `how-it-works.md`), two tests (`config_flow_steps.py`, `assistant.py`), and one message string, `assistant_bad_format`, in `services.py`, `strings.json` and the six translations. Enumerator: `git log --first-parent --no-merges --name-only --format= 37cb3cce..HEAD | sort -u`. The two merges of origin/main bring in the rest. The second one, after #4374 merged at 19:19Z, conflicted only on import lines. In `services.py`, #4374's `from . import setup_slots` sits beside #4359's `topology, valve_store`. In `tests/config_flow_steps.py`, this branch's `room_source` sits beside #4374's `setup_slots`. `topology._SLOTS`, which `tests/entities.py` still reads, is re-exported from `setup_slots` (`topology.py` line 64).

**Item 1: `_room_source_preset_fill` against docs/configuration.md. Fixed the docs, not the code.** Measured by three checks added to `options_room_source_steps` in `tests/config_flow_steps.py`. Each enters a value, sets the kind and reads the saved field:
- First pick (slot None to masonry, decay typed as 25): saved decay 25. The code fills only the keys missing from the submit, so a typed value is kept.
- Kind change on an active slot (masonry to stove, decay typed as 25): saved decay = `room_source.preset_defaults("stove")["decay_hours"]` (1.5), and firing energy = the stove preset. This is the `was_active or key not in cleaned` branch: every preset key is overwritten, the typed one included.
- Unchanged kind (the #4301 check, already there): the typed value stands.

The old sentence, "Picking a kind stores its preset in each empty field", was true for a first pick and false for a kind change.

Why the docs and not the code:
- The docs' literal behaviour, filling only empty fields on a kind change too, is the one-token edit that drops `was_active or`. Then a slot switched from masonry to stove would keep masonry's numbers (10 h decay, 30 kWh). Those numbers are the old kind's preset, wrong for the new kind, and the form cannot tell them apart from values the user typed. So the docs did not state the intended behaviour, and the brief's condition for a code fix is not met.
- The alternative, keeping only values changed in this save (`was_active and cleaned[key] == stored.get(key)`), is new behaviour. It is not what the docs say either: docs would still need rewriting, plus a D12 matrix and a mutation proof under `custom_components/`. Outside this part's scope.

The sentence now states the shipped behaviour: a first pick fills only empty fields and keeps a typed value; a kind change on a slot in use overwrites all of its numbers, so own numbers go in a later save.

**Item 3: #4355's Carry 6, built here.** The `suggest_settings` action (`services.handle_suggest_settings`) raises `assistant_one_source` on an empty call (`bool(answer) == bool(entity)`), yet its bad-format error said "or leave it empty to go back" in the Python fallback and in `exceptions.assistant_bad_format` in `strings.json` and all six translations. That clause is gone at all 8 sites. The flow error under `config.error.assistant_bad_format` keeps it: there an empty submit does go back. The options flow's copy never carried it. The failing check came first, in `tests/assistant.py`'s sources block: per-language markers of the clause (en "leave it empty", da "lad feltet stå tomt", de "lassen Sie das Feld leer", fi "jätä kenttä tyhjäksi", nb "la feltet stå tomt", sv "lämna fältet tomt") must be absent from the raised message and every `exceptions` text. A second check requires them present in every `config.error` text, which is the marker control. Before the fix: `FAIL ... offers no empty-to-go-back path [That reply ... or leave it empty to go back.]`, `1 of 174 assistant checks FAILED`. After: `ALL 174 assistant checks PASSED`. D12 matrix: this is a message string on a refused action, read under no install axis, so no matrix row applies; installs not setting any key are covered by `GOLDEN_MODE=drift` (Figures).

**Name collision repaired.** `prepr.sh` at 4549bfe2 refused `no-copies`: `tests/config_flow_steps.py defines 'DHW_ANSWERS', which is production's process_plant.DHW_ANSWERS`. The test constant (the wizard's hot-water screen answers) predates #4359. #4359 added the production name, so #4359's head 37cb3cce holds the same collision. The constant is renamed `DHW_SCREEN_ANSWERS` (11 uses, one file). `PYTHONPATH=tests/hastub python3 tests/closure.py no-copies` now prints `closure: no test file defines a symbol production also defines`, and `tests/config_flow_steps.py` prints ALL 1041 checks PASSED.

**Read-through: changed docs sentences in the three PRs, checked against each PR's code diff.** For #4333 and #4359 the docs are the ones on this branch; for #4374, read at its head 9325ca8d3cf7c8f97f8b1294275a4a3d093e9c66, which main merged as 346ae68d while this branch was open. Corrected here (sentence, then the code that decides it):
- how-it-works.md, **Tanks joined by pipes**. Old text: "never pushes the wood tank past the two tanks' common temperature in one step". `valve_store.coupling_flux_kw` bounds the step by `C_buf C_w/(C_buf+C_w) * lead / dt`, with `lead = charging_outlet_c(buf_c, offset_k, ceiling_c) - wood_c`. The lead is measured from the pump's outlet, which sits `offset_k` above the buffer. With a learned offset the wood tank can pass the buffer/wood common temperature by about `C_buf/(C_buf+C_w)*offset`. The sentence now names the outlet.
- dashboard-card.md, **The process view**:
  - Missing buffer: was "a header pair". `processHeaderSvg` draws one dashed rect.
  - "Anything you have not configured reads 'typical plumbing (not configured)'": the string is one legend suffix, shown while the coupling template or any part is `typical` (`processViewHtml`, `process.typical`). The sentence now says so.
  - Dashed pipes: the list of estimate sources was incomplete. `processFlows` also labels design flow ("assumed"), the radiator share for the zone split and the valve's mixing share.
  - Tiles: `processTilesHtml` leaves out the stored-heat tile without a return sensor or a store with a volume (`processStored`), and the COP tile without electrical power. Now stated.
- configuration.md, `dhw_exchanger`: the plumbing bar with **Save plumbing** is drawn only in the Process view and only for an administrator (`plumbingHtml`: `if (!isAdmin(this.host.hass) || !topo.plant) return ""`, called only in the process branch of `_setupPageHtml`). The sentence now says "the setup tab's Process view shows an administrator".

Verified true, not edited:
- #4333, configuration.md: the max-outlet row (`entry_config` `heat_pump_max_outlet_temp` default None; `config_flow` `_number(40, 85, 1, "°C")`; taper `valve_store.dhw_heat_cap_kw` used by `thermal_model.dhw_heat_kw`, `dhw_power_kw` and `dhw_added_power_kw`, which the planner, the charges and the simulation all call). Also the `tank_coupling`/`pump_inlet` values and defaults (`const.TANK_COUPLINGS`, `PUMP_INLETS`, `tanks_coupled`), "refused on every other layout" (`services.handle_apply_topology`, `PLUMBING_LAYOUT`), and the service row.
- #4333, how-it-works.md:
  - **The charging outlet**: `flow_lift.ChargeOffset.offset_k` is the median over `CHARGE_OFFSET_WINDOW`, with the prior below `FLOW_BIAS_MIN_SAMPLES`. Priors are `CHARGE_OFFSET_SPACE_PRIOR_K` 5 and `CHARGE_OFFSET_COIL_PRIOR_K` 10, and a combi store takes 5. Without a supply sensor and with no ceiling, `charge_offset_priors` returns (0, 0); `flow_meter.dhw_reference_temp` judges evidence at the observed supply.
  - **Tanks joined by pipes**, the remaining sentences: `CouplingShare.phi` needs 5 samples, and `fold_coupling` skips runs with a fire. The default share is `coupling_phi` = `c_w/(c_buf+c_w)`, and the cap is `WOOD_TANK_MAX_TEMP` 95. Energy is conserved (`_two_tank_rates` moves `q_x` from the buffer to the wood tank), and `external_heat.fire_share_of` sets the fire's share. After a restart the fire's share resets: `ExternalHeatState.fire_share` defaults to 1.0, and `store.py` keeps no `pump_origin`.
- #4359: the README process-switch sentence; `dhw_exchanger` values, default, refusal and service row (`process_plant.DHW_EXCHANGERS`, `dhw_answers_refused`); the rest of the process view: switch labels, default Setup, vessels and bands, valve symbols, house column, pipe colour, dots and reduced motion, tile order, COP only off an unguessed heat output, "—" / "not configured", sideways scroll.
- #4374: the `assign_entity` count 48. `setup_slots.ASSIGNABLE_KEYS`, the set `services.py` validates `key` against, has 42 `SLOTS` rows plus `room_source.ENTITY_ROLES`' 6 keys. Compared with the paragraph's backticked list: missing none, extra none. The architecture.md `setup_slots.py` line matches the module. No other doc states the count, and the new `ASSIGNED_ONLY` rows draw only once assigned, so no README or dashboard-card sentence changes. #4374's own docs diff carries its sentences, so this branch writes nothing for it.

Null control: docs sentences about features none of the three diffs touch are unchanged. `git diff origin/main...HEAD -- docs README.md` (three-dot) shows hunks only in the room-source paragraph, the two-tank plumbing section, the process view section and the Tanks joined by pipes paragraph. `docs/setup.md`, `docs/index.html` and `README.md` are byte-identical to 37cb3cce: `git diff --quiet 37cb3cce HEAD -- docs/setup.md docs/index.html README.md && echo UNCHANGED` prints UNCHANGED.

## Head

`cce64addd570fe0894ff35566ccbd42461b5bbd4`, measured at origin/main 93a8170c3dcef67257f9d7cf7b89527f67badcf8, stamped 2026-12-20T20:08Z. It merges #4359's stack-repaired head `abcddcff622387ebb7329bc13851b124c9509601` into the previous head `c1d3b4c870d878bc778dc71174411a8608a09f8c`; `## Stack` names the one resolution. Every figure below this paragraph was taken at earlier heads.

`c1d3b4c870d878bc778dc71174411a8608a09f8c` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

39a8584a9b0e511e7e09949e8fc9c9be2623f6f5: b04014ae766d53a6155dafa6432ff1f6e7588ccc merged with origin/main 533daacf8a04 at 38191bd9d37900c48e815c3e1e9b84baeb770a4a (2026-12-20T17:27Z), then one commit adding `tests/plant_cells.py` to `tests/entities.py`'s closure, which `ci_predict.py` predicted `UNDER-SCOPED` at 38191bd9 (`tests/plant_cells.py: read by 1 script(s) whose closure omits it (tests/entities.py)`); the entry is the union of main's and this branch's recording at c36cee9c3d. Figures below marked 2026-12-20 are re-taken at this head (prepr's run at 38191bd9 differs from it only in `tests/closures.json`: `git diff --stat 38191bd9d37900c48e815c3e1e9b84baeb770a4a 39a8584a9b0e511e7e09949e8fc9c9be2623f6f5`); the rest were taken at b04014ae and describe files this merge leaves unchanged: `git diff --stat b04014ae766d53a6155dafa6432ff1f6e7588ccc 38191bd9d37900c48e815c3e1e9b84baeb770a4a -- custom_components www README.md docs tests/config_flow_steps.py tests/assistant.py` prints nothing.

**The merge of origin/main.** Main moved from 346ae68d to 533daacf8a (#4714, #4774, #4336, #4776, #4775); `git diff --stat 346ae68de9e2 533daacf8a -- custom_components www README.md docs` prints nothing, so no docs sentence checked here changes. It conflicted only on `tests/closures.json` (the ledger driver: `recorded: both sides changed it differently`). Resolution: main's file, with this branch's recordings for `tests/card.mjs`, `tests/doc_claims.py` and `tests/features_surface.py` (main left those three unchanged since the merge base). Both sides changed `tests/entities.py`'s closure; main's entry is kept, because `derive_closures.sh --single tests/entities.py` did not finish here (Friction).

**#4359's current head.** `handoff/r11-owner-two-tank-coupling-cop-p3-rm-1219` is at 9f9ac5e1f3, past the 37cb3cce this branch carries. Its new commits after the merges are f44e331146 ("pin the A leg at the buffer top port and the exchanger return at the heat-pump inlet") and 9f9ac5e1f3, and they change only `tests/card.mjs` and `tests/features_surface.py`: `git show --stat f44e331146 9f9ac5e1f3 --format=` lists no production or docs file. The plant vocabulary already lands both legs that way, per f44e331146's message. No docs sentence in this diff describes the buffer port the A leg lands on or where the exchanger return enters: `git diff 37cb3cce316379dcf9ad06a43545fd2c86bdbae5 HEAD -- docs README.md | grep -E '^\+' | grep -i -E 'top port|mid port|inlet|exchanger return'` prints two added lines, neither about those legs: the `dhw_inlet_entity` sensor key in a configuration list, and docs/index.html's "an optional hot-water inlet coil" on the wood tank. #4359's head documents those legs nowhere either: `git diff 37cb3cce316379dcf9ad06a43545fd2c86bdbae5 9f9ac5e1f3 -- docs README.md | grep -E '^\+' | grep -i -E 'top port|mid port|exchanger return|A leg'` prints one line, a match of "a leg" inside "a legionella cycle". So nothing here needs to change for #4359's head.

## Stack

Built on #4359's head abcddcff622387ebb7329bc13851b124c9509601 (itself on #4333's final head 0965c05c02965335802b5e583626ca040d144cc1), merged after `python3 tests/env_drift.py --install-merge-driver` (`MERGE-CLAIM: already-installed`). One conflict, `tests/config_flow_steps.py`, 10 hunks: both sides had renamed the dhw form-answer table `DHW_ANSWERS` (this PR to `DHW_SCREEN_ANSWERS`, #4359 to `DHW_FORM_ANSWERS`, each to clear `closure.py no-copies` against production's `process_plant.DHW_ANSWERS`). Each hunk takes #4359's name; every non-conflicting change of this PR to the file is kept. Union check: `git diff abcddcff62 cce64addd5 -- tests/config_flow_steps.py` prints only this PR's own lines (the `room_source` import and the two `opt_building` room-source preset checks); `grep -c DHW_SCREEN_ANSWERS tests/config_flow_steps.py` prints 0. `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` in the merged tree: rc 0, `ALL 1041 checks PASSED` (#4359's head alone: `ALL 1039 checks PASSED`, per its body).
Null controls: `git merge-tree --write-tree abcddcff62 cce64addd5` and `git merge-tree --write-tree origin/main cce64addd5` each exit 0 with no conflict section; before the merge, merging #4359 into c1d3b4c870 conflicted in `tests/config_flow_steps.py`. `git diff abcddcff62 cce64addd5 --stat` lists 14 files: this PR's 13 and `tests/config_flow_steps.py`.

## Mutation proof

The added checks pin the code the docs sentence describes. Mutant, by hand, in `custom_components/heatpump_optimizer/config_flow.py` `_room_source_preset_fill`: `if was_active or key not in cleaned:` changed to `if key not in cleaned:` (the docs' old literal behaviour). `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` then printed `FAIL changing an active room-source kind writes the new preset over a typed decay  [{... 'room_source_a_decay_hours': 25.0, ... 'room_source_a_firing_kwh': 8.0 ...}]` and `1 of 1041 checks FAILED`. The first-pick and unchanged-kind checks stayed `ok`. With the line restored: `ALL 1041 checks PASSED`. Carry 6's fix: `PYTHONPATH=tests/hastub:tests:custom_components python3 tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant 'custom_components/heatpump_optimizer/services.py:1665 LINE_REVERT' --cmd 'python3 tests/assistant.py'` printed:
`PROOF custom_components/heatpump_optimizer/services.py:1665 LINE_REVERT: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit`
The translations are mutated by hand: putting de.json's `exceptions` clause back ("oder lassen Sie das Feld leer, um zurückzugehen") gives `1 of 174 assistant checks FAILED` on the same check. With the file restored, the check passes.

## Null control

At the unmodified code the three room-source checks pass (`ALL 1041 checks PASSED`). The mutant above is the perturbation that turns the kind-change check red, so the check reads the overwrite branch and not the stub. For each corrected docs sentence, the `-` line is the text at 37cb3cce; the code quoted above contradicts it.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: ALL 1041 checks PASSED at the head; 1 of 1041 FAILED under the mutant above.
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/assistant.py`: ALL 174 assistant checks PASSED at the head; 1 of 174 FAILED before the string fix and under each mutant above.
- `PYTHONPATH=tests/hastub:tests:custom_components bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/assistant.py`: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none
- At the head, with `PYTHONPATH=tests/hastub`: `tests/config_flow_steps.py` ALL 1041 checks PASSED, `tests/doc_claims.py` ALL 475 checks PASSED, `tests/typing_ruler.py` ALL 12 PASSED, `tests/finite_boundary.py` ALL 138 PASSED, `tests/features_surface.py` ALL 841 PASSED, `tests/arch_score_head.py` ALL 18 PASSED.
- `GOLDEN_MODE=drift python3 tests/golden.py`: NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main; NO STALE FIXTURE: 57.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: ALL 475 checks PASSED at the head. The prior commit's test comment failed the 40-word comment ratchet; it was split, and the check now passes.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `node tests/md_tables.mjs`: doc_swallowed_prose_lines=0, doc_orphaned_table_rows=0, doc_misrendered_lines=0.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: did not finish inside this environment's 900 s bound on the run before the comment split (no summary line printed); CI runs it.
- `HPO_PAGES_OUT=docs/img/card node tests/card_browser.mjs`: ALL BROWSER CHECKS PASSED (after `tests/plan_view.py`, which wrote the plan payload it reads). The `git status` that followed listed only health, savings and tile PNGs, with no change to `setup-dark.png`, `setup-light.png` or `pages.json`. The listed PNGs were restored to the tree's bytes: the same environment drift #4355 recorded, outside this group's files.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints MODE: SCOPED, 41 scripts. Most are the stacked #4333/#4359 product diff, which those PRs' own CI proves. This branch's own delta, `python3 tests/closure.py select --diff c223e77c40`, prints MODE: SCOPED, 23 scripts. Those run here are listed above. The rest (`block_duty`, `boost_duration`, `deployment_shape`, `env_drift`, `features`, `features_actuation`, `features_model`, `features_plan`, `harness_headers`, `manual_plan`, `plan_view`, `card.mjs`, `entities`) read the changed message string or docs only through the closure and are left to CI. plan_view ran clean before the card render.

## Raise justification

This branch raises no budget: `git log --first-parent --no-merges --format=%h 37cb3cce..HEAD -- tests/structure_budgets.json` prints nothing. Three-dot against origin/main, the diff carries #4333's raise (`class_excess_loc` 16409 -> 16440, `max_class_loc` 7439 -> 7443, `module_excess_loc` 21492 -> 21587), which #4333's body justifies and which was approved at #4333's head under mandate 7761231887 (scope all). #4359 carries it the same way.
Budgets raised: none by this branch; the three-dot raise is #4333's.
Payments tried: none owed by this branch. Its one production change is a message literal in `services.py` and seven JSON string values, and it moves no row: `python3 tests/structure.py` reads STRUCTURE RATCHET PASSED at the head.
Architecture score: dS -0.0017 WORSENS

## Architecture score

`python3 tools/audit/archscore/score.py --diff origin/main` at the head: `Architecture score: dS -0.0017 WORSENS (inadmissible: coord_footprint 2518->2521)`. That is #4333's `coord_footprint` rise, answered in #4333's body under mandate 7761231887, and #4359 carries the same figure. Measured against the merge commit of origin/main into 37cb3cce, which excludes the stacked PRs: `python3 tools/audit/archscore/score.py --diff c223e77c40` prints `Architecture score: dS +0.0000 NULL`.

## Unpinned sites

Each site below is a line #4333 or #4359 adds, which this branch carries as its base: none is in this branch's own commits. The only production line those commits change is `services.py:1665`, pinned by `tests/assistant.py` (Mutation proof). Each is pinned by `mutation-autofix` on #4333 or #4359, whose lane mutates `custom_components/`. The keys come from `prepr.sh` step 7d at 4549bfe2. Carry: dismissed: owned by #4333 and #4359

- `custom_components/heatpump_optimizer/coordinator.py:4551 CLAMP_DROP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/coordinator.py:5349 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/coordinator.py:977 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/coordinator.py:980 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/coordinator.py:980 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/coordinator.py:997 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/coordinator.py:997 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/dhw_planner.py:1415 CLAMP_DROP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/dhw_planner.py:1453 CLAMP_DROP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/dhw_planner.py:1745 CLAMP_DROP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/dhw_planner.py:1758 CLAMP_DROP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/external_heat.py:176 CMP_BOUND*2`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/external_heat.py:176 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/external_heat.py:178 CLAMP_DROP*2`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/external_heat.py:178 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/external_heat.py:183 CLAMP_DROP*2`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/external_heat.py:183 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/external_heat.py:183 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/external_heat.py:279 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/external_heat.py:279 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/external_heat.py:293 CMP_BOUND*2`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/external_heat.py:293 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/external_heat.py:297 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/external_heat.py:300 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/external_heat.py:43 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:132 CONST`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:138 CONST`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:139 CONST`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:142 CONST`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:144 CONST`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:154 BOOLOP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:154 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:173 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:175 BOOLOP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:175 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:175 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:177 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:177 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:183 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:185 CLAMP_DROP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:185 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:189 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:198 CMP_BOUND*2`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:209 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:212 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:212 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:214 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:225 BOOLOP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:225 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:233 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:237 CONST`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:256 BOOLOP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:257 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:260 CMP_BOUND*2`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:260 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:263 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:267 BOOLOP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:267 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:268 CLAMP_DROP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:272 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:272 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:274 CLAMP_DROP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:274 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:278 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:286 CMP_BOUND*2`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:286 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:425 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:427 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:427 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:428 BOOLOP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:428 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:428 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:430 CMP_BOUND*2`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:443 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:443 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:459 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:46 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:461 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:463 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_lift.py:465 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_meter.py:351 BOOLOP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_meter.py:351 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/flow_meter.py:353 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/optimizer.py:1244 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/process_plant.py:313 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:2271 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:2535 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:2616 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:2618 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:2694 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:2705 CLAMP_DROP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:2705 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:2712 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:2719 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:2720 CLAMP_DROP*2`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:2721 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:3400 BOOLOP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:3400 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:3658 BOOLOP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:3658 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:3658 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:3659 CLAMP_DROP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:3660 CLAMP_DROP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:3716 BOOLOP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:4384 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/thermal_model.py:4484 BOOLOP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:105 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:118 BOOLOP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:118 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:120 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:124 CLAMP_DROP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:136 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:136 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:138 CLAMP_DROP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:138 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:38 CONST`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:46 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:46 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:49 CLAMP_DROP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:49 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:55 CONST`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:70 CMP_BOUND`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:75 BOOLOP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:75 GUARD_OFF`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:76 CLAMP_DROP*2`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:77 CLAMP_DROP*3`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:77 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:83 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:96 BOOLOP`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.
- `custom_components/heatpump_optimizer/valve_store.py:96 RETURN_DEL`: #4333/#4359's added line, pinned by `mutation-autofix` on that pull request.

## Red checks

- `tests / mutation`: predicted red by `prepr.sh` (ci_predict's mutation arm), for the 131 sites under `## Unpinned sites`. All are #4333's and #4359's added lines, which this branch carries as its base. `mutation-autofix` pins them on those pull requests, and they clear here once #4359 merges and this branch merges main. The detector was the cheapest there is: prepr predicted the red before any push. No new countermeasure.
- `tests / closures`: red at 37cb3cce (#4359's head, run 50520701597) and fda138fb (#4359), both ancestors of 37cb3cce, which this branch is built on (`git merge-base --is-ancestor <sha> 37cb3cce`). No red at this head's own commits: the per-commit walk `gh api repos/tvofi/heatpump_optimizer/commits/<sha>/check-runs` over `git rev-list 533daacf8a..39a8584a` names only those two. Cause, from job 155886261522's log: `COPY-CLAIMED: tests/config_flow_steps.py defines 'DHW_ANSWERS', which is production's process_plant.DHW_ANSWERS`. This branch repaired it in b04014ae76 ("config_flow_steps' hot-water screen answers renamed DHW_SCREEN_ANSWERS"; `git log -S DHW_ANSWERS 533daacf8a..39a8584a -- tests/config_flow_steps.py`). At this head, `python3 tests/closure.py no-copies` prints `closure: no test file defines a symbol production also defines`, rc 0. Cheaper detector: `closure.py no-copies` runs locally in about a second and already exists; #4359's red is that PR's to answer, and this branch ran it before push. No new countermeasure.
- `tests / coverage-ratchet`: red at 37cb3cce, fda138fb, b6ef3c1a, 9b06298b, 603a640f, 5902606f and 8418b03f, every one an ancestor of 37cb3cce (#4333/#4359), none of this branch's own commits. Cause, from job 155899604753 (37cb3cce) and 155876616021 (fda138fb): `1 module(s) below the 95.0 % per-module floor: flow_lift.py 94.21 %`. `flow_lift.py` gains 230 lines three-dot (`git diff --stat 533daacf8a...39a8584a -- custom_components/heatpump_optimizer/flow_lift.py`), every commit #4333's (`git log 533daacf8a..39a8584a -- .../flow_lift.py`: 10c16c18de to 2f5c18976e). This branch touches neither the file nor its tests' coverage of it: `git log --first-parent --no-merges 37cb3cce..39a8584a -- custom_components/heatpump_optimizer/flow_lift.py` prints nothing. Not re-measured at this head (no local coverage run); it clears here when #4333 covers the module and this branch merges main. Cheaper detector: the per-module floor needs the coverage job's full-suite trace, so the gate that caught it is the cheapest; the finding is #4333's. No countermeasure.
- `budget-raise-gate / budget-raise-gate`: red at 37cb3cce, fda138fb, b0f70b60, b6ef3c1a, 9b06298b and 603a640f, all ancestors of 37cb3cce; predicted red here by `prepr.sh --body-check`. The raising commits are #4333's: edd9c9e6cf (charging law, mandate 7761231887), 20e840de73 (EntryConfig fields, mandate 7761231887) and 0b70558a09 (re-record of `class_excess_loc`, `max_class_loc`, `module_excess_loc`, allow-regression), per `git log 533daacf8a..39a8584a -- tests/structure_budgets.json`. Cause: `tests/structure_budgets.json` at this head raises `class_excess_loc`, `max_class_loc` and `module_excess_loc` over origin/main (`git diff origin/main HEAD -- tests/structure_budgets.json`). Those raises are #4333's and #4359's, which this branch carries as its base. No commit of this branch touches the file: `git log --first-parent --no-merges --format=%h 37cb3cce..HEAD -- tests/structure_budgets.json` prints nothing. The gate stays red until the owner approves the raise at a head carrying it, which is decision 0013's design, and it clears here once #4359 merges and this branch merges main. There is no cheaper detector: the gate is the owner's approval itself, and prepr predicted it before any push.
- `arch-score / arch-score`: predicted red by `prepr.sh --body-check`. Cause: `python3 tools/audit/archscore/score.py --diff origin/main` reads `dS -0.0017 WORSENS (inadmissible: coord_footprint 2518->2521)` (## Architecture score), #4333's `coord_footprint` rise, which this branch carries as its base and which #4333's body answers under mandate 7761231887. This branch's own delta reads `dS +0.0000 NULL` (`--diff c223e77c40`). It clears here once #4333 and #4359 merge and this branch merges main. No cheaper detector: the score is a local one-command run, and prepr predicted the red before any push.

## Forward-carry

- #4355's Carry 5 (re-render `docs/img/card/setup-{dark,light}.png` after #4333): re-rendered from the card at this head and byte-identical, so there is nothing to recapture (Figures, card_browser line). Carry: dismissed: re-rendered byte-identical at this head
- #4355's Carry 6 (the `suggest_settings` action's `assistant_bad_format` text offered "leave it empty to go back") is built in this PR, item 3 above. `carry_audit.py check` refused routing it to this carries-open group; no live group owns `strings.json`'s seam, so the producing group keeps the fix. Carry: dismissed: built in this PR
- #4355's carries 1 to 4 (#4333's max-outlet row, The charging outlet, the two-tank plumbing table and service row, Tanks joined by pipes) are discharged above: verified, and the one false sentence is corrected. Carry: dismissed: discharged in this PR
- #4374 merged during this part (346ae68d, 19:19Z). Its docs sentences (the 48-key `assign_entity` paragraph and the architecture.md `setup_slots.py` line) are on main and merged into this head, verified true above. This branch writes none for it, so there is nothing to carry. Carry: dismissed: #4374 merged with true docs

## Friction

- dev/governance/roles/fixer.md: cost: one full `prepr.sh` run takes 2871 s here (its `PRE-PR` line at 4549bfe2, with `PREPR_SKIP_CLOSURES=1`). That run refused `no-copies`, the body (`mutation` red unnamed) and `## Unpinned sites`, and a second full run could not finish before the 21:00Z deadline. All three are repaired at this head. `closure.py no-copies` and `prepr.sh --body-check` (`PR-BODY: 0 error(s)`) were re-run alone; the full run was not repeated, and the train re-proves the head. Carry: dismissed: the train re-proves the head

- dev/governance/rules/gate-scoping.md: cost: `tests/derive_closures.sh` `--single tests/entities.py` ran 30 min here and was terminated at its heavy-slot lease expiry (`expires_at=2026-12-20T17:25:07`, no `exit=` line), so `tests/closures.json` keeps main's entities.py entry and `closures-autofix` re-records it on the pull request; prepr ran with `PREPR_SKIP_CLOSURES=1`. Carry: dismissed: closures-autofix covers the pull request
- dev/governance/roles/fixer.md: cost: `PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` at 38191bd9 took 2886 s (`PRE-PR: 38191bd9d37900c48e815c3e1e9b84baeb770a4a ... rc=1 elapsed=2886s`), past this part's 75-minute bound, and refused three steps: `ci predict` (pr-contract: the Friction id `tests/derive_closures.sh` named no policy file; tests / closures: `UNDER-SCOPED tests/plant_cells.py`), `pr-body` (`arch-score` red unnamed) and `unpinned sites` (11 sites' multiplicities). All are repaired at 39a8584a and each refusing step was re-run alone there: `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main --body <body>` exits 0 with `CI PREDICT: no closures, fast, governance or instrument red predicted against 533daacf8a3c`, and `tools/pr/prepr.sh --body-check` prints `PR-BODY: 0 error(s)`. The full run was not repeated; the train re-proves the head. Carry: dismissed: the train re-proves the head

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

