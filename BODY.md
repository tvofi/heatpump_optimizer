R11-AI-SETUP-ASSISTANT-P3: design A of the approved AI setup assistant, the Home Assistant AI Task transport over part 2's core, built from the approved note design/r11-ai-setup-assistant-p3 7eab89ffce5f8429773a899dd2b2a4ca71885096 (`Design review: approve`, design-verdict 2cb42709). One `ai_task.generate_data` call per user action through `hass.services` (never `llm_api`, never attachments), a selector-typed `hpo-suggest/1` structure, a 60 s `asyncio.timeout`, and the answer handed as text to the same part 2 parsers, on four surfaces: the options assistant page, a first-time setup step, the `suggest_settings` action and the card's setup tab. Every surface is gated on the action being registered and an `ai_task.*` state carrying the generate-data bit (`assistant_flow.ai_task_available`); with that false, each renders, stores and calls exactly what part 2 does.

Evidence class: no finder harness (owner item; the parent design's). Steps 3's harness arm reads: none exists; the design's D12 matrix and null controls are the measurement, each a check in `tests/assistant.py` `test_ai_task_transport`.

Departures from the note, each forced by a measured check and raised here:
- The three upstream literals (`AI_TASK_DOMAIN`, `AI_TASK_SERVICE_GENERATE_DATA`, `AI_TASK_FEATURE_GENERATE_DATA`) sit in `assistant_flow.py`, not `const.py`: `tests/structure.py` read `module_excess_loc` +9 and `class_excess_loc` +4 with them in `const.py` and a config-flow step wrapper; `assistant_flow.py` is their only production reader (fixer.md step 17, a constant beside the module owning it), and the wrapper was required only by `tests/entities.py`'s label walk, which read `vars()` of the flow class alone (it failed `the label walk renders every step the catalogue labels [config.assistant_setup_ai_task]` without it); the walk now covers this package's classes in the MRO, so the mixin's method serves the step with no wrapper (`tests/config_flow_steps.py` 923/923). Both payments together bring the ratchet to PASSED with no budget change.
- The setup step's title is "AI setup assistant via an entity": the note's working name failed `tests/entities.py`'s sentence-case title check (D4-s3-06) in all six locales.
- Parse errors of the A path are reported on `base` (the answer field is empty on that path); the paste path keeps part 2's field.

README placement (design section 8, readme-placement): the A bullet sits in README.md `## Data and privacy` directly after part 2's "AI setup assistant (copy/paste, opt-in)" bullet.

Floor fact owed by the note (section 6): at 2025.6.0 an `after_dependencies` integration absent from the install does not fail setup. Read in the 2025.6.0 wheel (sha1 ab8e0f3e28de6588d37dac4a29c5fa9d57b573c9): `bootstrap.py` resolves after-dependencies with `ignore_exceptions=True` (`loader.py` `_resolve_integration_dependencies`: `if ignore_exceptions: continue`), the second resolve intersects them with the integrations being set up, and `setup.py` `_async_process_dependencies` skips an after-dependency not in `to_be_loaded`. Recorded as a comment block in `tests/ha_contract.py` beside the ai_task contracts.

## Head

79b6090b535efc999788d45ae70de0d0b81dc491 repairs `a160f9796f2ba3444cd3124fa8202858c54039dc` (base of the repair) with two commits; the rest of the diff is unchanged (`git diff a160f9796f...HEAD --stat`: `custom_components/heatpump_optimizer/assistant_flow.py`, `tests/assistant.py`, `tests/ha_contract.py`, plus the ledger files `--pin-killed` wrote). Measured on main 173db73555bcffc771bffa235a073468fe63deec, `date -u` 2026-12-17T08:49Z.

1. `tests / mutation` site `assistant_flow.py:634 BOOLOP` (now line 635, `elif not parsed.accepted and parsed.refused:` in `async_step_assistant_setup_ai_task`): no check drove an answer with BOTH an accepted and a refused row, the one input where `and` and `or` differ. New check "typed: setup mixed answer pre-fills the accepted row" (`tests/assistant.py` `test_ai_task_transport`) submits `two_zone` (accepted) beside `target_temp` (refused on the setup surface) and requires `quick_setup` with `{"two_zone": True}`; it resets `_assistant_setup_suggestions` first so the earlier row's value cannot satisfy it. The branch is live, not dead: the refusal-only check beside it reaches it.
2. `tests / nightly-ha (floor)`: reproduced in a Python 3.13 venv of the 2025.6.0 wheel (`pip install homeassistant-2025.6.0-py3-none-any.whl` plus `pycares<5`, which the wheel leaves unpinned), `tests/ha_contract.py --contracts-only`: `4 of 78 contracts FAILED`. The CI summary line names only the last contract; the four were the three ai_task constant contracts (`vacuous: reached none of its 1 assertions`: each asserted only under `if module is not None`) and the generate_data structure selector contract (`MultipleInvalid: extra keys not allowed @ data['multiple']`: 2025.6.0's object selector has no `fields`/`multiple`). The supported_features contract the log headline names passed at the floor: 2025.6.0 raises `MultipleInvalid: Unknown supported feature ...` where `homeassistant.components.ai_task` raises `ModuleNotFoundError`. Product at the floor: no generate_data service is registered, so `ai_task_available` is false and neither the step nor the field is offered (existing "floor:" checks). Repairs: the three constant contracts assert `module is None or <fact>` (the floor arm is guarded by `_ai_task()`'s own version assert); the structure contract, where ai_task is absent, asserts the floor refuses the object selector and returns.
3. Carry folded to this group by the orchestrator (roster `handoff/audit-r11-roster` 0560cbc5, docs truth audit): README.md's setup-flow figure (node `M`, its edges, the `<img>` alt text) showed a three-entry finish menu; `config_flow.async_step_finish_setup` offers Quick setup, AI setup assistant, AI setup assistant with an AI Task entity (only where `ai_task_available`), Continue setup and Finish setup now. The figure, alt text and the step-3 prose now name each; the PNGs were regenerated by the tracked generator (`NODE_PATH=$PWD/tests/pwlane/node_modules HPO_CHROMIUM=/opt/pw-browsers/chromium node docs/img/readme/render_mermaid.mjs` after `npm ci` of `tools/site` and `tests/pwlane`: `rendered 4 images with mermaid 12.4.1`; only the setup-flow pair changed bytes, the other two re-rendered identical, and the manifest's `mermaid` header now records the lockfile's 12.4.1). `tests/doc_claims.py` refused the first edge label (`'AI setup assistant with an AI Task entity (only when one can generate data)' but the button reads 'AI setup assistant with an AI Task entity'`); the condition moved into the node. Carry: R11-AI-SETUP-ASSISTANT-P3
   Reading the next release for the same class found a product crash: at 2025.7.0 (`homeassistant-2025.7.0` wheel), ai_task exists with the generate-data bit, so the step and field are offered, but `generate_data`'s schema has no `structure` key and `core.py` `async_call` re-raises `vol.Invalid`; `async_answer_from_ai_task` caught only `ServiceValidationError`/`HomeAssistantError`, so the flow raised. It now catches `vol.Invalid` as `unavailable`. Check "outcome: a generate_data schema without structure is unavailable".

d635df79d6834db2bb07f8b1e48809ae677bcd65; the figures were taken at 74ac8e7756 (assistant, mutation, archscore, card) and earlier commits of this branch where named; over 74ac8e7756 the head only deletes one `tests/mutation_ledger/` file and widens `tests/entities.py`'s label walk, and `tests/entities.py` was run at the head. Measured on main 3efca419f5cf325ea99f6190ce0aa23aa48b92f3, `date -u` 2026-12-17.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 3efca419f5...HEAD --mutant '<m>' --cmd 'env PYTHONPATH=tests/hastub:tests:custom_components python3 tests/assistant.py'`:

PROOF custom_components/heatpump_optimizer/config_flow.py:3000 LINE_REVERT: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/services.py:1633 LINE_REVERT: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit

Every drawn mutant of the diff's added production lines: `python3 tools/audit/seat/mutant_run.py --diff 3efca419f5...HEAD --path custom_components --max-mutants 120 --cmd 'env PYTHONPATH=tests/hastub:tests:custom_components python3 tests/assistant.py'` at the head: 101 drawn (`--list ... | grep -c ^MUTANT`), no SURVIVED line, rc 0. Null control: the same command at 6cd9508702, before the killing checks, printed 19 SURVIVED lines and rc 1 (the structure's required/multiple flags, the item guard, `or 0` in the feature read, the call's blocking/return_response flags, the non-dict response guard, the selector's return, the brief-failure return, the setup step's two error arms, a redundant `super().__init__` and an unobservable `ensure_ascii`). The last two sites were deleted; each other one has a check in `test_ai_task_transport` shown failing under its hand-applied mutation (three by the run's uncaught exception: the item guard, the response guard, the brief-failure return). `FakeServices` records `call_flags` so the call's `blocking`/`return_response` are asserted, not inferred.

Repair delta (over a160f9796f), both hand-applied since `mutant_run.py --list --diff <base>...HEAD` draws neither as `LINE_REVERT` (`--probe ... --mutant 'assistant_flow.py:116 LINE_REVERT'` refused: "is not a mutant this diff draws"):
- `assistant_flow.py:635` BOOLOP `and` -> `or`: `PYTHONPATH=tests/hastub python3 tests/assistant.py` rc 1, `FAIL typed: setup mixed answer pre-fills the accepted row  [assistant_setup_ai_task{'base': 'assistant_bad_format'}]`, `1 of 154 assistant checks FAILED`; unmutated rc 0, `ALL 154 assistant checks PASSED`; the same mutant with the check absent (a160f9796f's test file) is the CI survivor. Pinned by `python3 tests/mutation_table.py --pin-killed --base origin/main`: `pinned custom_components/heatpump_optimizer/assistant_flow.py:635 BOOLOP -- killed by tests/assistant.py`, `PIN KILLED: 1 pinned, 0 left unpinned`.
- `assistant_flow.py:116` revert to `except ServiceValidationError as err:`: `tests/assistant.py` rc 1, `voluptuous.error.MultipleInvalid: extra keys not allowed @ data['structure']` raised out of the flow (the 2025.7 crash); restored rc 0, `ALL 155 assistant checks PASSED`. The check was written first and failed the same way on the unrepaired code.
- Kernels: `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/assistant.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- `ha_contract.py` repairs, null control: the base's `tests/ha_contract.py` under the 2025.6.0 venv prints `4 of 78 contracts FAILED`; the head's prints `ALL 78 contracts PASSED`.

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
- Repair delta at 79b6090b535efc999788d45ae70de0d0b81dc491 (scope: `python3 tests/closure.py select --diff a160f9796f2ba3444cd3124fa8202858c54039dc`: `MODE: SCOPED -- 22 script(s) run, 20 scoped out`), each run with `PYTHONPATH=tests/hastub` (`tests/golden.py` with `GOLDEN_MODE=drift` against the merge base): rc 0 for `tests/arch_score_head.py`, `tests/assistant.py`, `tests/block_duty.py`, `tests/boost_duration.py`, `tests/config_flow_steps.py`, `tests/deployment_shape.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/env_drift.py`, `tests/features.py`, `tests/features_actuation.py`, `tests/features_inputs.py`, `tests/features_model.py` (run over the code delta before the README commits; `tests/doc_claims.py` re-run after them: `ALL 473 checks PASSED`). `tests/structure.py` (STRUCTURE RATCHET PASSED), `tests/ha_contract.py` and `tests/typing_ruler.py` ran separately (lines below and `## Red checks`). Left to CI, not run here: the rest of the scope list (`tests/features_plan.py`, `tests/features_surface.py`, `tests/finite_boundary.py`, `tests/golden.py`, `tests/harness_headers.py`, `tests/manual_plan.py`); the dispatch's ciproxy PASS at ffe643e7 covers them for the code under them, and this delta changes no solver or plan path
- `tests/assistant.py`: ALL 155 assistant checks PASSED (153 + the two repair checks)
- `tests/ha_contract.py --contracts-only` at the head: 2025.6.0 venv ALL 78 contracts PASSED (base: 4 of 78 FAILED); `/opt/hpo/venv-ha` 2026.12.2 ALL 78 contracts PASSED; stub `PYTHONPATH=tests/hastub python3 tests/ha_contract.py` ALL 125 contracts PASSED
- vacuous probe at the repair head, `--base $(git merge-base origin/main HEAD)`: `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (2 line revert(s), 0 hand-owed)`
- Refusal-only predicate seams, rule `grep -n "elif not parsed.accepted and parsed.refused" custom_components/heatpump_optimizer/assistant_flow.py`: 597 (paste setup step, on main at the merge base as line 498, not this diff's) and 635 (closed here)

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

- tests / typing: not run by scoped prepr (`PREPR_SKIP_CODE=1`); CI's own recipe run at this head (`python3 -m venv` (3.14), `pip install --require-hashes --no-deps -r tests/requirements-typing.txt`, `tests/typing_ruler.py --mypy`): `ALL 9 typing-ruler checks PASSED` (`errors did not grow`, `type_ignores did not grow`). Not red; nothing to answer.
- tests / closures: not run locally (`PREPR_SKIP_CLOSURES=1`, the owner's scoped-prepr ruling); `python3 tools/pr/ci_predict.py` at this head: `CI PREDICT: no closures, fast, governance or instrument red predicted against 870a610b0192`. Null control for that predictor is its own UNDER-SCOPED/INERT arms, which print a red line when a changed file is unclassified; none printed. `closures-autofix` covers the pull request. No countermeasure owed: no red has occurred.
- tests / mutation (run 49994898625, job 154107776665, at a160f9796f): the one site it refused, `assistant_flow.py:634 BOOLOP` (635 at this head), is killed and pinned in this delta (`## Head` item 1). Caused by this PR. The cheaper detector exists and did not run on it: `mutant_run.py --list` draws no BOOLOP for this line, so the diff's drawn-mutant run above could not report it; `mutation_table.py --pin-killed` names it locally (`1 new unpinned site(s) ... to drive`), which is the standing step the coordinator's 2026-12-09 term adds before handoff. No further countermeasure.
- tests / nightly-ha (floor) (job 154108332703; not in `merge_train.py owed-reds`): caused by this PR's contracts, repaired (`## Head` item 2). Cheaper detector: the floor wheel installs in a local venv in about 2 minutes and `tests/ha_contract.py --contracts-only` there reproduces the exact `4 of 78`; that recipe was not in a seat path. Recorded, nothing built: the floor lane already runs nightly on the pull request.


## Forward-carry

- 2025.7.0 carries `ai_task.generate_data` without a `structure` key (its wheel's `components/ai_task/__init__.py` schema: task_name, entity_id, instructions); 2025.8.0's `services.yaml` adds `structure`. At 2025.7 core's `async_call` re-raises the schema's `vol.Invalid`, which this branch's transport did not catch; it now maps to `unavailable` (see `## Head`). Carry: dismissed: closed in this diff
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

