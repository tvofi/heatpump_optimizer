R11-SEAM-product-text, part 1 of 1: carries 0 to 6. User-facing text now matches what the code does at the merge base. Carries 0, 1 and 3 are already closed at the base, each re-measured below with its control. Carries 2, 4, 5 and 6 are built here. Closes the #3798 remainder.

- **Carry 2** (`services.py`, item e1337980): the window refusals (`_windows_refused`, reached from `apply_schedule`, `set_thermal_parameters` and `simulate_plan`) and the manual-plan refusal already raised with a translation key. Their untranslated fallback still spliced the exception's English (`f"Invalid time window: {err}"`, `str(err)`). That fallback is now the key's own catalogue English, filled from the key's placeholders. `_english` reads the `exceptions` block of the shipped `translations/en.json` once, at import (outside the event loop). An unknown key or an unfilled placeholder falls back to the key itself. `_windows_refused` takes `reason` and `token` alone, so its four callers no longer each build a message. This keeps `tests/entities.py`'s rule that a keyed raise falls back to the English its catalogue message states: that rule refused the first cut of this diff, a field-built string `Invalid time window '25' (invalid_hour)`.
- **Carry 4** (item 0240ce36): where `buffer.is_store` is false, `describe_setup` labels the buffer probe "System water temperature" and `render_text_summary` heads the tank line "System water". The card's layout editor (`placeLabel`/`edgeLabel`) names the place `setup.box_system_water`, and the health page names the probe "System water temperature sensor" (`HEALTH_INPUT_BY_ROLE.buffer_tank_temp_entity`, in en, sv and de). This is the rule the card's box title follows (R11 D12 G6).
- **Carry 5**: the two catalog layouts whose text names a floor by its emitter (`valve_upper_direct_slab`: "the radiators" and "the slab"; `slab_shunt`: "the slab") are re-worded per install by `_layouts_for`. When an install's answer contradicts one of those names (upper `floor`, or lower `radiators`), the layout takes positional text instead: "Valve on the upper floor, lower floor fed direct", "Separate lower floor shunt", with their descriptions and requirement, in en, sv and de. The answers are read through `_zone_emitters(config, two_zone=True)`, so a one-zone install's answer means the same thing as it does on two zones.
- **Carry 6**: the health page names the floor-loop return probe by the published lower answer (`zone_emitters.lower_zone`), as the diagram's slot does: radiators give "Radiator loop return temperature sensor" and floor gives the old floor-heating label, both in all three languages. A static options-flow field label cannot read the answer, so the label and its description now name both loops ("Floor or radiator loop return temperature sensor"). The no-answer health label is that options-flow label, which UX-HEALTH A holds equal. `docs/configuration.md` follows.

Alternatives and why they lost:
- Carry 2: a per-reason English table in `services.py`. Rejected because it duplicates the catalogue a second time.
- Carry 2: passing no message at all. Rejected because `tests/entities.py`'s fallback rule requires one.
- Carry 6: a radiator health label with the old options-flow label. Rejected because the config flow would still name floor heating on a radiator install.
- `describe_setup` raised `functions_cc_over_15` by one in the first cut. That was paid, not raised: the slot-label overrides moved to `_slot_labels`, and the install's catalog wording moved to `_layouts_for` (`dataclass_replace` per layout). `tests/structure.py` now reads `functions_cc_over_15 25 <= 25`.
- Carry 5: a per-combination wording table. Rejected because it multiplies strings without giving any extra fact.
- Carry 4: the options-flow buffer field is left as it is. It names the vessel that is installed, which stays true whatever its modelled role.

## Head

`025f949d486356b58fa459ba32a3ab26a62102b7` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`025f949d486356b58fa459ba32a3ab26a62102b7` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

`c38f2f05eb18ba3c0c7a7e012467fe7f2c88ad47`, measured on merge base `2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe` (origin/main at `2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe`, `2026-12-09T04:23:51Z`).

This pass (red repair) changes the body only: origin/main at `436c55a4913155fc251a3926521774a4dda3fc29`, `git merge-tree --write-tree origin/main HEAD` reports no conflict, checks read 2026-12-09.

## Mutation proof

Each line below is a `mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant '<m>' --cmd '<check>'` `PROOF` line. The check for every mutant is `env PYTHONPATH=tests/hastub python3 tests/features_surface.py`.

```
PROOF custom_components/heatpump_optimizer/services.py:475 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/services.py:537 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/services.py:900 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/services.py:1193 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/services.py:1365 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/services.py:465 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/services.py:463 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/services.py:492 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/services.py:450 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/topology.py:31 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/topology.py:798 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/topology.py:570 CONST_SWAP: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/topology.py:582 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/topology.py:596 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/topology.py:598 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
```

`topology.py:594 GUARD_OFF` is the floor-loop radiator label: `describe_setup`'s base `labels` IfExp, moved into `_slot_labels`, with no change in behaviour. `features_surface.py` does not kill it (`SURVIVED`). The existing check `zone emitters: the floor-loop return slot is named by the lower answer (96 rows)` in `tests/features_model.py` does kill it, but the probe reports that kill as `VACUOUS ... rule A: killed by tests/features_model.py, none of which the diff added or changed`. That is expected, because the line is moved, not new: the behaviour is pinned by the check that pinned it at the base.

The card lines (`placeLabel`'s `is_store` gate, `HEALTH_INPUT_BY_ROLE`) are mutated by hand, because `prepr.sh`'s draw takes only `.py` lines:
- `if (id === "buffer_tank" && topo && ...) {` changed to `if (false) {` gives `node tests/card.mjs` rc=1, `FAIL a buffer that is not a store is named the system water in the layout editor`.
- `buffer_tank_temp_entity: (topo) => (topo && topo.buffer && topo.buffer.is_store === false` changed to `(false` gives rc=1, `FAIL a buffer that is not a store names its probe the system water on the health page; a store keeps the options flow's label`.
- `const k = HEALTH_INPUT_BY_ROLE[key] && ... || \`health.input_${key}\`;` changed to `const k = \`health.input_${key}\`;` gives rc=1, `FAIL the floor-loop return probe's health label is named by the lower answer (8 rows)`.

## Null control

- **Carry 2:** with base `services.py` restored, all 6 new fallback rows in `tests/features_surface.py` fail. For example: `message="Invalid time window: Invalid hour in '25'" cause="Invalid hour in '25'"` and `message="slot end '2030-06-01T09:00:00' is not after its start ..."`.
- **Carry 5:** rows whose answers agree with the emitter names, or give none, carry a catalog byte-identical to that of an install with no answers. This is the check `layout catalog: agreeing or absent answers keep the catalog byte-identical`, run over the 96-row matrix.
- **Carry 4:** a store keeps "Buffer tank" or "Heat pump tank", and the card's `placeLabel` keeps `places.buffer_tank` for a store, a description without a buffer, or `{}`.
- **Carry 6:** with no answer, an invalid answer or no topology, the health label is the options flow's own label.
- **Goldens:** see `## Figures`. Installs whose buffer is not a store change text only.

D12 combination matrix, over the axes this diff reaches. Each row is tested by the named check.

| axis | rows | check |
|---|---|---|
| zones x upper answer x lower answer (floor, radiators, none, invalid) x language | 96 | `layout catalog: each emitter-named layout is named by the answers (96 rows)`, `...names no emitter`, `...byte-identical` |
| buffer store or not x mixing valve none/manual x one or two modelled tanks x language | 24 | `buffer: the slot and the summary heading name the buffer by its modelled role (24 rows, both store answers reached)` |
| lower answer (floor, radiators, none, invalid) x topology published or not | 8 | `the floor-loop return probe's health label is named by the lower answer (8 rows)` |
| buffer store / not / absent, layout-editor place and edge, and the health page's buffer probe label | 7 | `a buffer that is not a store is named the system water ...`, `... keeps the place's own name (null control)` |
| refusal route (apply_schedule dhw and quiet, set_thermal_parameters dhw and quiet, simulate_plan dhw, apply_manual_plan) | 6 | `<service> <field>: the refusal's untranslated fallback is built from its key's fields ...` |

Axes not reached, because no changed line reads them: DHW, secondary heat beyond the two-tank heading row, cooling, the control surface, and each optional sensor's presence. A probe's label does not depend on whether an entity is assigned (`_slot_lines` prints the label either way).

## Figures

- **Carry 0**, re-measured at the merge base. Command: `git grep -n "Hot water needed now\|Charging the tank while electricity is cheap" -- custom_components/`. Result: no hit. The card's three hot-water labels (`reasons.dhw_window`, `reasons.dhw_ready`, `reasons.dhw_preheat`) say "inside a hot water window", "ready for a demand window" and "outside the hot water windows". `classify_dhw_steps` reads exactly these: `in_window`, `ready_temps` and the remainder. Null control: a label stating only what the classifier reads is not a finding. Closed at the base, nothing built.
- **Carry 1**, re-measured at the merge base. Doubling `APPLY_CLOCK_SKEW_MS` (`= 2 * PLAN_STEP_MS`) and running `node tests/card.mjs` after `tests/plan_view.py` gives exit 1 with `FAIL a run starting two steps before the window is sent (#3636)` (`tests/card.mjs`). Null control: the unmutated base passes `ALL CARD CHECKS PASSED`, including `a run starting within one step of the window is held back for clock skew (#3636)`. Closed at the base, nothing built.
- **Carry 3**, re-measured at the merge base. Command: `python3 -c` printing line 1379 of `strings.json` and `translations/{en,sv,de}.json`. Each reads "a charge already under way at the current step is kept" ("redan pågår", "bereits läuft"). `dhw_start.drop_unstartable` keeps a first-step run only while `charge_running`. The text names the same condition. Closed at the base, nothing built.
- **Carry 2** census. Rule: lines of `services.py` matching `str\((err|error|exc)\)|\{(err|error|exc)[}!:\[]|error\[len`.
  - At the base, 7 lines: 471, 495, 516, 879, 1172, 1344 and 1467. Line 495 is a key selector, not text. Line 1467 goes only to `_LOGGER.warning` and is the null control (not user-facing).
  - At the head, 2 lines: 514, the key selector, and 1488, the log line.
  - The brief's figure of 8 sites was carried from the sweep note, whose line numbers are stale. This rule is the one that enumerates them at the base.
- **Scoped gate.** `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` prints `MODE: SCOPED -- 31 script(s) run, 9 scoped out`. Each script in `scope.run` was run with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift`, except `tests/stress.py`, which is left to CI's mutation check. Results: all 30 run scripts exit 0 at this head. `tests/typing_ruler.py` first read `by_code[arg-type] did not grow  [recorded 0, measured 1 (+1)]`, from `dataclass_replace(layout, **dict(...))`. The fix was the explicit fields of `_positional`, after which the script exits 0. After the last commit, which touched only `_positional` and the card, the scripts it reaches were re-run at the head: `typing_ruler`, `entities`, `doc_claims`, `structure`, `golden`, `plan_view`, `card.mjs`, `card_drift.mjs`, `features_surface` and `frontend`. All exit 0.
- **Goldens.** `GOLDEN_MODE=drift python3 tests/golden.py` on the first cut printed `5 UNCLAIMED DRIFT(S) vs origin/main`. Each was 2 leaves, `sensors.{dhw,space}_heating_plan.extra_state_attributes.setup_topology.slots[12 or 14].label`, from 'Buffer tank temperature' to 'System water temperature', in `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal` and `coord_two_zone`. Each of these installs has a default buffer that is not a store. All five are claimed in `tests/golden/claimed_drift.txt` with that direction. After the claims the run prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE`. No plan value moved.
- **Architecture score.** `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)` prints `Architecture score: dS +0.0000 NULL`.

## Red checks

Read at head `025f949d486356b58fa459ba32a3ab26a62102b7` on 2026-12-09 from the check-runs listing and each job log; owed set from `python3 tools/audit/seat/merge_train.py owed-reds`.

- `gate` (run 48255000823, job 148189386944): INHERITED. Its only line is `FAIL pr-contract / pr-contract: failure (run 48251934155)`; it reads no other red and clears when `pr-contract` does.
- `pr-contract / pr-contract` (run 48251934155, attempt 3 job 148166272204 and the rerun, attempt 4 job 148180940822): INHERITED, not from this diff. Both fail at step `Wait for code scanning and list its open alerts` with `FAIL closed: this run's codeql jobs were not listed finished after 600 s`; the body check (step `Check the body against the contract`) is skipped behind it. Cause: `tools/ci/codescan_wait.py`'s `carried_over()` on main treats a job a partial re-run carries over as one with no `steps` key, and GitHub now lists those three codeql jobs with `steps: []` (key present, empty), so `settled()` never reads them settled. Measured: main's `settled()` over the attempt-4 job listing reads `False` (legs `[]`); the control, the same listing with the `steps` key removed, reads `True`; the attempt-2 listing (fresh jobs, 13 step rows each) reads `True`. The check source is restored from the base commit, so no edit in this pull request reaches it. Clears on a run whose codeql jobs run in the same attempt (a re-run of all jobs, or a head move), not on a re-run of failed jobs. Cheaper detector: none in this diff's scope; the defect is a changed upstream listing shape (process state (d)), which a self-test fixture cannot notice. Its destination is a question to the orchestrator: no receivable roster group owns `tools/ci/codescan_wait.py` (R11-GH-READ-PRCONTRACT-WIRE, owner of #2731, is `deferred`; R11-INTAKE-R10-RESIDUE is `done`).
- `tests / closures` (job 148091220601, at `7dcfee6a90`): INTRODUCED. `services.py` now reads `translations/en.json` at import (`_english`), so `UNDER-SCOPED: tests/manual_plan.py really reads 1 file(s) the committed closure does not list: custom_components/heatpump_optimizer/translations/en.json` (3 closures stale). Repaired by closures-autofix in `025f949d48` (`ci: re-record closures`, en.json added to three closures). Cheaper detector: `prepr.sh`'s closures step predicts it, but runs skipped (`PREPR_SKIP_CLOSURES=1`) under the owner's scoped-prepr ruling, and closures-autofix repairs it on the pull request (`ci-autofix.md`); none further owed.
- `tests / mutation` (job 148064223032, at `c9211d86a3`): INTRODUCED, now green. The 5 `ADDED UNPINNED` sites were pinned by mutation-autofix in `7dcfee6a90` (`ci: pin killed mutants`, five `tests/mutation_ledger/killed_by/topology.py/` entries); at the head job 148180861117 reads `0 survivor(s) of 3 evaluated = 0.0%, cap 20.0%` and `MUTATION TABLE PASSED`. Cheaper detector: `prepr.sh`'s unpinned-sites step predicted it before the push; none further owed.
- `tests / nightly-status` (job 148180775433): not in the owed set; it grades main's nightly slow lane (the replay `cycle_cost` red that open #4183 repairs), not this diff.

## Unpinned sites

All five sites are pinned in the ledger by mutation-autofix's `7dcfee6a90`; each mutant is also killed as follows:
- `custom_components/heatpump_optimizer/topology.py:574 BOOLOP` (`contradicted and` changed to `or` in `_layouts_for`): mutated by hand, `tests/features_surface.py` rc=1, `KeyError: 'no_valve'`.
- `custom_components/heatpump_optimizer/topology.py:582 RETURN_DEL` (`_positional`'s return): `PROOF ... killed by tests/features_surface.py` (`## Mutation proof`).
- `custom_components/heatpump_optimizer/topology.py:594 GUARD_OFF` (the floor-loop radiator label, moved from `describe_setup`): killed by the existing `tests/features_model.py` check `zone emitters: the floor-loop return slot is named by the lower answer (96 rows)`, which the probe reports as rule A because that check is unchanged.
- `custom_components/heatpump_optimizer/topology.py:596 GUARD_OFF` (the buffer is not a store): `PROOF ... killed by tests/features_surface.py`.
- `custom_components/heatpump_optimizer/topology.py:598 RETURN_DEL` (`_slot_labels`' return): `PROOF ... killed by tests/features_surface.py`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


