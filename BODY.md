R12-MOVE-M4-OPTIONS-SCHEMA, second refresh: the refreshed head merged with the zone-group editor's repaired head. No behaviour of this group changes. Findings D4-s2-01, D17-s1-05, D4-s2-05. Design `design/r12-move-m4-options-schema` at 843b3cb9, approved at 12c389e1.

stacked on 3c0fa55666cd8d087458a947e388cb49fca6c7be (`handoff/r12-fix-nzone-config-flow-r3`), which holds batch D's 8846b9404fddc30afd8907abf46436edc0d83bc1.

## The refresh

**Not a finished handoff: the whole stack conflicts with main at 638ef80f, so `body_push.sh` refuses this body (PREDICTOR) and keeps it on `handoff-wip/`. The code head is published. The stack's merge of main comes first.**

- Merge commit: d802c2075ef75e6b29db94c840bf29dded2b6eac, of 3fa3a388d73215e57d6bd0f3cd311e28dd96b8ee (this group, first refresh) and 3c0fa55666cd8d087458a947e388cb49fca6c7be. It is the only commit after 3fa3a388.
- Conflicts: none. Git merged every file, and nothing was edited by hand. The budget driver was not called: the editor's new commits leave `tests/structure_budgets.json` alone.
- The merge adds the editor's change and nothing else: the patch-id of 8ddde99a..3c0fa556 equals that of 3fa3a388..HEAD, and the patch-id of 8ddde99a..3fa3a388 equals that of 3c0fa556..HEAD. `config_flow.py` is byte for byte 3fa3a388's.
- `tests/structure.py` reads what the file records: `class_excess_loc` 15449 and `module_excess_loc` 19922. The parents read 15449 and 19922 (this group), 15453 and 19922 (the editor). No budget is raised.
- `docs/architecture.md`: the first refresh dropped the second, older `zone_learning.py` line, and it stays dropped.

### What ran on the merge commit, with its exit code

- The three the refresh names: `tests/structure.py` 0, `tests/entities.py` 1, `tests/features_surface.py` 0.
- The group's own: `tests/config_flow_steps.py` 0, `tests/features.py` 0, `tests/assistant.py` 0, `tests/golden.py --only config_flow` 0, `tests/doc_claims.py` 0.
- The other scripts the merge's diff reaches beside either parent: `tests/golden.py` 0, `tests/env_drift.py --all 3fa3a388` 0, `tests/harness_headers.py` 1, `tests/typing_ruler.py` 1, `tests/features_dhw.py` 1, `tests/features_plan.py` 1, `tests/card_drift.mjs` 1, `tests/features_actuation.py` 0, `tests/features_cycle.py` 0, `tests/features_inputs.py` 0, `tests/features_model.py` 0, `tests/optimality.py` 0, `tests/manual_plan.py` 0, `tests/debug_collect.py` 0, `tests/deployment_shape.py` 0, `tests/block_duty.py` 0, `tests/class_ratchet.py` 0, `tests/boost_duration.py` 0, `tests/finite_boundary.py` 0, `tests/backtest.py` 0, `tests/edge.py` 0, `tests/guard_pins.py` 0, `tests/plan_view.py` 0, `tests/solar_alignment.py` 0, `tests/boost_drift_replay.py` 0, `tests/wood_advisor.py` 0, `tests/validate.py` 0, `tests/md_tables.mjs` 0, `tests/cycle_lane.py` 0, `tests/arch_score_head.py` 0, `tests/card.mjs` 0.
- `tools/pr/ci_predict.py --base origin/main` 1: the conflict with main, one predicted red. It names no stale ledger pin.
- `## Red checks` compares each script that exits 1 with the parents. `tests/stress.py` is left to CI.
- `tests/env_drift.py --all 3fa3a388`: no scenario moves beside this group's previous head.

### Found, not changed

This group's reviewed head breaks an audit harness, and its handoff left that script to CI. `dev/audit/rounds/round4/D6/claims.py` reads the raw default of an option row, and the three ECL110 topic rows now hold a `_Suggested` in its place. So it prints three true claims (C69, C70, C71) as false: 120 true and 3 false, where its header says 123 and 0. The documented behaviour holds; the harness reads the wrapper instead of its `fallback`. The editor's head does not have this. The repair is in the harness, one read, and is not part of a merge.

`tests/features_plan.py` stops part-way, on this head and on both parents, so it belongs to the stack below. The test's planner is a bare namespace without `builds`, which `_combi_flux_exchange` reads. None of the 86 `R.check(` lines written after that point runs, so their state is unknown here. The first refresh's body named the two failed checks and not the stop. The repair is in the group that owns the combi exchange, not in a merge.

The text below is the reviewed handoff's, for the pull request; figures not re-taken here name the head they were read at.

What changes for a user:

- **An emptied text field is really emptied** (D17-s1-05). 17 text fields kept their old value: the hot water, holiday and weekday times, the COP map, the three ECL110 topics, the tariff months and hours, the silent-mode times and the grid fee rules. So did 14 numbers on the building page. The 17 numbers of the two thermal pages keep their value, as the docs promise.
- **Behaviour change, 15 slots: a sensor slot under a switch.** The rule, ruled by tvofi and confirmed by the orchestrator: only what the page showed can be emptied.
  - Turning a switch on used to empty the stored sensor in all 15 slots, or refuse the save. It now keeps it.
  - A slot emptied in the same save that turns its switch off used to keep its sensor, in all 15 slots. It is now cleared. The design verdict says this case "clears it today"; measured at 72bbd506, it does not in any slot.
  - The slots: four under the wood furnace, two under the hybrid source, three under a water set-point, three under each of the two room heat sources.
- **Seven fields move to a heading that fits** (D4-s2-05): frost hold (2), the flow meters (4) and the heavy-day switch (1) get sections of their own, named in all six languages. "Compressor frequency and flow" becomes "Compressor frequency".
- **D4-s2-01** was already delivered by R12-SEAM-config-flow-input: at HUF, 0 of 11 money fields lack the unit at both ends. This group makes the unit part of the row (`_money` returns the widget) and adds the check that refuses the next one.

Two departures from the design. The hot-water pair keeps plain defaults and drops any emptied value, where the note had tuples: `tools/audit/enumerate.py d12-cells` reads that literal, and `tests/card.mjs` crashed on the tuple. The section "Compressor frequency and flow" is renamed, since its flow fields left.

One existing check changed meaning: "turning the wood block off keeps its hidden entities" posted the switch without the entities the form held, which a browser does not do. It now posts them, and still asserts they are kept. The shared-sensor refusal's post is completed the same way.

Text: `README.md`, `docs/configuration.md`, the thermal page's description, and the help of the COP map and of the hot water times say the new behaviour in every language.

**D12 setup matrix**: the approved note's. Its null row is the check "the same pages submitted untouched keep every stored value"; the no-hot-water, room-source, hybrid, wood and set-point rows each have checks in `tests/config_flow_steps.py`; the currency rows are `money_fields_take_the_currency`. The null control for goldens: `config_flow` alone moves.

Two existing checks followed the moved fields: the frost hold labels (`tests/features_surface.py`) and the flow sensor's place on its page (`tests/features.py`).

Not done: the three pages were not rendered in Home Assistant's own frontend, which is not available here; the sections are checked on the form's schema.

## Head

`d802c2075ef75e6b29db94c840bf29dded2b6eac`

## Mutation proof

`PROOF custom_components/heatpump_optimizer/config_flow.py:1721 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`

Re-run on this head. The mutants below were run at the reviewed head, by hand, each condition of the new rule, reds pasted:

- last-form condition dropped: `FAIL day times survive a refused submit that hid them and a second that shows them again  [['', '', '', '', '', '', '']]`
- still-shown condition judged by the stored settings: `FAIL a day text emptied while its switch goes off keeps its value`
- had-a-value condition dropped: `FAIL picking masonry fills preset defaults on save`
- a hidden slot's value not kept: `FAIL turning the hybrid source on keeps the stored slots its form did not show`, and the same for the other three kinds
- a shown slot not cleared: `FAIL a slot emptied while the hybrid source is turned off is cleared`, and the same for the other three kinds
- the value taken from the stored settings, not the last form: `FAIL a slot emptied on a refused form stays emptied when its switch comes back on`
- every slot instead of the flipped ones: `FAIL emptying the probe that rendered the wood block saves the block on as the explicit flag`
- the call in `_page` dropped: `FAIL an emptied text field is stored empty`
- the empty arm of the hot-water rule dropped: `FAIL emptying the times on a house without hot water stores nothing and leaves it off`

The drawn mutants of the diff all die but one, `CONF_SCENARIO_OFFSET LINE_REVERT`: its old line spells the same range by hand, so it is equivalent.

- the settings list, each arm of its reader dropped: `FAIL a setting nobody saved prints the value its page pre-fills`, `FAIL a slot showing a probe suggestion reads empty`, `FAIL a stored empty value reads the pre-filled default, as an unset key does`

## Null control

Read at the reviewed head: the new checks run on the unmodified production code of 72bbd506: 19 fail, among them one per kind of switch in each direction (wood furnace, hybrid source, water set-point, room heat source). The checks that must hold at both ends do: untouched pages keep every value, thermal numbers are kept, a switch turned off alone keeps its slots.

## Figures

- 19 fail at 72bbd506 (read at the reviewed head), 0 at this head: `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` with this branch's copy of the script
- 15 slots, 17 texts, 14 and 17 numbers: the rows `switched_slots_keep_what_the_form_did_not_show` and `emptied_fields_store_what_their_row_declares` draw from `_OPTION_FIELDS`; each refuses a row it cannot drive
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff 3c0fa55666 HEAD`
- `class_excess_loc` 15453 -> 15449 and `module_excess_loc` 19922 -> 19922 beside 3c0fa556: `python3 tests/structure.py` at each
- 120 true and 3 false of the audit's claims at this head and at 3fa3a388, no such red at 3c0fa556: `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`
- 1569 unpinned sites here and at 3c0fa556: `PYTHONPATH=tests/hastub python3 tests/entities.py`

## Unpinned sites

None of this diff's: `python3 tests/mutation_table.py --base db95a7dd --pin-killed --scripts tests/config_flow_steps.py` pinned its three added sites, and the same with `--base 99d720b1` the three of the repair; 0 left. Nine rows naming lines this diff rewrote are deleted. The other sites `prepr.sh` counts against main are the stack's. `CONF_SCENARIO_OFFSET LINE_REVERT` is an equivalent mutant.

## Raise justification

This group raises no budget row. The rise the gate reads, `tests/features_frozen_budgets.json`, is the stack's, and its justification belongs to the pull request that lands it.

Payments tried: none for that row, which this group does not touch. This group's own seven lines over `module_excess_loc` were paid by cutting docstrings that stated what the save does not do.

The line below is the whole stack against main, as the gate measures it. This group alone, measured at this head against 3c0fa556, reads +0.0000 NULL (`## Figures`).

Architecture score: dS +2.3443 WORSENS

## Red checks

- `tests/harness_headers.py`, `claims_true`, `claims_false` and the committed-output check: this group's own since the reviewed head 8f922529, the same at 3fa3a388, absent at 3c0fa556. Cause and repair are under "Found, not changed". The cheaper detector is that script itself.
- `tests/harness_headers.py`, the harness contract of `duty_switch_seeded_descent.py` and two figures of `h9_batch_cost_loop.py`: inherited, the same on both parents. The cheaper detector is that script itself.
- `tests/features_plan.py`: two checks of the combi store's exchange, then a stop: `AttributeError: 'types.SimpleNamespace' object has no attribute 'builds'`, raised by `_combi_flux_exchange` under the script's `_cbs_exchange`. The same three on both parents. No cheaper detector.
- `tests/features_dhw.py`: one check, #4437, the combi store's legionella cycle while away, the same figures on both parents. No cheaper detector.
- `tests/typing_ruler.py`: one `no-any-return`, the same on both parents. The cheaper detector is that script itself.
- `tests/entities.py`, "the unpinned total may only fall": 1569 sites against a cap of 779, its only red of 3342 checks; the same count and the same red at 3c0fa556. This group's own are pinned (`## Unpinned sites`). The cheaper detector exists: `prepr.sh` step 6d.
- `tests/card_drift.mjs` against its default, main at 638ef80f: 49 unclaimed states. They are main's own newer card, which the stack does not hold yet. Against the fork point 2d960d09, and against each parent, all 50 states are identical and it exits 0. The cheaper detector is that script itself.
- `budget-raise-gate`: `tests/features_frozen_budgets.json` rises against main in the stack this branch sits on, and `git diff 3c0fa556 HEAD -- tests/features_frozen_budgets.json` is empty. This group raises no budget, so its justification belongs to the pull request that carries the raise. No cheaper detector is owed: the gate is the detector.
- `tests / mutation`: red by construction on the stack's added sites without a pin; `ci_predict.py` counts 669 against main here. No cheaper detector: `mutation-autofix` pins killed sites after the push.
- `governance / wave-script`, UNMERGED: this head conflicts with main at 638ef80f in `www/heatpump-optimizer-card.js`, `docs/dashboard-card.md`, `tests/features_surface.py` and `tests/golden/claimed_drift.txt`. Both parents conflict in the same four files, so they belong to the stack's own merge of main; none is resolved here. The cheaper detector exists and ran: `ci_predict.py`.
- The red history between main and this head was not read here; it is read once per head before the merge.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
