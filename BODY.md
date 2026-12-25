R12-MOVE-M4-OPTIONS-SCHEMA, refreshed: the reviewed head merged with the zone-group editor's repaired head. No behaviour of this group changes. Findings D4-s2-01, D17-s1-05, D4-s2-05. Design `design/r12-move-m4-options-schema` at 843b3cb9, approved at 12c389e1.

stacked on 8ddde99af53744278ed3fa97a22652e512f0be38 (`handoff/r12-fix-nzone-config-flow`), which holds batch D's 8846b9404fddc30afd8907abf46436edc0d83bc1.

## The refresh

**Not a finished handoff: main moved to 638ef80f during this work and the whole stack conflicts with it, so `body_push.sh` refuses this body (PREDICTOR) and keeps it on `handoff-wip/`. The code head is published. The stack's merge of main comes first.**

- Merge commit: 3fa3a388d73215e57d6bd0f3cd311e28dd96b8ee, of 8f922529e1557cceec99caef8fa1745f39ccca1a (this group, reviewed) and 8ddde99af53744278ed3fa97a22652e512f0be38. It is the only commit after the reviewed head.
- Conflict 1, `docs/architecture.md`, the module map: the incoming side still lists `zone_learning.py` twice, and this branch had dropped the older of the two lines at 47939a4a1d. It stays dropped; the line that describes the module today is on both sides and untouched.
- Conflict 2, `tests/structure_budgets.json`: the ledger driver merged it by adding both deltas, to 15447 and 19916, which the merged tree does not read. Both sides already hold the editor's first head, f756df06, so its share is counted twice. Recorded instead is what `tests/structure.py` reads on the merged tree: `class_excess_loc` 15449 and `module_excess_loc` 19922. The two parents read 15448 and 19921 (this group), 15453 and 19922 (the editor). So this group still lowers the first by 4 beside its base and leaves the second level. Main records 15622 and 20242: no budget is raised.
- Merged by git with no hand edit: `docs/configuration.md`, `tests/features_surface.py`, `tests/closures.json`, and the editor's production files. `config_flow.py` is the reviewed head's, byte for byte.

### What ran on the merge commit, with its exit code

- The group's own and the three the refresh names: `tests/features_surface.py` 0, `tests/structure.py` 0, `tests/config_flow_steps.py` 0, `tests/features.py` 0, `tests/assistant.py` 0, `tests/golden.py --only config_flow` 0, `tests/doc_claims.py` 1, `tests/entities.py` 1.
- The other scripts the merge's diff reaches beside either parent: `tests/golden.py` 1, `tools/pr/ci_predict.py --base origin/main` 0, `tests/harness_headers.py` 1, `tests/features_actuation.py` 0, `tests/env_drift.py --all 8f922529` 0, `tests/optimality.py` 0, `tests/features_dhw.py` 1, `tests/features_cycle.py` 0, `tests/features_model.py` 0, `tests/manual_plan.py` 0, `tests/typing_ruler.py` 1, `tests/features_inputs.py` 0, `tests/debug_collect.py` 0, `tests/deployment_shape.py` 0, `tests/block_duty.py` 0, `tests/class_ratchet.py` 0, `tests/boost_duration.py` 0, `tests/finite_boundary.py` 0, `tests/backtest.py` 0, `tests/edge.py` 0, `tests/guard_pins.py` 0, `tests/plan_view.py` 0, `tests/solar_alignment.py` 0, `tests/boost_drift_replay.py` 0, `tests/wood_advisor.py` 0, `tests/validate.py` 0, `tests/md_tables.mjs` 0, `tests/cycle_lane.py` 0, `tests/card_drift.mjs` 0, `tests/arch_score_head.py` 0, `tests/features_plan.py` 1, `tests/card.mjs` 0.
- Every script that exits 1 ran on both parents too, but `tests/golden.py`; `## Red checks` compares them. `tests/stress.py` is left to CI.
- `tests/env_drift.py --all 8f922529`: no scenario moves beside the reviewed head.

### Found, not changed

This group's reviewed head breaks an audit harness, and its handoff left that script to CI. `dev/audit/rounds/round4/D6/claims.py` reads the raw default of an option row, and the three ECL110 topic rows now hold a `_Suggested` in its place. So it prints three true claims (C69, C70, C71) as false: 120 true and 3 false, where its header says 123 and 0. The documented behaviour holds; the harness reads the wrapper instead of its `fallback`. The editor's head does not have this. The repair is in the harness, one read, and is not part of a merge.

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

`3fa3a388d73215e57d6bd0f3cd311e28dd96b8ee`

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
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff b8c48db9 478076cd`
- `class_excess_loc` 15453 -> 15449 and `module_excess_loc` 19922 -> 19922 beside 8ddde99a: `python3 tests/structure.py` at each
- 120 true and 3 false of the audit's claims at this head and at 8f922529, 123 and 0 at 8ddde99a: `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`
- 1585 unpinned sites here and at 8ddde99a, 1578 at 8f922529: `PYTHONPATH=tests/hastub python3 tests/entities.py`

## Unpinned sites

None of this diff's: `python3 tests/mutation_table.py --base db95a7dd --pin-killed --scripts tests/config_flow_steps.py` pinned its three added sites, and the same with `--base 99d720b1` the three of the repair; 0 left. Nine rows naming lines this diff rewrote are deleted. The other sites `prepr.sh` counts against main are the stack's. `CONF_SCENARIO_OFFSET LINE_REVERT` is an equivalent mutant.

## Raise justification

This group raises no budget row. The rise the gate reads, `tests/features_frozen_budgets.json`, is the stack's, and its justification belongs to the pull request that lands it.

Payments tried: none for that row, which this group does not touch. This group's own seven lines over `module_excess_loc` were paid by cutting docstrings that stated what the save does not do.

The line below is the whole stack against main, as the gate measures it. This group alone, measured at 478076cd against its base b8c48db9, reads +0.0000 NULL (`## Figures`).

Architecture score: dS +2.3443 WORSENS

## Red checks

- `tests/harness_headers.py`, `claims_true`, `claims_false` and the committed-output check: this group's own, at the reviewed head 8f922529 as here, absent at 8ddde99a. Cause and repair are under "Found, not changed". The cheaper detector is that script itself.
- `tests/harness_headers.py`, the harness contract of `duty_switch_seeded_descent.py` and two figures of `h9_batch_cost_loop.py`: inherited, the same on both parents. The cheaper detector is that script itself.
- `tests/features_plan.py`: two checks of the combi store's exchange, the same on both parents. No cheaper detector.
- `tests/features_dhw.py`: one check, #4437, the combi store's legionella cycle while away, the same figures on both parents. No cheaper detector.
- `tests/typing_ruler.py`: one `no-any-return`, the same on both parents. The cheaper detector is that script itself.
- `tests/doc_claims.py`: two comment sentences over 40 words in `zone_groups.py`, the same on both parents; this diff does not touch the file. The cheaper detector is that script itself.
- `tests/entities.py`, "the unpinned total may only fall": 1585 sites against a cap of 779; 1578 at the reviewed head, 1585 at 8ddde99a. This group's own are pinned (`## Unpinned sites`). The cheaper detector exists: `prepr.sh` step 6d.
- `tests/golden.py` without a reference: INHERITED CLAIMS on `tests/golden/card_claimed_drift.txt`, the stack's; the merge leaves that file as the reviewed head has it. The cheaper detector is that script itself.
- `budget-raise-gate`: `tests/features_frozen_budgets.json` rises against main in the stack this branch sits on, and `git diff 8ddde99a HEAD -- tests/features_frozen_budgets.json` is empty. This group raises no budget, so its justification belongs to the pull request that carries the raise. No cheaper detector is owed: the gate is the detector.
- `tests / mutation` at 3fa3a388d732: red by construction on the stack's added sites without a pin, which its own members list; this merge adds none beside its parents. No cheaper detector: `mutation-autofix` pins killed sites after the push.
- Beside main, which moved to 638ef80f during this work: this head conflicts with it in `www/heatpump-optimizer-card.js`, `docs/dashboard-card.md`, `tests/features_surface.py` and `tests/golden/claimed_drift.txt`, and `ci_predict.py` names 10 stale ledger pins. Both parents show the same four files and the same ten pins, so they belong to the stack's own merge of main; none is resolved here. `prepr.sh` refuses on the pins, on the unpinned sites, on the harness contract above and on `tests/structure.py` merged with main at 88b4b398, for the same reason. The cheaper detector exists and ran: `ci_predict.py`.
- The red history between main and this head was not read here; it is read once per head before the merge.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
