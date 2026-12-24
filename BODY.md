R12-SEAM-config-validation: every source a config or options flow accepts is tested before it is stored, the assistant's parsers refuse what they used to raise on, and per-entry state leaves `hass.data`. The shape is ADR-R12-010's; the start was `prework/r12/4463`.

Closes #4463
Closes #4465
Closes #4504
Closes #4498
Closes #4506
Closes #4469

- **#4463** `price_entity_error` reads a chosen price entity with `prices_from_entity_state`, the reader setup uses, at the user step, reconfigure and the options entities page. An unreadable one is a translated form error. The entity already in force is not re-read, so a feed that is down does not block an unrelated edit.
- **#4465** `identity_update` raises `AbortFlow("already_configured")` when another entry holds the plant, so both options save paths and reauth store nothing. `assign_entity` judges every target before it writes one, and refuses with `assign_entity_duplicate`.
- **#4504** A Tibber token check that could not be made logs one debug line: the exception's type, or the HTTP status. The message and the traceback are left out, because either can quote the token.
- **#4498** The envelope refuses deep nesting and lone surrogates, a number too large for a float is out of range, and AI Task data JSON cannot carry is no answer. A refused container or an integer past 64 bits is shown by its type, so the service can send its reply. `debugger._parsed` and `_read_stores` refuse deep nesting.
- **#4506** A reason is cut to 800 characters before its link patterns run.
- **#4469** The staged proposal is keyed by `entry.runtime_data`, the worker-fallback streak sits on the coordinator's existing solve gate, and the scenario backfill gets its inputs as arguments. Three `hass.data` buckets and their hand cleanups are gone.

Alternatives that lost: a form error for #4465 would need every page that can hold an identity slot to judge it, where the abort is raised in the one place all writers pass; re-reading a stored price entity on every save refuses an edit nobody made; the coordinator in a context variable for #4469 would be kept alive by any task that copied the context, so the gate is held instead; linear link patterns for #4506 change which texts match.

Behaviour changes a reader should know: an options save, a reauth or an `assign_entity` call that would copy another entry's heat pump is now refused where it was stored. #1799 B1 had chosen to store it under the old id, and its check in `tests/entities.py` is changed with it.

Scope: the six issues above, as this seat's brief names them. The plan's revision 11 also lists D17-s2-02, D10-s1-03, D17-s1-04, D4-s2-02, D4-s2-04 and D12-s3-05 under this group; they are part 2, handed off on top of this head at `handoff/r12-fix-config-validation-p2`.

## Head

9c9b00685e9b1f83ad085cdbfec05ef31bd56132

The head merges main at 9f4fa043ef2479bdf117be9265ed451635d18163, for a conflict in `tests/structure_budgets.json`. The scoped gate, the harnesses, the structure and the score are measured on bd7517c84be1, 2026-12-24 06:22 UTC. The mutants were drawn and run at b7adcdb326fccc7d1a31d553380830dc8ce465c2, whose production diff against its own merge base has the same `git patch-id` as this head's. The one commit after bd7517c84be1 is the audit scope below; only `tests/entities.py` reads it, and it was run again at the head.

## Mutation proof

PROOF custom_components/heatpump_optimizer/config_flow.py:550 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit

The other drawn mutants of the diff (`mutant_run.py --diff`, 118 drawn, each run against the script that covers its file) were killed, but for these. Dispositions:

- four in `assistant.py` (the shown value of a duplicate, unsuggestible and inactive key; the 800 cap) and five on the streak (reset, tag at either solve, entry id): checks were added, and each was re-run and killed.
- three on the ledger load's hand-over to the backfill: killed by the R11-HOTFIX-10416 cycle in `tests/entities.py`, which now runs the ledger's load.
- `services.py` `stage_proposal` call: killed by `tests/assistant.py`.
- no behaviour to kill: a reverted docstring, two reverted import lines, a bare annotation in `async_step_user`, and a revert that only defines the unused `_RUNTIME_KEY`.

## Null control

At the merge base the finders' harnesses read the defect: 3 of 3 unreadable price entities accepted, 2 duplicate plants stored, 5 of 5 failed token checks silent, 4 + 6 + 5 hostile answers raised, growth ratio 16.07 where linear is 4, 3 entry-keyed buckets. Each harness's own control is unchanged at both ends: a readable price entity is accepted, a good token is `ok` with nothing logged, ordinary nesting is parsed. The goldens do not move, so an install that sets none of these keys plans as before.

D12 matrix, axes the diff reaches: price source (tibber, entity) x seam (user, reconfigure, options) x entity state (absent, unavailable, plain number, series) x (new, in force), and entries (one, two) x identity write (options save to menu, options save and close, reauth, `assign_entity` on one entry, on all) x (held, free). `tests/config_flow_steps.py` drives them in `price_entity_is_read_before_it_is_saved`, `reconfigure_keeps_a_price_entity_that_is_down` and `a_plant_another_entry_holds_is_refused`.

## Figures

Harnesses come from the finders' refs `r12pre/find/D10-k1` and `r12pre/find/D1-k3`, not this tree; each line gives the file's sha1.

- #4463 untested_accepted 3 -> 0, options_untested_saved 1 -> 0, readable_accepted 1 -> 1, setup_not_ready 1 -> 1 (setup still refuses a bad entry, as it should): `B_price_entity_untested.py`, sha1 57ae49005adb
- #4465 dup_saved 2 -> 0, setup_dup_aborted 1 -> 1: `B_options_identity.py`, sha1 42c165e54ce3
- #4504 silent 5 -> 0, null_control_records 0 -> 0: `tibber_token_silent.py`, sha1 bb1862e2a900
- #4498 escaped 4 -> 0: `assistant_escape.py`, sha1 9460f9981c53; escaped 6 -> 0: `assistant_nesting.py`, sha1 da858e140070; envelope 2 -> 0, number 2 -> 0, debugger 1 -> 0, null 0 -> 0: `json_guard_escapes.py`, sha1 6f50911a9e13
- #4506 growth_ratio 16.07 -> 1.08, null_growth_ratio 3.73 -> 2.20: `reason_quadratic.py`, sha1 5067e4c66289
- #4469 entry-keyed buckets 3 -> 0 with 3 of 3 writers run at both ends. `A_runtime_data.py` (sha1 fe099cb96eff) drives functions this removes, so it reads 3 at the base and cannot run at the head; the figure is a port of its metric over either tree's writers, sha1 65668a6e55a5, kept out of the tree under the instrument freeze.
- #4465 class: 13 functions write a config entry; 4 judge the identity through `identity_update`, reconfigure judges it a step earlier, 8 cannot change it and say why. Held by the entry-writer census in `tests/config_flow_steps.py`, registered as `plant_identity_held` in `tests/entities.py`.
- #4498 class: `python3 tools/audit/enumerate.py d1-parsers` lists 8 JSON sites. Closed here: `_parse_json_envelope`, `_read_stores`, `_parsed`. Already guarded: `_parse_ecl110_state`, whose caller handles what it documents raising. Not hostile input: the packaged strings in `services.py`, and three in-memory copies in `SnapshotRing.take`.
- #4504 class: `config_flow.py` has 3 broad excepts; the other 2 already log.
- #4469 class: the plan handover and its stamp stay in `hass.data` under the entry id, because they must outlive `runtime_data` across a reload.
- #4498 domain: every setup key and one unknown key against 19 hostile values, in `test_hostile_answers` of `tests/assistant.py`.
- Architecture score: dS +0.0000 NULL: `python3 tools/audit/archscore/score.py --diff 9f4fa043ef24`
- Structure: class_excess_loc 16306 -> 16294, max_class_loc 7381 -> 7379, module_excess_loc 21452 -> 21424, recorded; none raised: `python3 tests/structure.py`
- Scope: MODE: SCOPED, 39 scripts run, 5 out, 38 green and `tests/stress.py` red on 1 of its 136 checks, a timing one: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=9f4fa043ef24 tests/run.sh` at bd7517c84be1.
- That check, "its report costs less than one reference solve", read 72.2 ms against 58.5 ms while other jobs ran on the box. It times the room history, which this diff does not touch. Measured alone, 16 samples each at main and at the head, the report took 14 to 20 ms and the solve 29 to 35 ms on both, and it passed in all 32: `_room_history_at_scale()` beside `reference_solve()` of `tests/stress.py`. The whole script was not run again at this head.
- Audit scopes: D5 s2 held 4509 units against 4500, so `dev/audit/config/scopes.json` takes the two lines of `handoff/r12-fix-4843-scope` (69b4891c) byte for byte: `python3 tools/audit/check_scopes.py --repo .`
- Goldens: no drift, no claim: `python3 tests/env_drift.py --all 9f4fa043ef24` and `node tests/card_drift.mjs 9f4fa043ef24`, both in that run.
- `tests/ha_floor_names.json` gains one answer, `AbortFlow` at 2025.6.0, from `python3 tests/ha_floor.py record` with its cache filled from the tagged upstream source.

## Unpinned sites

- custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:472 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:472 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:2755 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:2760 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3348 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3663 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3666 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:445 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:450 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:453 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:458 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:467 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/scenario_offer.py:627 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/scenario_offer.py:627 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1107 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1116 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/solve_gate.py:122 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix

## Red checks

- `mutation`: red by construction on the 21 sites under `## Unpinned sites`. The cheaper detector is `tools/pr/ci_predict.py`, which named them before the push at no standing cost; mutation-autofix pins a killed site after it.
- `tests / mutation` at 9c9b00685e9b: red by construction on the 21 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
