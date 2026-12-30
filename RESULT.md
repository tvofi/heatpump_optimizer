repair-later

Late independent review of #5017 (head d2536ff8611e, merge 0cb9e028e76d), judged on main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1. The reviewer wrote none of it.

Nothing found in #5017 changes heating, prices or the settings of an existing house. The open faults concern only a house that saves zone groups in the new editor (which came with #5023, not #5017), and the simplification record. All of them are display, text or bookkeeping. If the notes of v12.0.0 say the card shows zone groups, repair finding 1 before the tag.

## Findings, worst first

### 1. The card shows a zone group by its internal id, and never its temperature
- Where: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:6222`, `:6231` (`withZoneGroups`), `:6249` (`zoneTraces`); the missing half is in `custom_components/heatpump_optimizer/topology.py:982-1000` and `sensor.py:1579`.
- What happens: #5017 brought the card half. It reads two attributes, `zones` and `zone_forecast`, that no Python file on main publishes. The published layout holds the group's id, not its name.
- Measured, with three groups (Kitchen, Bedrooms, Garage) saved in the real editor and the real layout given to the real card:
  - The setup drawing, process view and Health page say `kitchen`, `bedrooms`, `garage`.
  - All 3 zones in the process view read "—". The same house without groups reads 20.7 °C there.
  - 0 of 3 groups have a line in the temperature chart or a target.
  - After "Kitchen" is renamed "Guest wing", the editor stores the pair (`kitchen`, `Guest wing`) and the card still says `kitchen`: a wrong name.
  - Control: with rows as `tests/zone_rows.py` describes them, names, temperatures and 3 lines appear.
- Not affected: the house temperature, its chart line and the plan still show. No error, no `undefined`. Houses without zone groups are unchanged.
- Why no test is red: `tests/card.mjs` pins the id titles as the state "before their rows are published", and `tests/zone_rows.py` describes types (`ZoneView`, `ZonesView`) that do not exist in the integration.
- See it: `zones_topo.py`, `zones_rename.py`, then `zones_card.mjs`; `output/card_output.txt`, `output/rename.txt`.
- Repair: small for the name (publish the label with the layout, and hide it in diagnostics, as the group's brief asks). Medium for temperatures: part 3 of the group below, which is unbuilt.
Carry: R12-NZONE-CYCLE-SURFACE

### 2. SIMPLIFY-P11: absent from #5017, and only partly on main
- #5017 names the group, but its merge holds none of it. It arrived with #5023, where merge resolutions and follow-up commits took parts back out.
- On main and done: `fully_metered`, `tank_law` and `_wood_share_vec` are gone.
- Removed by P11 (d8302df5c8), back on main:

| what | where on main | brought back or dropped by |
|---|---|---|
| last fallback `or DEFAULT_AWAY_TEMPERATURE` | `away.py:367` | 0e053a14a9 |
| unused `comfort_temp` parameter, 2 signatures | `away.py:645`, `:671` | 3ae3c4d806 |
| `capacity_kwh_per_c` parameter | `heat_energy.py:619` | 3ae3c4d806 |
| `pump_kw: Any = None` default | `valve_store.py:416` | merge 17a120eb22, taking the side of 385c07a030 |
| property `ThermalParameters.buffer_modelled` (added by P11, now absent) | `thermal_model.py`; callers `optimizer.py:4325`, `:6175`, `:6179`, `:6398`, `:6400` | merge 1adf6d365d |

- Houses: none. These are leftovers, not wrong results. The first two restorations were deliberate by their commit messages, so the group should either take them out again or record them as kept.
- The roster row read here (`handoff/audit-r12-roster`) says `carries-open` with #5017 as its pull request, not `done`. The pull request number is wrong; it should be #5023.
- See it: `p11.py <tree>`; `output/p11.txt`. Repair: small.
Carry: R12-SIMPLIFY-P11

### 3. The pull request's text claims two more groups it did not hold
- The body lists `R12-NZONE-CONFIG-FLOW` and `R12-OWNER-ASSISTANT-GUIDE`. The merge changes neither `assistant.py` nor `assistant_flow.py` and has no zone editor. What it held was `R12-MOVE-M4-OPTIONS-SCHEMA` and `R12-NZONE-CARD-DOCS`, and the second is not named.
- Both missing groups' commits are on main today, so no work is lost. Not judged here: whether they are complete. The assistant's first set-up pre-fill, which part 1c was to remove, is still at `assistant.py:886`.
- The body also says "Red checks: None"; policy-docs was red at that head.
- Repair: correct the roster rows.
Carry: R12-OWNER-ASSISTANT-GUIDE

### 4. ROADMAP.md says there is no form for zone groups
- `ROADMAP.md`, section "Zone groups", written by #5017: "Until it exists a house is one zone, or an upper and a lower floor." The form exists since #5023. The next line, that groups are not yet shown with their own temperature, is still true.
- `docs/architecture.md:518` says the card joins the groups to "their published rows"; none are published.
- Repair: two sentences.
Carry: R12-NZONE-CARD-DOCS

### 5. Note: a number emptied on a refused form can come back
- `config_flow.py:2616` (`_store_emptied`). On the building page, one submit empties the wood price, turns the wood furnace off, and is refused for another reason. The next submit turns the furnace on again: the old 600 is kept. The same holds for the hybrid source's cost (0.9). An emptied sensor in the same walk is cleared.
- Before #5017 these numbers could not be emptied at all, so nothing got worse. The user empties the field once more.
- See it: `forms.py`; `output/forms-not-cleared-main.txt`. Repair: small.
Carry: R12-MOVE-M4-OPTIONS-SCHEMA

### 6. Note, not from #5017: the two-zone plan view check fails on main
- `HPO_PLAN_TWO_ZONE=1 tests/plan_view.py` prints "space slot energy 68.455 kWh != schedule 68.473 kWh" (0.018 kWh). It passes before and after #5017 and at each of the ten first-parent commits up to 2ac50c3b08; it fails from #5026 (78d4d388f6) on. The default arm passes. A search of `tests/run.sh` and the workflows found nothing that sets this variable. The cause was not looked for.
Carry: dismissed: belongs to the review of #5026

## What was checked and is sound

- **Merge resolutions.** Every merge commit of the branch was redone and compared with what was committed. Two hand resolutions touch production code beyond texts: `config_flow.py` in 7230e29346 keeps both sides, and the card in 9ca7102bf4 combines both. One loss: e79d5a62d7 dropped `zone_rows.py` from both lists in `tests/run.sh`, taking the side of ca99c74c49. fcb663a343 has since restored it. The last merge, d2536ff861, has no hand edit.
- **Options pages.** Own harness, 5,361 rows per tree (untouched saves, one field emptied, switches flipped, a refused submit then a corrected one) on main before #5017, at its merge, and today:
  - 0 crashes.
  - Before to merge, the untouched-save and emptied-field differences are emptied fields that now clear. They used to come back, or the page refused to save.
  - Merge to today, the only differences are new fields being shown.
- **Upgrade.** Untouched saves of stored settings write the same as before the pull request, `None` values included.
- **Readers.** By reading, each consumer of the emptied texts and numbers accepts an empty value.
- **Tests.** Five existing checks were changed. Four follow renamed groups or signatures. The fifth, the wood furnace's refused form, now posts the sensors and expects them kept, which is the documented behaviour. None deleted.
- **Planted faults.** 6 of 6 are caught by `tests/config_flow_steps.py`: 4 in the emptying code, 1 in the settings text, 1 in the hot-water rule.
- **Texts.** 2,362 keys and their placeholders are equal in `strings.json` and all six languages.
- **Scripts passing on main:** `config_flow_steps.py` (1,389), `features_surface.py` (1,460), `structure.py`, `golden.py --only config_flow`, `plan_view.py` (default arm), `card.mjs`. `doc_claims.py` has 2 failures; the brief lists that script as red from #5026, and this review did not trace the two.
- **policy-docs.** Red at d2536ff861; the failing step could not be read from its log. `policy_lint.mjs` has 0 errors on main. The job's other steps were not run.

## Not covered

- The forms in Home Assistant's own frontend, and pictures of the card: the card ran against the test suite's page stand-in.
- The full gate, the mutation table, the solver goldens and drift against the merge base.
- A solved plan for a house of zone groups; the chart used the test plan with the groups' layout.
- P11's changes in `cop_law.py`, `topology.py`, `heat_curve.py` and `zone_physics.py`, and one signature in `valve_store.py` (`valve_two_zone_delivery`).
- The card's own text table was not compared across languages.
- Merge resolutions between #5017 and today, beyond the P11 and zone lines named above.

Harnesses are this review's own, in `harness/`; each takes the path of a source tree. `cmp.py`, `summ.py` and `viol.py` read the output of `forms.py`. Commit histories and readers were traced by helper agents of this review; the P11 table's restoring commits rest on that trace.
