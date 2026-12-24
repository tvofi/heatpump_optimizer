R12-MOVE-M4-OPTIONS-SCHEMA: an options row states its unit, what emptying it stores, and its section, once. Findings D4-s2-01, D17-s1-05, D4-s2-05. Design `design/r12-move-m4-options-schema` at 843b3cb9, approved at 12c389e1.

stacked on d04e95af87a3d2eb7ca056c58bd5ca99b8766216 (batch D's final head, which holds `r12-batch-d-next` c74c9d8a) and f756df06684dc4f863a6d11abd25bf814259e587 (`handoff/r12-fix-nzone-config-flow`, handed off first, so merged here). This branch was cut from 72bbd506, an ancestor of the first.

The zone editor's merge, 47939a4a1d, had three conflicts, each "keep both": the module map in `docs/architecture.md` (the older of two `zone_learning.py` lines goes), the two new sections of `tests/features_surface.py`, and the `config_flow` claim, which now carries both groups' reasons on one line. `tests/golden/config_flow.json` merged by git and reproduces exactly: `python3 tests/golden.py --only config_flow`. Nothing of the zone-group editor was changed. The merge of d04e95af, b264afde0d, had one conflict, two new functions at one place in `tests/config_flow_steps.py`: both stay.

Runs, by head. At b264afde0d: `tests/config_flow_steps.py`, `tests/golden.py --only config_flow`, `tests/structure.py`, `tests/entities.py`. At 47939a4a1d, one stack delta earlier (`lockstep.py` typing and tests): `tests/features.py`, `features_surface.py`, `features_inputs.py`, `features_model.py`, `features_actuation.py`, `doc_claims.py`, `assistant.py`, `card.mjs`, `class_ratchet.py`, `env_drift.py`, the whole `golden.py` and the other scripts whose closure reads this diff's files, exit 0 but those under `## Red checks`. Left to CI: `stress.py`, `harness_headers.py`, and the scripts only the zone editor's files reach.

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

`b264afde0dcb14965eab1c27b1928f94aedc5894`

## Mutation proof

`PROOF custom_components/heatpump_optimizer/config_flow.py:1720 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`

By hand, each condition of the new rule, reds pasted:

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

## Null control

The new checks run on the unmodified production code of 72bbd506: 19 fail, among them one per kind of switch in each direction (wood furnace, hybrid source, water set-point, room heat source). The checks that must hold at both ends do: untouched pages keep every value, thermal numbers are kept, a switch turned off alone keeps its slots.

## Figures

- 19 fail at 72bbd506, 0 at the head: `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` with this branch's copy of the script
- 15 slots, 17 texts, 14 and 17 numbers: the rows `switched_slots_keep_what_the_form_did_not_show` and `emptied_fields_store_what_their_row_declares` draw from `_OPTION_FIELDS`; each refuses a row it cannot drive
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff b8c48db9 478076cd`
- `class_excess_loc` recorded 4 lower, no budget raised: `python3 tests/structure.py`

## Unpinned sites

None of this diff's: `python3 tests/mutation_table.py --base db95a7dd --pin-killed --scripts tests/config_flow_steps.py` pinned its three added sites, 0 left. Seven rows naming lines this diff rewrote are deleted. The other sites `prepr.sh` counts against main are the stack's. `CONF_SCENARIO_OFFSET LINE_REVERT` is an equivalent mutant.

## Raise justification

This group raises no budget row. The rise the gate reads, `tests/features_frozen_budgets.json`, is the stack's, and its justification belongs to the pull request that lands it.

Payments tried: none for that row, which this group does not touch. This group's own seven lines over `module_excess_loc` were paid by cutting docstrings that stated what the save does not do.

The line below is the whole stack against main, as the gate measures it. This group alone, measured at 478076cd against its base b8c48db9, reads +0.0000 NULL (`## Figures`).

Architecture score: dS +5.7470 WORSENS

## Red checks

- `tests/features_plan.py`: two checks of the combi store's exchange. The same two fail on the bare stack head d04e95af. They are the check itself; no cheaper detector.
- `tests/typing_ruler.py`: one `no-any-return` in `optimizer.py`, which this diff does not touch; the script is red on the bare stack head d04e95af too. The cheaper detector is that script itself.
- `tests/structure.py`: no row is over its budget; it asks for two improvements to be recorded, `class_excess_loc` and `module_excess_loc`. The bare stack head asks for the same two by the same amounts, so batch D records them: recorded here as well, the ledger driver would add both deltas.
- `tests/entities.py`, three checks, none on a line of this diff:
  - "the unpinned total may only fall": the total is over `max_unpinned_sites` with the sites of the two branches this one sits on. This diff's own are pinned (`## Unpinned sites`).
  - "run.sh leases a FULL or stress run itself": it expects `tests/structure.py` to need no slot. The stack's closures commit cf0348b4 recorded that script at 145.1 s, past the 69 s limit; `gate_lock.needs_lease` answers "slot" on the bare stack head too.
  - "every getattr/hasattr probe names what production or upstream defines": `nfev` at `optimizer.py:1730`, a line of the stack's. Read from the check's own output, not run on the bare stack head.
  The cheaper detector for each is the check itself.
- `budget-raise-gate`: `tests/features_frozen_budgets.json` rises against main in the stack this branch sits on, and `git diff d04e95af HEAD -- tests/features_frozen_budgets.json` is empty. This group raises no budget, so its justification belongs to the pull request that carries the raise. No cheaper detector is owed: the gate is the detector.
- The red history between main and this head was not read here; it is read once per head before the merge.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
