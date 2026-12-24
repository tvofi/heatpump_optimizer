A flow step writes only the fields it rendered, and shows what the wizard or the entry already holds. The shape is ADR-R12-010 and the approved note, `design/r12-config-flow-input` at d1b3d1c2fcffb1d4bbb3fce051118c80d7e82d2d; the start was its spike and `prework/r12/4417`.

Closes #4416
Closes #4417
Closes #4422
Closes #4424
Closes #4435
Closes #4440
Closes #4442
Closes #4447
Closes #4448
Closes #4449
Closes #4748

stacked on f452357c7f3f660bd2367f16ba45f03e7cc067bb (`handoff/r12-batch-b`), which holds R12-SEAM-config-validation. Nothing here lands before it.

- **#4447** Every wizard page presents the held answer, else the shipped one, and a refused page presents the submit as typed. Continue setup keeps what Quick setup and Pre-fill answered.
- **#4422** Wizard fields follow the options pages' order. Buffer tank size moves from the zones page to the thermal page, which always comes first. The five compressor frequency fields sit together.
- **#4424** The first page keeps the name, source, weather and scenario switch. The source's own field is on the next page, `price_tibber` or `price_sensor`, marked required. On Reconfigure an entry that still holds the other source's value shows it as optional: left alone it is kept, cleared it is removed, and the identity then equals a fresh setup's. The checks of #4463 move with their fields, unchanged.
- **#4440** A DSO product writes its row when it is chosen. A later save under the same product keeps the user's edits. The field's help says, in all six languages, how to take a newer row of the same product: choose none, save, choose the product again.
- **#4435** The pre-fill's first form no longer asks an after-saving choice it drops; the preview asks it.
- **#4442** Quick setup on Configure suggests what the model runs where a question was never answered, for zones, hot water and the wood furnace, stores a changed answer in either direction, and leaves `dhw_enabled` out when its answer did not change. A cleared wood tank probe is removed. Config-validation had already fixed 3 of the finder's 4 cases.
- **#4449** The review closes with "Also assigned": each entity an options page holds that the picture has no slot for, under its options label, in all six languages.
- **#4448** Setup's Pre-fill page describes the 12 fields a device can fill. Six entries came only from the Modbus package's registers, or were the power fraction shown beside one of them; they stay on the options page.
- **#4417** An empty or reversed compressor frequency range is refused on the lowest field, by the ordered-range rule the power range uses.
- **#4416** Price surcharge, PV export price, peak tariff price and the cost of one compressor start carry the currency, and their maximum its scale.

**Departures from the note, for the reviewer.**

- *"No" to a wood tank stores its volume as null; the note removes the key.* The note refused null because the Building page's number field could not take it. Config-validation has since fixed that marker and its tests pin null. Null also covers an entry whose volume sits in its data, the verdict's item dr-3: removing the option there would bring the volume back. So the two save routes need no list of keys to remove.
- *A "yes" to a wood tank left with neither probe nor volume records the volume* (the verdict's item dr-2).
- *The payment differs.* Beside the move into `quick_setup.py`, two step overrides that only called `super()` are deleted, and so are docstring lines that repeated the rule `quick_setup.reanswer` now states. The questionnaire defaults stay in `config_flow.py`, because the D12 cell enumerator reads them beside their fields.

**Carried behaviour D6-s10-01/windows-without-planning: not reproduced.** At f452357c7f3f a changed window saved on the Hot water page, over hot water stored off, reads `dhw_enabled` true: 0 of 2 changed-window cases leave it off. The #4433 cases in `options_modbus_prefill` of `tests/config_flow_steps.py` hold it, and an untouched save still leaves it off.

**#4748 (R12-N12-flow-discards-input).** The class has no enumerator, so it closes on its members, all in this group, and on a census: `wizard_pages_keep_held_answers` holds a non-default value for every field of the six wizard pages `_wizard_fields` renders and submits each page untouched. The seventh caller, the first page, holds nothing before it. On the options side `_SAVES` has three finishers that write a preset, `_combi_preset_fill`, `_room_source_preset_fill` and `_apply_dso_catalog`; the first two already compared with the stored choice.

**Text.** Sentences that described the old behaviour are rewritten here, in part for #4523 (Reconfigure in `docs/setup.md`), D6-s11-08 (setup's pre-fill field texts) and D6-s11-13 (the review's text). What is left of each stays with its text group.

Alternatives that lost: writing held values back after each save still shows the shipped value; marking the token required on one page makes a price sensor setup impossible to submit; carrying the other source's value behind the page leaves a token nothing can clear; listing fault texts in `setup_slots.SLOTS` would let the assign service store a string under a list key.

**For the release notes.**

- The Swedish DSO tariff writes its rules and peak tariff once, when the product is chosen. Edits made afterwards stay. An install that keeps the product also keeps the row it has when a release brings a newer one; choosing none, saving, and choosing the product again takes the new one.
- An install that stores a lowest compressor frequency equal to or above the highest is refused at its next save of the power and solar sensors page, on the lowest field.

**The review of ad4e0112e61e, answered.** `quick_setup._shown` is `_configure_baseline`, so `python3 tests/closure.py no-copies` ends 0. `suggested_answers` takes the furnace from `wood_furnace_on`: a house whose furnace runs on its tank probe, with only the heated area changed, went from on to off and now stays on, and an explicit no still turns it off. The reviewer's sweep of 2304 stored mixes reads no fault at this head.

Behaviour a reader should know: a fresh setup has one page more. Any changed answer on Quick setup still re-derives the building values, as the page says.

## Head

ea9f52cb1c7e313eb499221595ceb0de757918df

Run at this head: `config_flow_steps.py`, `card.mjs`, `features_cycle.py`, `features_dhw.py`, `features_actuation.py`, `guard_pins.py`, and the flow golden, recorded again without a change. At its parent 6948fd98da60, from which it differs in one import of `tests/config_flow_steps.py`: `entities.py`, `features.py`, `doc_claims.py`, `assistant.py`, `features_surface.py`, `features_inputs.py`. The rest of the scope ran between e6be983db6 and 118477e930, before the questionnaire defaults moved back beside their fields and before the repair below

Every figure below was read beside f452357c7f3f660bd2367f16ba45f03e7cc067bb, the base of this stack.

## Mutation proof

PROOF custom_components/heatpump_optimizer/config_flow.py:3884 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit

`mutant_run.py --diff f452357c7f...HEAD` drew 125 mutants at e6be983db6, each run against `tests/config_flow_steps.py`; 10 survived:

- two are killed by checks added since: the review's last-step flag and the suggestion of the unanswered hot water question.
- two are the lowest frequency a frequency field takes, 1 Hz, on rows this diff only moved; `tests/golden.py` compares them.
- six have no behaviour to kill: two imports used in annotations, one unused import, one docstring, `field_label`'s expression against the same expression inlined, and the empty `_first_screen` in `__init__`, which the first page always overwrites.

The ledger's six `and`/`or` swaps on new lines, which that driver does not draw, were run by a spec: six killed. The line added since, which takes the furnace from `wood_furnace_on`, is the one whose absence fails the furnace cases on the base.

## Null control

With this diff's `tests/config_flow_steps.py` on the unchanged base, 53 checks of the seven new or changed sections fail and three sections stop on a page or a label the base does not have; all pass here. Each section holds its own control: with nothing held a page shows the shipped values, an untouched Quick setup and a bare post write nothing, a newly chosen product still writes its row, an entry with nothing undrawn has the same review text, and SEK and EUR ranges are unchanged. One golden moves, `config_flow`, float-free and claimed; no other does.

D12 matrix, axes the diff reaches: hot water (never answered, by its tank, stored off) x answer (unchanged, yes, no); wood furnace (never answered, inferred from a probe, stored off) x answer (unchanged, yes, no); zones (auto on one, auto on two) x another answer changed; wood tank (none, probes, probes and volume) x (one probe cleared, both cleared, unchanged) and wood furnace alone; each x after-save (menu, close). Price source (Tibber, sensor) x (fresh, Reconfigure to the same, to the other) x other value (none, kept, cleared). Frequency range (ordered, equal, reversed). Currency (SEK, EUR, HUF). Review (undrawn entity, none) x six languages. `tests/config_flow_steps.py` drives them.

## Figures

The finders' harnesses come from the refs `r12pre/find/D17-k1`, `D17-k2` and `D4-k2`, not this tree; each line gives the file's sha1, then base -> here. "Ported" is a copy that gives its made-up price sensor a price series and posts the price page, because the original stops at both ends on config-validation's check; it was read at both ends.

- #4447 keys lost, describe path 2 -> 0, thermal path 3 -> 0: `b_wizard_clobber.py`, sha1 497738b6f879, ported
- #4440 edits_lost 6 of 6 -> 0 of 6, null 0 -> 0, selection_writes 2 of 2 at both: `dso_product_reapply.py`, sha1 93dcdaf9fa06
- #4442 ignored 1 of 19 -> 0 of 19: `quick_setup_e2e.py`, sha1 85e74ce5cee7
- #4442 furnace on -> off when only the area changed, base; on -> on here; control with the answer stored on -> on at both. Read with the reviewer's furnace.py, sha1 f0730ff66de4, on its verdict ref
- #4442 domain, faults 0 here over 13824 cases. Read with the reviewer's quick_setup_sweep.py, its one call to `_shown` renamed, sha1 5af4d2a258d0, on its verdict ref
- #4435 offers_on_first 1 -> 0, offer_carried 1 -> 1: `b7_prefill_first_after_save.py`, sha1 3f0cffafdf37. Its `closes` stays 0, because the choice is no longer offered there.
- #4449 kept_not_shown 1 -> 0: `b_overview_slots.py`, sha1 0bda2d0f6023, ported, and pointed at `setup_slots.py`, where its table moved
- #4448 never_presented 5 -> 0 of 18 -> 12 documented fields: `b_prefill_reach.py`, sha1 a79d340966ca, ported
- #4416 unscaled 4 -> 0 of 11 money fields, refused_at_huf 4 -> 0, refused_at_sek 0 -> 0: `money_units.py`, sha1 ec874d7fa415
- #4417 accepted 1 -> 0 of 14 pairs: `inverted_pairs.py`, sha1 2fe220ceec45
- #4422 split_groups 4 -> 0, freq_split_sections 1 -> 0: `wizard_grouping.py`, sha1 9f85583df0c6
- #4424 required_free_no_default 1 -> 1, shortest path 4 -> 5 pages: `shortest_path.py`, sha1 40463dcaf3b1. It counts every field the schema refuses blank, required marker or not, so it cannot reach 0; what moved is the refusal, from the handler to the schema. The companion is `price_pages_ask_their_own_field`: own fields marked required on a page that asks them, 0 of 2 -> 2 of 2.
- #4449 class: every entity picker of the option registry, 67, is assigned and looked for on the review: `python3 tests/config_flow_steps.py`
- #4417 class: every pair of number fields named for a minimum and a maximum, held as `ordered_pair_refuses_inversion` in `tests/entities.py`
- #4416 class: the 11 money fields `money_units.py` finds all go through `_money`
- `python3 tests/config_flow_steps.py`: 1285 checks, all passing
- `python3 tests/structure.py`: class_excess_loc 16040 -> 16030, module_excess_loc 21169 -> 21167, recorded; no budget raised
- `tests/entities.py`: 2 of 3331 checks red, both named under `## Red checks`. `tests/features.py`: 6488 checks, all passing; three pins of the old money list and suggestions are moved here.
- Architecture score dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff f452357c7f`
- Scope beside the stack: MODE: SCOPED, 36 scripts run, 8 scoped out: `python3 tests/closure.py select --diff f452357c7f`. Every one was run by its own command and is green but for the red named under `## Red checks`; `stress.py` is left to CI, and this diff holds no solver module
- Goldens: 57 scenarios beside the stack, no unclaimed drift, no stale fixture: `python3 tests/env_drift.py --all f452357c7f`. `config_flow` is claimed and recorded again.
- Closures: `silent_mode.py` is recorded in the three scripts that read it, a red the stack carried: `python3 tools/pr/ci_predict.py --base origin/main` predicts none now
- `docs/img/setup/01-first-screen.png` is rendered again from the new strings: `node docs/img/setup/render_first_screen.mjs`

## Unpinned sites

The 32 sites this diff adds beside f452357c7f3f. Beside main the stack adds 245 more, listed by its own members.

- custom_components/heatpump_optimizer/comfort_band.py:121 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/comfort_band.py:121 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/comfort_band.py:121 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:1341 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:2062 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:2788 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:2800 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:2807 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:2815 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:2826 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:2826 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:2829 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3038 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3597 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3633 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3635 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3636 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3638 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:202 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:204 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:215 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:215 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:217 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:219 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:221 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:250 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:252 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:252 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:256 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:258 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/settings_index.py:216 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/topology.py:1242 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix

## Red checks

- `tests/entities.py`, "the unpinned total may only fall": 807 unpinned sites against a cap of 779. The 32 sites this diff adds are listed above, each killed here, and `mutation-autofix` pins them once the pull request exists. A cheaper detector exists and ran: `python3 tools/pr/ci_predict.py` names each one before the push.
- `tests/entities.py`, "R12 N-log-flood barrier owners": `series_error` in `price_model.py` calls `prices_from_entity_state` with no owner. Inherited: this diff does not touch that file, and the check's own rule, run over f452357c7f3f's sources, returns the same one call and no other. The stack's own run of this suite is the cheaper detector, and its owner is R12-SEAM-config-validation, which added the function.
- The stack's own history: 31 commits between main and f452357c7f3f carry a red run of `arch-score / arch-score`, `gate`, `governance / instrument-self-tests`, `governance / policy-docs`, `governance / wave-script`, `pr-contract / pr-contract`, `tests / closures`, `tests / fast (3.14, 1/4)`, `tests / fast (3.14, 2/4)`, `tests / fast (3.14, 3/4)`, `tests / fast (3.14, 4/4)`, `tests / mutation`, `tests / mutation-autofix`, `tests / nightly-status`, `tests / replay`, `tests / typing`. No commit of this group carries one, since none was pushed when they were read. Each belongs to the member pull request it ran on, and is answered there; nothing in this diff could have shown them sooner.

## Approval

Pending the approving review of `@tvofi` (`owner_gate`), and asked by the stack below, not by this group: #4909 updates step 9 of `dev/governance/dimensions/D15.md`. This group's diff touches no policy file. No approval is claimed here.

## Forward-carry

- A zone editor keeps the changed-answers rule and the auto-mode suggestion of `suggested_answers` in `custom_components/heatpump_optimizer/quick_setup.py`, and records the flow golden again after this group. `Carry: R12-NZONE-CONFIG-FLOW`. Carry: dismissed: that group is on the round-12 roster branch, which this check does not read, so its brief is told in the return
- The options rows of #4416 and #4422 in `custom_components/heatpump_optimizer/config_flow.py` are fixed here, so that group's brief drops both. `Carry: R12-MOVE-M4-OPTIONS-SCHEMA`. Carry: dismissed: on the round-12 roster branch too, and the coordinator ruled it on 2026-12-24

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
