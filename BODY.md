R11-DOCS-TRUTH-DELTA part 2: the #4355 residual on room-source presets, plus a check of every docs sentence that #4333 (two-tank coupling), #4359 (two tanks part 3 and the process view part 2) and #4374 (role slot pickers part 3) change. All three are now merged on `origin/main` (`7cb371d3e16b1708619134def3f7dd8a3f43db62`), which is merged into this head (`f69aeb170b674199549a0a15ae644079ecbb083f`).

Three-dot against `origin/main`, this branch changes 15 files: three docs (`configuration.md`, `dashboard-card.md`, `how-it-works.md`), two tests (`config_flow_steps.py`, `assistant.py`), one message string (`assistant_bad_format`) in `services.py`, `strings.json` and the six translations, `tests/closures.json` (the 5 added translation files in `tests/assistant.py`'s closure), and `dev/programme/delivery/4784.md`.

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

`f69aeb170b674199549a0a15ae644079ecbb083f`: merged `origin/main` (`7cb371d3e16b1708619134def3f7dd8a3f43db62`, which now includes merged #4333 and #4359) into `9cae25bd1af92f33b3e926f48cbf9e042c52b89c`. Conflicts resolved:
- `tests/structure_budgets.json` and `tests/mutation_ledger/killed_by/flow_lift.py/*`: took `origin/main`'s exact versions (0-line three-dot diff vs `origin/main`).
- `tests/closures.json`: kept `origin/main`'s file plus this branch's 5 translation entries in `tests/assistant.py`'s closure.
- `tests/config_flow_steps.py`: kept #4359's `origin/main` changes plus this branch's `DHW_SCREEN_ANSWERS` rename (`b04014ae76`) and room-source preset checks (`4247ba5100`, `5bfeb87ecc`).

Targeted checks re-run at `f69aeb170b`: `tests/assistant.py`, `tests/config_flow_steps.py`, `tests/closure.py no-copies`, `tests/structure.py` (`STRUCTURE RATCHET PASSED`), `tests/env_drift.py --claims-only origin/main` (`claims hygiene: origin/main ok`), and `git merge-tree --write-tree origin/main HEAD` (exit 0).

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

## Architecture score

`Architecture score: dS +0.0000 NULL` (measured on this branch's own delta `--diff c223e77c40`; three-dot against `origin/main` now changes only one error string literal in `services.py` and zero budget rows in `tests/structure_budgets.json`; CI runs `arch-score / arch-score`).

## Red checks

none (the prior stacked #4333/#4359 reds — `tests / mutation`, `tests / closures`, `tests / coverage-ratchet`, `budget-raise-gate / budget-raise-gate`, and `arch-score / arch-score` — were inherited from #4333/#4359 and cleared once those PRs merged to `origin/main` and `origin/main` was merged into this head).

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

