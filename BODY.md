R11-AI-SETUP-ASSISTANT-P3: design A of the approved AI setup assistant, the Home Assistant AI Task transport over part 2's core, built from the approved note design/r11-ai-setup-assistant-p3 7eab89ffce5f8429773a899dd2b2a4ca71885096 (`Design review: approve`, design-verdict 2cb42709). One `ai_task.generate_data` call per user action through `hass.services` (never `llm_api`, never attachments), a selector-typed `hpo-suggest/1` structure, a 60 s `asyncio.timeout`, and the answer handed as text to the same part 2 parsers, on four surfaces: the options assistant page, a first-time setup step, the `suggest_settings` action and the card's setup tab. Every surface is gated on the action being registered and an `ai_task.*` state carrying the generate-data bit (`assistant_flow.ai_task_available`); with that false, each renders, stores and calls exactly what part 2 does.

Evidence class: no finder harness (owner item; the parent design's). Steps 3's harness arm reads: none exists; the design's D12 matrix and null controls are the measurement, each a check in `tests/assistant.py` `test_ai_task_transport`.

Departures from the note, each forced by a measured check and raised here:
- The three upstream literals (`AI_TASK_DOMAIN`, `AI_TASK_SERVICE_GENERATE_DATA`, `AI_TASK_FEATURE_GENERATE_DATA`) sit in `assistant_flow.py`, not `const.py`: `tests/structure.py` read `module_excess_loc` +9 and `class_excess_loc` +4 with them in `const.py` and a config-flow step wrapper; `assistant_flow.py` is their only production reader (fixer.md step 17, a constant beside the module owning it), and the wrapper was required only by `tests/entities.py`'s label walk, which read `vars()` of the flow class alone (it failed `the label walk renders every step the catalogue labels [config.assistant_setup_ai_task]` without it); the walk now covers this package's classes in the MRO, so the mixin's method serves the step with no wrapper (`tests/config_flow_steps.py` 923/923). Both payments together bring the ratchet to PASSED with no budget change.
- The setup step's title is "AI setup assistant via an entity": the note's working name failed `tests/entities.py`'s sentence-case title check (D4-s3-06) in all six locales.
- Parse errors of the A path are reported on `base` (the answer field is empty on that path); the paste path keeps part 2's field.

README placement (design section 8, readme-placement): the A bullet sits in README.md `## Data and privacy` directly after part 2's "AI setup assistant (copy/paste, opt-in)" bullet.

Floor fact owed by the note (section 6): at 2025.6.0 an `after_dependencies` integration absent from the install does not fail setup. Read in the 2025.6.0 wheel (sha1 ab8e0f3e28de6588d37dac4a29c5fa9d57b573c9): `bootstrap.py` resolves after-dependencies with `ignore_exceptions=True` (`loader.py` `_resolve_integration_dependencies`: `if ignore_exceptions: continue`), the second resolve intersects them with the integrations being set up, and `setup.py` `_async_process_dependencies` skips an after-dependency not in `to_be_loaded`. Recorded as a comment block in `tests/ha_contract.py` beside the ai_task contracts.

## Head

d635df79d6834db2bb07f8b1e48809ae677bcd65; the figures were taken at 74ac8e7756 (assistant, mutation, archscore, card) and earlier commits of this branch where named; over 74ac8e7756 the head only deletes one `tests/mutation_ledger/` file and widens `tests/entities.py`'s label walk, and `tests/entities.py` was run at the head. Measured on main 3efca419f5cf325ea99f6190ce0aa23aa48b92f3, `date -u` 2026-12-17.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 3efca419f5...HEAD --mutant '<m>' --cmd 'env PYTHONPATH=tests/hastub:tests:custom_components python3 tests/assistant.py'`:

PROOF custom_components/heatpump_optimizer/config_flow.py:3000 LINE_REVERT: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/services.py:1633 LINE_REVERT: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit

Every drawn mutant of the diff's added production lines: `python3 tools/audit/seat/mutant_run.py --diff 3efca419f5...HEAD --path custom_components --max-mutants 120 --cmd 'env PYTHONPATH=tests/hastub:tests:custom_components python3 tests/assistant.py'` at the head: 101 drawn (`--list ... | grep -c ^MUTANT`), no SURVIVED line, rc 0. Null control: the same command at 6cd9508702, before the killing checks, printed 19 SURVIVED lines and rc 1 (the structure's required/multiple flags, the item guard, `or 0` in the feature read, the call's blocking/return_response flags, the non-dict response guard, the selector's return, the brief-failure return, the setup step's two error arms, a redundant `super().__init__` and an unobservable `ensure_ascii`). The last two sites were deleted; each other one has a check in `test_ai_task_transport` shown failing under its hand-applied mutation (three by the run's uncaught exception: the item guard, the response guard, the brief-failure return). `FakeServices` records `call_flags` so the call's `blocking`/`return_response` are asserted, not inferred.

Checks shown failing on the defect they target and passing without it (null control 5): re-adding `supported_features: ["ai_task.AITaskEntityFeature.GENERATE_DATA"]` under `ai_task_entity` in `services.yaml` makes `tests/entities.py`'s offline floor-filter check print `services.suggest_settings.fields.ai_task_entity.selector: ai_task.AITaskEntityFeature.GENERATE_DATA names a module the floor is not recorded to have` (clean: `[]`), and `tests/ha_contract.py`'s services.yaml selector contract under `/opt/hpo/venv-ha` (2026.12.2) return `(False, "MultipleInvalid: not a valid option at 'supported_features'")` (clean: `(True, '')`). Null control 4 (forcing `ai_task_available` true with no service shows the options field) is a check in `tests/assistant.py`.

## Null control

1. No ai_task, assistant never opened: entry data and options unchanged (`tests/assistant.py` "null 1"); `GOLDEN_MODE=drift` against origin/main: `NO UNCLAIMED DRIFT: 57 scenario(s)`, `NO STALE FIXTURE: 57`; `node tests/card_drift.mjs`: `identical in all 50 states`; both claim files untouched (`git diff 3efca419f5...HEAD -- tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` prints nothing).
2. Stub registered, paste chosen: zero `ai_task` calls recorded ("null 2").
3. A paste with an AI Task entity present gives part 2's result ("null 3").
4. Availability forced true with no service: the field shows ("null 4"), so the gate is what hides it at the floor.
At the floor the options schema keys equal part 2's, `finish_setup` offers no AI Task option, the card tab's HTML is byte-identical (card checks "AI Task picker hidden ..."), and the action with `ai_task_entity` raises `assistant_ai_task_unavailable`.

D12 matrix (design section 5), each row an `R.check` in `tests/assistant.py` `test_ai_task_transport` or a `tests/card.mjs` case: HA version floor (no service) / typed (stub); `services.yaml` selectors at floor and typed (`tests/ha_contract.py` real contract + `tests/entities.py` offline floor-filter check); ai_task presence: service only, entity without bit 1, entity removed between render and submit; outcomes: valid output (parity with C), 60 s timeout (constant asserted 60 separately; a shortened limit drives the branch), `HomeAssistantError`, upstream `ServiceValidationError`, `data` not a dict, two value fields, no value field, numeric string in `value_text`, 13 items, strict-mode nulls; both sources on page and action; control surfaces options page / setup step / action / card; plant cells: every part 2 `page_cases` config through A and C with equal accepted/refused; six languages (`tests/entities.py` key parity per locale). Plant axes (buffer, secondary heat, mixing valve, DHW, emitters, zones, cooling, optional sensors) are not reached: catalog and brief are part 2's and the A path only changes the transport; they are covered through the parity row.

## Figures

- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/assistant.py`: ALL 153 assistant checks PASSED
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/config_flow_steps.py`: ALL 923 checks PASSED
- `node tests/card.mjs`: ALL CARD CHECKS PASSED (8 new AI Task cases)
- `node tests/card_drift.mjs`: identical in all 50 states
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py`: ALL 473 checks PASSED
- `PYTHONPATH=tests/hastub python3 tests/ha_contract.py`: ALL 125 contracts PASSED; `/opt/hpo/venv-ha/bin/python3 tests/ha_contract.py --contracts-only`: ALL 78 contracts PASSED
- `PYTHONPATH=tests/hastub python3 tests/golden.py` (drift vs origin/main): NO UNCLAIMED DRIFT: 57 scenario(s)
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/entities.py` at the head: ALL 3114 ENTITY CHECKS PASSED
- `python3 tools/audit/archscore/score.py --diff 3efca419f5cf325ea99f6190ce0aa23aa48b92f3 HEAD`: Architecture score: dS +0.0000 NULL
- `python3 /tmp/vp.py --repo . --head HEAD --base 3efca419f5 --body BODY.md` (round note's vacuous probe): VACUOUS-PROBE: PASS, rule A 0, B 0, C 0

## Architecture score

dS +0.0000 NULL at the head. At 6cd9508702 the score read dS -0.0283 WORSENS (`card_clone_copies` 100 -> 102): the card's Validate and new Ask handlers rendered the result identically; they now share one `suggest` helper (commit "card: Validate and Ask share one result renderer"), which removed the copies. `tests/structure.py` budgets were paid, not raised (see the departures above).

## Unpinned sites

Each is killed by `tests/assistant.py` in the drawn-mutant run under `## Mutation proof` (0 SURVIVED); the ledger pin is `mutation-autofix`'s, which mutates `custom_components/`.

- custom_components/heatpump_optimizer/assistant.py:827 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:830 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:834 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:844 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:847 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:849 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:94 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:114 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:116 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:434 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:434 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:436 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:436 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:440 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:458 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:477 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:614 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:616 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:626 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:628 BOOLOP: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:628 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:632 RETURN_DEL: pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:635 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1605 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1615 GUARD_OFF: pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1619 GUARD_OFF: pinned by mutation-autofix

## Red checks

- tests / mutation: predicted red by `tools/pr/ci_predict.py` on the 26 ADDED UNPINNED sites above and one STALE PIN (the options assistant's `if not answer:` guard, now `if not answer and not entity:`), whose ledger file this branch deletes. The cheaper detector already exists and ran: `prepr.sh`'s ci predict step names each site locally in seconds; `mutation-autofix` pins them on the pull request. No further countermeasure: its standing cost would duplicate that step.

## Forward-carry

- No earliest release carrying both `ai_task.generate_data` and ObjectSelector `fields` was read; a release in between that refuses the structure yields a `failed` error and nothing is written. Carry: dismissed: the failure mode is the designed error path, tested by the HomeAssistantError row
- Google's `_format_schema` treatment of nullable optional fields is unread; the rename rule takes absent or null alike (strict-mode nulls row). Carry: dismissed: both shapes are handled and tested
- A provider may log a bad reply itself (OpenAI does on JSON error); that is the provider's retention, named by the disclaimer. Carry: dismissed: outside this integration's code
- design/r11-options-flow-consolidation re-homes the options assistant page; whichever merges second re-runs the page-schema floor-vs-typed check (`tests/assistant.py` `test_ai_task_transport`) after its merge. Carry: R11-OPTIONS-FLOW-CONSOLIDATION
- `tests/card_browser.mjs` was run for the tab (design section 8, card-drift-browser) and did not complete here: the Chromium context was lost in `p9Grid` after 500 s, before the setup tab; CI runs it. Carry: dismissed: environment, not the diff

## Friction

- gate-scoping: cost: `tests/ha_floor.py record` fetches through `gh api` from home-assistant/core, which this session cannot reach; the answer for `cv.entity_id` was recorded by the same recorder from a cache populated out of the 2025.6.0 wheel (sha1 above), with `.absent` markers for the module-ness probes of class names the wheel lacks; the re-record also dropped three stale `helpers.typing` answers production no longer reaches. Carry: dismissed: one-off environment route, recorder unchanged
- builders: unclear: `tests/card.mjs`'s UX-HEALTH check (every `*_entity` field needs a `health.input_*` card label) fired on the new `ai_task_entity`, a service parameter and form picker, not a sensor input; it now excludes that one field name. Carry: dismissed: the key is the exact field name, so no sensor slot is silenced

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
