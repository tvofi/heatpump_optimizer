A house can be split into zone groups from setup and from Configure, and the AI setup assistant can propose them. The shape is ADR-R12-032; no design round was owed.

stacked on ea9f52cb1c7e313eb499221595ceb0de757918df (`handoff/r12-fix-config-flow-input`) and 18316ac139aae34ba22847e37cf577de8c60dd02 (`handoff-wip/r12-batch-c-close`), merged as 57ec0ec716. Nothing here lands before both, and the group lands after batch D.

- **Editor.** *Thermal model & zones (expert) → Zone groups* lists the zones; a second page describes one: name, room thermometers, what heats it, floor area, heat loss against the rest of the house, a day and a night target. The full wizard opens the same two pages from its zone page, and asks there for the room thermometers, which it asks nowhere else.
- **What is derived.** `zone_answers.build_groups` splits the house's air mass and slab by floor area, its heat by heat loss, and its one inter-zone conductance over the pairs of zones by the product of their areas. Two zones get exactly the two-floor model's conductance.
- **A room without an emitter** must have its own day target (the carry from the nzone-solver review, item nz4-1). That review read the plan heating the other rooms to 24.7 C to hold such a room at 21 C. This base does not hold that solver, so the figure is the review's and is not re-measured here; what is measured is that the form, the wizard and the assistant each refuse such a zone.
- **The quick toggle.** One zone or two stays the default and is untouched. While groups are stored they win over it in `ThermalParameters`, so the toggle is hidden then instead of doing nothing; removing all zones brings it back with its earlier answer.
- **`hpo-suggest/1`.** The options assistant can answer one structured setting, the whole list of zones, offered only where room thermometers are configured. Rooms and current zones are numbers: no entity id and no label enters the brief. The review page approves the list as a whole. The setup assistant does not get it, because setup has no thermometers at that point. The format string is unchanged.
- **Stage B.** `actuation_slot` is in no form, string, placeholder or brief, and a stored one survives every edit of its zone.
- **The id `both`** (note of 24 December from fix-nzone-cycle-surface-p2). A room source reads the zone name `both` as every zone, so a group stored under that id could not be named. A new zone called Both, and one renamed to it, never get the id. An entry that already holds it keeps its zones, setup logs in one sentence how to change it, and the next save gives it another id and keeps what no form shows. Refusing it at load would have dropped the other zones of the house with it.
- **D6-s8-01.** A setup reply whose every suggestion is refused was reported as a bad format, pasted or from an AI Task. It now says the reply was read and refused. The rest of that finding stays with its text group. No sentence of the other findings carried to this group describes behaviour this diff changes.

Alternatives that lost: flow mixins, as the assistant has, put every line into two classes already past the size limit, so each open flow holds one editor object and the classes take its step functions, as they do from `settings_index`. Asking for shares in percent makes the household keep a sum at 100; areas and a factor need no sum. A YAML field for the list would have shown the reserved slot. Clearing the stored groups when the toggle changes would delete answers nobody asked to delete.

For the reviewer:

- The masses, slab and conductances are written when the zones are saved. A later change to the house's own figures reaches them at the next save; `docs/configuration.md` says so.
- The questionnaire path of the wizard does not pass the zone page, so an install made that way opens the editor under Configure.
- `services.py` changes in one expression: the staging service reports the current zones in the assistant's form, not as entity ids and labels.
- `tests/hastub`'s select accepts `{value, label}` options, as Home Assistant's does.
- Whether a real AI Task provider fills the nested object field `value_zones` is not measured; the stub only checks its shape.

## Head

f756df06684dc4f863a6d11abd25bf814259e587

The suites below ran at its parent 6b760a41b14f, from which it differs in one deleted pin under `tests/mutation_ledger`.

Every figure below was read beside 57ec0ec716, the merge this branch starts from.

## Mutation proof

PROOF custom_components/heatpump_optimizer/config_flow.py:2010 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit

The command: `python3 tools/audit/seat/mutant_run.py --probe --diff 57ec0ec716...HEAD --cmd 'python3 tests/features_surface.py' --mutant 'custom_components/heatpump_optimizer/config_flow.py:2010 LINE_REVERT'`. The line hides the two-zone toggle while groups are stored.

The two mutation passes over this diff's added lines left no survivor with behaviour; the checks that killed the first pass's survivors are in `tests/features_surface.py` and `tests/assistant.py`. The sites are under `## Unpinned sites`.

## Null control

On 57ec0ec716 the setup reply whose only suggestion is refused gives `assistant_bad_format`; here `assistant_all_refused`. A reply that is not `hpo-suggest/1` gives `assistant_bad_format` at both.

Before the id `both` was reserved, the three cases (a new zone, a renamed one, a stored one) all read `both`, and setup said nothing: 2 of 1169 checks of `tests/features_surface.py` failed. An entry with other ids logs nothing.

An install that stores no zones: finishing the editor empty writes no key in any cell of the matrix; without room thermometers the assistant's catalog, brief, prompt and AI Task structure are the same bytes as before; one golden moves, `config_flow`, float-free, claimed and recorded, and no other does.

D12 matrix, the axes this diff reaches: house (one zone, two zones on, two zones from the floor keys) x plant (no valve, throttling valve, slab fed direct, buffer as store, wood tank) x hot water (off, on), 30 cells. In each, three zones (radiators, underfloor, no emitter with a target) go through the editor; the stored groups load, a rebuild from them changes nothing, the slab mass and the inter-zone conductance add up to the house's, the bypass follows the plant, and removing them gives back parameters equal to those before. Two further checks hold that the cells reach both values of each axis, and that a wood tank added later drops a stored bypass at the next save. `tests/features_surface.py` drives them.

## Figures

- D6-s8-01, a setup reply whose only suggestion is refused: `assistant_bad_format` -> `assistant_all_refused`: `python3 tests/assistant.py`
- D12 matrix, 30 cells, none wrong: `python3 tests/features_surface.py`
- `python3 tests/features_surface.py`: 1174 checks, all passing
- `python3 tests/config_flow_steps.py`: 1291 checks, all passing
- `python3 tests/assistant.py`: 214 checks, all passing
- `python3 tests/features_inputs.py`: 254 checks, all passing
- `python3 tests/doc_claims.py`: 488 checks, all passing
- `tests/entities.py`: 7 of 3337 checks red here, 8 of 3336 on the base, all named under `## Red checks`; the one that went is the module map, which now lists `zone_learning.py` too
- `tests/features.py`: 1 of 6488 checks red, the same one on the base
- `tests/harness_headers.py`: 119 checks, all passing; 4 of 119 red on the base, from the same missing module-map line. `dev/audit/rounds/round4/D6/claims.json` and its table are regenerated by their harness
- Goldens: 57 scenarios, no unclaimed drift: `python3 tests/env_drift.py --all 57ec0ec716`, and the same beside main's 4230235afbe0
- `python3 tests/structure.py`: class_excess_loc 15612 -> 15606, inherited_excess_loc 891 -> 884, module_excess_loc 20249 -> 20246, recorded; no budget raised
- Closures: the committed table covers fresh recordings of the two changed scripts, and `python3 tools/pr/ci_predict.py --base origin/main` predicts no red
- Beside main the scope is MODE: FULL, because the stack changes `tests/closure.py`. Beside the base the selected scripts were each run by their own command and are green but for the reds named below: `python3 tests/closure.py select --diff 57ec0ec716`
- Seven ledger pins are deleted: each names a source line this diff edited or moved, and `ci_predict.py` listed it as a stale pin. Each statement was mutated at its new place and is killed there. Five fall to the pin's old killer; the two of the wizard's zones page moved to `zone_flow.py`, where `tests/features_surface.py` kills them

## Unpinned sites

The 138 sites this diff adds beside 57ec0ec716. Beside main the stack adds more, listed by its own members.

- custom_components/heatpump_optimizer/assistant.py:341 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:367 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:369 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:385 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:458 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:486 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:494 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:576 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:576 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:685 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:965 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:971 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:975 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:977 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:989 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:989 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:226 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:259 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:264 GUARD_OFF: no behaviour: without_zones on a catalog that holds no zones is the same catalog, so the second render raises the same ValueError
- custom_components/heatpump_optimizer/assistant_flow.py:266 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:359 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:399 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:399 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:401 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:415 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:418 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:423 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:425 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:1207 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/entry_config.py:125 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:100 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:102 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:104 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:106 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:106 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:108 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:108 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:110 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:110 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:112 RETURN_DEL: no behaviour: falling off the end returns the same None
- custom_components/heatpump_optimizer/zone_answers.py:120 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:127 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:129 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:129 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:134 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:141 CLAMP_DROP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:141 CLAMP_DROP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:142 CLAMP_DROP: unreachable difference: answer_problem refuses night above day, so day is the maximum of day and night
- custom_components/heatpump_optimizer/zone_answers.py:142 CLAMP_DROP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:157 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:159 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:179 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:181 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:187 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:196 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:204 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:206 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:243 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:267 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:280 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:280 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:280 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:282 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:288 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:291 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:291 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:291 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:294 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:298 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:301 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:303 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:307 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:307 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:310 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:314 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:314 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:324 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:324 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:324 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:329 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:332 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:334 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:336 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:39 GUARD_OFF: no behaviour: a TYPE_CHECKING import guard
- custom_components/heatpump_optimizer/zone_answers.py:68 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:73 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_answers.py:83 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:116 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:128 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:128 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:131 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:147 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:152 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:154 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:158 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:160 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:163 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:163 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:164 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:171 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:179 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:181 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:183 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:196 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:199 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:202 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:213 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:219 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:233 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:238 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:246 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:258 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:261 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:261 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:263 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:267 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:272 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:276 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:281 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:289 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:293 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:298 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:300 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:304 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:310 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:313 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:318 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:323 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:330 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:336 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:341 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:341 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:353 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:46 GUARD_OFF: no behaviour: a TYPE_CHECKING import guard
- custom_components/heatpump_optimizer/zone_flow.py:71 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:73 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:92 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/zone_flow.py:95 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix

## Red checks

- `tests/entities.py`, "the unpinned total may only fall": 1301 unpinned sites against a cap of 779, of which 1163 are the base's. Each of the 138 added here is listed above, and `mutation-autofix` pins the killed ones once the pull request exists. The cheaper detector exists and ran: `python3 tools/pr/ci_predict.py --base origin/main` names them before the push.
- `tests/entities.py`, "tests/features.py keeps the freeze" and its two null controls (copy; copy, aliases): inherited. Two spans sit in seam scripts away from their recorded home, in `tests/features_actuation.py` and `tests/features_plan.py`. The base prints the same lines, and this diff touches neither file. The cheaper detector is that suite's own run at the stack's merge.
- `tests/entities.py`, the three "R11 N-confounded-learner barrier" checks: inherited. `_load_scalar_learners` in `coordinator.py` is unlisted. The base prints the same, and this diff does not touch `coordinator.py`. The same run at the merge is the cheaper detector.
- `tests/features.py`, "#1523 class check": inherited. The disposition `_apply_split` is stale; 1 of 6488 at the base and here.
- `tests/stress.py`, "no scenario exceeds its own recorded cost by the budget factor": inherited, and this machine's. `light_new/winter` reads 58.0x its reference here and 62.0x on the base, against 55.0x; 1 of 136 at both. This diff holds no solver module. The nightly run is the cheaper detector.
- `tools/pr/prepr.sh` step 3f10, `check scopes`: D5 s2 holds 4615 units against 4500. The base holds 4596, so the cap was passed before this branch, which adds 19 in `tests/features_surface.py`. The repair of `handoff/r12-fix-4843-scope` (69b4891c), moving `tools/release` out of that seat, is already in the stack, whose file is newer than that commit's; copying it whole would undo later lines. No scope is edited here. The step itself is the cheaper detector.
- `tools/pr/prepr.sh` step 7d: beside main it counts 775 unpinned sites and asks for the stack's as well. This body lists its own.
- The stack's own history was not read in this box: the body lint prints `skip red-history` as UNCHECKED here, by the orchestrator's note of 24 December, and the pull request's own `pr-contract` reads it.
- `tests / mutation` at f756df06684d: red by construction on the 775 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Architecture score

dS +0.0000 NULL beside 57ec0ec716: `python3 tools/audit/archscore/score.py --diff 57ec0ec716`. An earlier head of this branch read -0.0478, from three repeated literals and one reflective write; the ranges now have one table, a zone name is the plain text field the registry uses, and an open flow holds its editor as an attribute.

## Approval

No policy file is touched. No budget is raised. No approval is claimed here.

## Forward-carry

- The option rows of the zone editor are built by `zone_flow.py`, not by the option registry, because a list of zones has no single field. A declarative options schema has to take them as a page of its own kind. `Carry: R12-MOVE-M4-OPTIONS-SCHEMA`. Carry: dismissed: that group is on the round-12 roster branch, which this check does not read, so its brief is told in the return
- The card, `ROADMAP.md` and the README's feature text do not name zone groups yet. `Carry: R12-NZONE-CARD-DOCS`. Carry: dismissed: on the round-12 roster branch too, whose brief already owns those files

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
