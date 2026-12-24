# R12-SEAM-config-flow-input: architect note (size L)

Base: `origin/main` d46b45d398 (measured at c5f7feb5d6; no file under `custom_components/` differs between them). Predecessor R12-SEAM-entry-config is merged. Shape: ADR-R12-010. Closes #4416 #4417 #4422 #4424 #4435 #4440 #4442 #4447 #4448 #4449 and the roll-up #4748.
Revision 2, on ad67aa85: answers `design-verdict/r12-config-flow-input` 2b7ab13f. Changed: section 2 items 4 and 8, their rows in section 4, their tests in section 5, and the order in section 6.
The spike patch beside this note is the shape as measured below; `probe_quick_setup.py` and `probe_reconfigure.py` give the readings of items 4 and 8. It never merges: it omits strings, docs, tests and the ratchet payment.

## 1. Re-verification

Finder harnesses, from `r12pre/find/D17-k1` (edc7aeaf65), `r12pre/find/D17-k2` (2234503186904f) and `r12pre/find/D4-k2` (9532696b51).

| issue | harness, metric | main | finder's perturbation | spike |
|---|---|---|---|---|
| #4447 | b_wizard_clobber, lost describe / thermal path | 2 / 3 | 0 / 0 | 0 / 0 |
| #4440 | dso_product_reapply, edits_lost (selection_writes) | 6/6 (2/2) | 0/6 (2/2) | 0/6 (2/2) |
| #4442 | quick_setup_e2e, ignored of 19 | 4 | 1 | 0 |
| #4435 | b7_prefill_first_after_save, offers_on_first / offer_carried | 1 / 1 | closes 0 to 1 | 0 / 1 |
| #4449 | b_overview_slots, kept_not_shown | **1, was 3** | see below | 0 |
| #4448 | b_prefill_reach, never_presented | 5 | 0 | not spiked (strings) |
| #4416 | money_units, unscaled / refused_at_huf | 4 / 4 | 11 / 11 | 0 / 0 |
| #4417 | inverted_pairs, accepted of 14 | 1 | 4 | 0 |
| #4422 | wizard_grouping, split_groups / freq_split_sections | 4 / 1 | 0 / 0 | 0 / 0 |
| #4424 | shortest_path, required_free_no_default / pages | 1 / 4 | 0 / 4 | **1 / 5** |

- **#4449 is narrower.** Main now draws the capacity-limited and compressor-frequency slots; only the fault-text list is missing. The finder's script stops on `topology.FLAG_DOMAINS`, which moved. The readings use a copy whose table references point at `setup_slots.py`. Its `--fix` arm patches a name `topology.py` has already imported, so it moves nothing; the spike column is the moving arm.
- **#4424's metric cannot reach 0.** It counts every non-picker the schema refuses blank, required marker or not. The fixer's test reads the marker instead (section 5).
- **#4435:** `closes` stays 0, because the choice is no longer offered. Read `offers_on_first`.

## 2. Seam and shape

Owner: `config_flow.py`. `quick_setup.py` owns what an answer writes, `topology.py` the review text, `comfort_band.py` the ordered-range rule. No option key is added (R12-NZONE-SCHEMA's) and no source test: R12-SEAM-config-validation adds those first, and item 8 moves them.

**Rule.** A step presents, for each key it renders, the typed value, else the held or stored one, else the shipped default. It writes a derived key only when the answer behind it changed. One exception, as today and as the page's help text promises: any changed answer on Quick setup re-derives the building values and stores them with the questionnaire, the zone mode and the furnace flag, so a typed heat loss is replaced there.

1. **Wizard pages (#4447, #4422).** `_wizard_fields` takes a third argument, the held values: `self._data`, overlaid with the refused submit on pages that can refuse. The marker default is the held value, else the shipped one. Fields come out in registry order (`_SETUP_FIELDS`, then `_OPTION_FIELDS`). Buffer tank volume moves from the zones page to the thermal page, which always precedes it. In `_OPTION_FIELDS`, the four flow-meter rows move below the compressor Hz rows.
2. **DSO product (#4440).** `_apply_dso_catalog` returns the submit unchanged when the product equals the stored one, as `_combi_preset_fill` does. A newly chosen product still overwrites rules typed in the same submit. The `dso_product` help says a product "keeps writing its values"; it becomes: its values stay after its end date.
3. **Pre-fill first form (#4435).** `_prefill_phase_one` passes `include_after_save=False`. A refused first form shows the prefix and offer as typed.
4. **Quick setup on Configure (#4442).** The fresh-install path keeps `quick_setup.derive`. Configure calls a new sibling of it, given the answers and the baseline the page suggested:
   - **Tank answer unchanged:** its volume is not written.
   - **Buffer to no:** the shipped volume is written.
   - **Wood tank to no:** both probes are nulled and the stored volume is **removed** from options.
   - **Wood tank to yes:** the volume is written even at its default, past `_omit_unstored_defaults`.
   - **Probe cleared:** a probe missing from a post that carries any of `FIELD_QUESTIONS` is cleared. A post with none of them (the nightly's bare post) still writes nothing (#1273).
   - **Zone question:** when the mode is auto, it suggests what the model runs (`_single_zone`), not the shipped no.
   - **Hot water question:** when `dhw_enabled` was never stored, it suggests what the model runs (`dhw_enabled_from_config`), not the shipped yes. `dhw_enabled` is written only when this answer changed. Storing an unasked "no" would keep hot water off after a tank sensor is assigned later.

   `_save_or_menu` and `_save` take the keys to keep and to remove, on both after-save routes.
5. **Review screen (#4449).** `render_text_summary` takes extra rows and closes with an "Also assigned" block: each `_OPTION_FIELDS` entity row that holds a value and that `describe_setup` did not draw. Labels come from the options translations (`settings_index.load_translations`); the spike prints keys. `describe_setup`, and so the card and the sensor attributes, does not change.
6. **Setup Pre-fill page (#4448).** Six entries leave `config.step.device_prefill` and the docs table: hot water time frames, anti-legionella interval, night-mode schedule and its power fraction, set-point unit, mixing-valve target kind. The options page keeps them, with its prefix route.
7. **Compressor Hz (#4417).** Take `prework/r12/4417` (c8be022e6e): a shared ordered-range refusal, strict for Hz, and a census over every min/max pair. It merges into main without conflict. Its tests were not re-run here.
8. **Price source (#4424).** The first page keeps name, source, weather and the scenario switch. A second page, `price_tibber` or `price_sensor`, asks the source's own field, `vol.Required`.
   - **Reconfigure, other source:** when the entry holds a token or price sensor of the source not in use, the page also shows it, `vol.Optional` and pre-filled. Left alone it is kept; cleared it is removed. Nothing is carried behind the page: `_async_save_reconfigure` drops a cleared slot as today, and its key list gains both fields. The field's help says that clearing removes it.
   - **Identity:** `entry_identity` reads what the pages submitted, as today. A kept value of the unused source stays part of it; a cleared one leaves it, and the entry then has the id a fresh setup of that plant gets, which is refused as a duplicate.
   - **Refused page:** shows the submit as typed, so a cleared field stays blank.
   - A fresh setup never shows the other source's field.
9. **Money (#4416).** Price surcharge and PV export price (/kWh), peak tariff price (/kW) and compressor cycling cost (no suffix) go through `_ByHass` and `_money`. `money_scale` is never below 1, so no range shrinks.

```
Continue setup:  held _data -> page(held, else shipped) -> submit -> _data
Configure:       stored -> suggested answers = baseline -> submit -> changed answers -> keep/remove -> options
```

**Three defects the finders did not report, same mechanism, same function (#4442).** All measured on main, all fixed by item 4:
- Changing only the heated area rewrites a stored 800 L wood tank and a stored 750 L buffer to 500 L. (The judge noted the wood half.)
- With zone keys stored and the mode auto, the model runs two zones, but the page suggests no. Changing only the hot water answer stores the mode as off. Spike: suggests yes, stores on.
- With no hot water and the question never answered, the page suggests yes. Changing only the heated area or the wood furnace stores `dhw_enabled: true`; answering yes stores nothing. Spike: the first two store nothing and hot water stays off, and yes stores true. (Found by the design review.)

## 3. Alternatives refused

- **Re-apply held values after each save:** the page would still show the shipped value. Refused by ADR-R12-010.
- **Null the wood tank volume:** the Building page's marker then defaults to `None`, which a number field cannot take, and a resubmit would store a volume that reads as yes again.
- **Put fault text in `setup_slots.SLOTS`:** `ASSIGNABLE_KEYS` derives from that table, so the assign service would store one string under a list key.
- **Read the register package on the setup Pre-fill page:** those entities belong to no device, so values would come from something the user did not pick. `name_match.py` leaves these roles out on purpose.
- **Carry the first form's after-save choice:** the preview asks the same question again.
- **Mark the token required on the one page:** the form could not be submitted with a price sensor. Two pages cost one page on every setup path (4 to 5 on the shortest).
- **Carry the other source's value behind the page** (revision 1): the token would have no page that clears it, and it would stay in the identity unseen.
- **Drop the other source's value on a change of source:** a user switching back would type the token again; today it is kept.

## 4. Sibling sites and setup matrix

- **Class sweep:** all seven `_wizard_fields` calls are covered. Of the `_SAVES` finishers, `_apply_dso_catalog` was the only one writing a preset without comparing with the stored choice; `_combi_preset_fill` and `_room_source_preset_fill` already compare. `_preset_save` re-derives by documented design.
- **Money rows:** the harness finds 11; 7 were scaled, 4 are fixed.

| setup (`enumerate.py d12-cells`) | behaviour after | null control |
|---|---|---|
| nothing held or stored | shipped defaults | same values; only order, the moved field and the price page differ |
| buffer: none / 35 L / 750 L | kept unless its answer changes; no writes 35 L | untouched submit writes nothing |
| wood tank: none / volume only / one or two probes | no clears all; yes is recorded at 500 L; one probe can be cleared | unrelated change leaves 800 L and the probes |
| mixing valve: any mode | not asked by Quick setup, not written | stored mode unchanged |
| zones: auto one / auto two / on / off | suggests what runs, writes that | auto one-zone suggests no, as today |
| hot water on Quick setup: not configured, never answered | suggests no; another changed answer stores no `dhw_enabled` and plans no tank; yes stores true | tank by volume or sensor, never answered: suggests yes, stays on; stored on or off: kept |
| hot water: none / tank | Quick setup and Pre-fill set-points survive Continue setup | Finish now loses 0 keys in both arms |
| optional sensors: absent / present | assigned and undrawn: listed on the review | none undrawn: review text byte-identical |
| Hz range: ordered / equal / inverted | equal and inverted refused on the lowest field | the 13 other pairs refuse as before |
| source: Tibber / sensor, fresh | own field required, the other not shown | stored keys are the same as today |
| source on Reconfigure: changed or not, other source's value held | shown; kept if left, removed if cleared; id as a fresh setup only when cleared | same stored keys and id as main in both arms; none held: not shown |
| currency: SEK, EUR / HUF | unit shown; HUF maximum times 50 | SEK and EUR ranges unchanged |

An install that already stores an inverted Hz range is refused on its next save of that page. That is intended: the range learns nothing.

## 5. Evidence plan, by file

- **`tests/config_flow_steps.py`**, failing first:
  - a class census: over held non-default values, every wizard page submitted untouched keeps every held key (perturbation: pass empty held values);
  - the Quick setup rows of section 4 in both directions and through both after-save routes, plus the bare post;
  - **`quick_setup_never_answered_hot_water`:** the entry has no hot water key. Change only the heated area, then only the wood furnace, through both after-save routes: `dhw_enabled_from_config` stays false and `dhw_enabled` is not stored. Fails today: it turns true. Then answer yes: stored true (fails today too). Null control: the tank-by-volume and stored-off entries;
  - **`reconfigure_other_source_is_removable`:** Tibber to sensor, sensor to Tibber, and staying on the sensor with both held; each with the other field left and cleared. Asserts the stored keys and that the cleared arm's id equals a fresh setup's. It passes on main's one page, and fails on revision 1's carry, which is its mutation;
  - DSO edit kept, and selection still writes; both price pages' markers and refusals; the review rows; the four money rows at SEK and HUF; the setup Pre-fill strings equal the fields it can reach.
- **Existing pins that move:** 14 of 1041 checks fail on the spike with first-page posts routed through the new page. Twelve are the first-page split. Two are the resubmit walk posting `after_save` to the Pre-fill first form.
- **`tests/nightly_ha.py`** has that same walk and first-page post against real Home Assistant, which refuses an unknown key. It must change in this pull request, and only the nightly would show a miss.
- **Also posting the first page:** `tests/assistant.py`, `tests/entities.py`, `tests/features.py`, `tests/golden.py`, `tests/doc_claims.py`.
- **Golden:** `tests/golden/config_flow.json` moves (order, units, one field, one choice, the price pages). Claim it in `tests/golden/claimed_drift.txt`. No solver fixture should move.
- **Mutation targets:** the held-value default in `_wizard_fields`; the stored-product comparison; each branch of the new Quick setup function; the clear condition on `FIELD_QUESTIONS`; the removal on both save routes; the hot water suggestion and its unchanged-answer branch; the strict Hz comparison; the held condition on the other source's field.
- **Strings:** `strings.json`, six translations, `docs/configuration.md`. Two steps (each with both source fields) and one refusal added, six Pre-fill entries removed, one field moved, one help text changed.

## 6. Cost, order, carries

**Ratchet.** The unpaid spike breaches `class_excess_loc` (+14), `module_excess_loc` (+23) and `functions_cc_over_15` (+1). Payment: move the baseline and untouched logic out of `HeatPumpOptimizerOptionsFlow.async_step_quick_setup` into `quick_setup.py`, which has room and already owns the answers. The payment was not measured. If it falls short, stop and ask; this note assumes no raise.

**Order** (coordinator's ruling on the verdict's decision). `config_flow.py`: R12-SEAM-config-validation, then this group, then R12-NZONE-CONFIG-FLOW. This group's fixer starts from main after the first has merged. Read against that fixer's snapshot 04a3359237, not a handoff: names may still change, so re-read its merged diff before dispatch. SPIKE.patch conflicts with it in one hunk, `async_step_user`. What moves here:
- **Checks:** the two arms of `async_step_user` move whole: `tibber_token_error` to `async_step_price_tibber`; `price_entity_error`, with the sensor in force as `kept`, to `async_step_price_sensor`. The checks themselves do not change. Only the source in use is tested, so the other source's kept value is not read.
- **Tests, in `tests/config_flow_steps.py`:** the token cases of `user_error_branches` go to `price_tibber`; its sensor cases, the `user` half of `price_entity_is_read_before_it_is_saved`, and `reconfigure_keeps_a_price_entity_that_is_down` go to `price_sensor`. They expect that page where they expect `user` today. Labels and refusal keys stay.
- **Stays put:** the options `entities` half, reauth, `a_plant_another_entry_holds_is_refused`, `tibber_check_failures_are_logged`. The two-screen walk in `tests/doc_claims.py` keeps its price series and gains a page. `docs/configuration.md` keeps the refusal text on the row, which moves to the new page.

R12-NZONE-SCHEMA's roster files and this shape share none. No p1/p2 split. Beyond the roster's files: `topology.py` keeps its place, and `tests/nightly_ha.py`, `tests/assistant.py`, `tests/features.py`, `tests/golden.py`, `tests/doc_claims.py`, `tests/golden/claimed_drift.txt` are added; `name_match.py`, `modbus_prefill.py` and `freq_control.py` are not touched.

**Closing #4748.** The class has no enumerator, so it closes on its four members and the census above, cited in the body (ADR-R12-029).

**Carries owed at merge.** Received: the move of the source tests above, now this group's own work, and the verdict's notes dr-2 to dr-5, for the fixer as written there.
- A zone editor keeps the changed-answers rule and the auto-mode suggestion, and re-records the flow golden after this group. Carry: R12-NZONE-CONFIG-FLOW
