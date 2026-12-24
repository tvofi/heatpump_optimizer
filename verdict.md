Design review: revise ad67aa85a4695fd27e5585aacd3004bf7dda11da class-open

Round 1. Read against the tree at d46b45d398, the group's brief, the ten issues and the roll-up. The seam and the shape are right: `config_flow.py` owns the pages, `quick_setup.py` what an answer writes, and every other item answers a finding by its suggested fix. Two points and one ruling stand in the way; both points are small.

## Revise points

1. `design.md` section 2 item 4 and section 4 (`class-open`): **the hot-water question has the defect the note fixes for the zone question.** An entry with no hot water and no stored `dhw_enabled` is shown the shipped "yes" (`quick_setup.SHIPPED_ANSWERS`). Changing only the heated area, or only the wood furnace, then stores `dhw_enabled: true`, and the model plans a hot-water tank the house does not have. Measured on main and on the spike: hot water False to True on both. Control, the same house with `dhw_enabled` stored off: stays False (`ev/quick-setup-hot-water.txt`).
   - Fix: suggest what the model runs, `dhw_enabled_from_config(current)`, as item 4 does with `_single_zone`. Add the row "hot water: not configured, never answered" to the matrix and the test.
   - In the same item, make the rule and the shape agree. The rule says a derived key is written only when the answer behind it changed. The spike's `changes` keeps all of `derive`'s building values, so ticking only the wood furnace replaces a typed heat loss of 0.31 with 0.112. The page's help text promises a re-derivation, so either name that as the exception, or write the building values only when a building or zone answer changed.
2. `design.md` section 2 item 8 (`product-tradeoff-regression`): **on Reconfigure, the other source's stored value can no longer be removed.** The spike's `_price_done` always puts it back, and its own page is not shown. Today a slot cleared on that screen is dropped (`_async_save_reconfigure`), and the token has no other page that clears it. By reading, the kept value also stays part of `entry_identity`, so the same plant set up again with only the price sensor gets another id and is not refused as a duplicate. No finding asks for this.
   - Fix: say how a stored value of the unused source is removed, and which values the identity reads after a change of source. Add both to the matrix row and the test.

## Decision

- `decision: orchestrator`: **the order in section 6 no longer holds.** The note puts this group before R12-SEAM-config-validation, but that group's fixer is running (claimed 2026-12-24T02:00Z) and tests the price source in `async_step_user`, which item 8 takes apart. Recommendation: let config-validation land first, since it is smaller and already started, and let this group move its source tests to the two price pages. The first carry in section 6 then turns round and becomes this group's own work. The other choice is to stop that fixer.

## Checked and sound

- **Sibling sites, by command.** All seven `_wizard_fields` calls are covered. `_apply_dso_catalog` is the only finisher that writes a preset without comparing with the stored choice. The four money rows are the only money number fields not built by `_money`; no other module holds a range for them.
- **The finder's Quick setup harness**, re-run: 4 ignored on main, 0 on the spike, as the note says. The other nine readings were not re-run.
- **R12-NZONE-SCHEMA:** no shared file. Item 4 reads the zone mode through `two_zone_from_config`, so it follows that group's change.
- **R12-NZONE-CONFIG-FLOW** comes after this group on the roster, and the carry to it is right.
- **Evidence plan:** each test fails on today's code by the note's own readings, and the matrix has a null control for each row. `nightly_ha.py` being named matters, since only the nightly would show a miss there.
- No card view or diagram changes, so no previews are owed.

## Notes for the fixer

- R12-MOVE-M4-OPTIONS-SCHEMA (ADR-R12-043) names the same two defects as #4416 and #4422: four money options without a scale, and related fields kept apart. The note does not mention it. Fix them here as designed; M4 waits for R12-NZONE-CONFIG-FLOW and then only moves the rows into its declaration, so its brief should drop both. It is not on the round-12 roster at d2e1a40b. Carry: dismissed: the coordinator is told directly, since the roster has no such group yet (item dr-1)
- Quick setup with both wood probes cleared and the wood tank left at "yes", on an entry with no stored volume: on the spike nothing records the "yes", and the next page suggests "no". Write the volume in that case. Carry: R12-SEAM-config-flow-input (item dr-2)
- "Wood tank to no" removes the volume from the options only. A volume held in the entry's data survives it, and the page suggests "yes" again. `placed` stores that key in the options, so check whether an older entry can still hold it in its data. Carry: R12-SEAM-config-flow-input (item dr-3)
- The ratchet payment is unmeasured. Measure it before the strings and tests are written; the note's own rule is to stop and ask if it falls short. Carry: R12-SEAM-config-flow-input (item dr-4)
- The matrix has no row for the wood furnace alone, without a wood tank. Add it with point 1's test. Carry: R12-SEAM-config-flow-input (item dr-5)
