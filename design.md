# Design: R11-AI-SETUP-ASSISTANT-P3 (design A: AI Task transport over part 2's core)

Inherits the approved parent note design/r11-ai-setup-assistant c2f7dd7b69eaf092becf8ea31334ce0e237398c5 (`Design review: approve`, verdict 4ff78a55a01b9a6b6fad7888215a70794d6eb9ec) and, where it points back, its revision 1 f37d7043a1 section 3 ("A's call", "Disclaimers", "Minimum model capability"). Nothing the parent settled is re-opened: catalog, path table, parser, shape guard, page save table, review, staging slot, admin-only actions and the mixin seam stand as merged. This note settles only what A adds. Base: 3c9e55217d209d7f9ff5726a3cfe9473d2d1d8ee (part 2 merged as #4314); code read there. `origin/main` is 3efca419f5, the v10.4.13 stamp, whose diff touches only the version, notes and claim files. Upstream read: Home Assistant 2026.12.2 in `/opt/hpo/venv-ha` (the typed version). Evidence class: no finder harness: owner report (parent's). `AF` is `custom_components/heatpump_optimizer/assistant_flow.py`, `CF` is `config_flow.py`, the card is `www/heatpump-optimizer-card.js`. Names in *italics* are new. **Revision 1** answers design-verdict/r11-ai-setup-assistant-p3 64ae3865bc (revise a84b613a84, point 1: the `services.yaml` floor row) in sections 3, 5 and 6, and folds the verdict's five fixer notes into section 8; nothing else changed. Code base for the revision: 3efca419f5cf325ea99f6190ce0aa23aa48b92f3 (`origin/main`, diff over 3c9e55217d touches only version, notes and claim files).

## 1. Facts at the base and upstream

- Part 2 entry points that A feeds: `parse_tuning_answer(raw_text, catalog, stored, shape_fn)` and `parse_setup_answer(raw_text)` in `assistant.py` take text. A number must be an int or float and a boolean a bool. A numeric string is refused as wrong-type, never coerced. `render_setup_prompt(brief, language, notes="")` already takes free text. The options step `async_step_assistant` (`AF`), `ConfigAssistantMixin.async_step_assistant_setup` (`AF`), `handle_suggest_settings` (`services.py`, schema `answer` Required) and the card's `attachSetupAssistant` are the four surfaces. The card's `attachSetupAssistant` calls `suggest_settings` with `{answer, stage}` through `callService(..., true)`.
- `async_step_finish_setup` (CF:3000) builds its menu from a dict with `assistant_setup` always present. `manifest.json` `after_dependencies` is `mqtt`, `recorder`. `hacs.json` floor is 2025.6.0, which has no ai_task integration.
- Upstream `components/ai_task/services.py:79-93`: the generate_data action is SupportsResponse.ONLY. Its schema has keys `task_name`, `entity_id`, `instructions`, `structure` and `attachments`, with extra keys prevented, and no llm_api key: llm_api exists only on the Python `async_generate_data` (`task.py:173`). Each structure field is `{description?, required?, selector}`. The response is `{conversation_id, data}`. Core neither validates `data` against the structure nor applies a timeout. `ServiceValidationError` is raised for no entity, entity not found and entity lacking GENERATE_DATA (`task.py:119-162`). AITaskEntityFeature.GENERATE_DATA is 1 (`const.py:43-56`).
- `helpers/llm.py:633-786`: NumberSelector maps to `number`, BooleanSelector to `boolean`, TextSelector to `string`, SelectSelector to a string `enum`. ObjectSelector with `fields` and `multiple` maps to an array of objects with only `required` fields listed. No selector maps to an untyped value. OpenAI's strict mode makes every optional field required and nullable (`openai_conversation/schema.py:234-263`). Ollama keeps optional fields optional. Each provider `json_loads` the reply and raises `HomeAssistantError` on bad JSON. No provider bounds the generate read: OpenAI none, Ollama a connect-only 5 s, Google 10 s on its client.

## 2. Owning seam

Unchanged from the parent's section 2: `AF` owns the ai_task call. The new pure parts go in `assistant.py`: the structure literal and the mapping from structured data to answer text. They are plain dicts with no `homeassistant` import. `CF`, `services.py` and the card only call `AF`. No concern gains a second owner.

## 3. Shape

**Availability** (*ai_task_available(hass)* in `AF`). True when `hass.services.has_service("ai_task", "generate_data")` holds and at least one `ai_task.*` state has bit 1 in `supported_features`. It reads only `hass.services` and `hass.states`. No upstream module is imported, because none exists at the floor. The domain, action and feature bit are literals in `const.py`, pinned to upstream by `tests/ha_contract.py`.

**Structure** (*suggest_structure(keys)* in `assistant.py`, pure). It has two fields:
- `format`: a select with the one option `hpo-suggest/1`, required.
- `items`: an object selector with `multiple` and these fields:
  - `key`: a select over the catalog's keys, or over the setup catalog's keys for setup. Required.
  - `reason`: text, required.
  - three optional value fields: *value_number* (number), *value_boolean* (boolean) and *value_text* (text).

One value field per JSON kind is the only way a selector-typed schema carries the parser's three kinds without coercion (section 1). **Answer mapping** (*answer_from_structured(data)*): data that is not a dict gives the parser's unknown-format. In each item, exactly one non-null value field is renamed to `value`. With none or several, the item is passed through with its fields as returned, so the parser's exact-key check refuses it as malformed-item. The result is `json.dumps` text, handed unchanged to the same parse function as C. No value is converted or rounded, and no key is added beyond the rename. A caps no item count in the structure (no selector carries one), so the parser's too-many-items still refuses.

**The call** (*async_answer_from_ai_task(hass, entity_id, instructions, keys)* in `AF`):

```
await hass.services.async_call("ai_task", "generate_data",
    {"task_name": <fixed English literal>, "entity_id": entity_id,
     "instructions": instructions, "structure": suggest_structure(keys)},
    blocking=True, return_response=True)
```

The call runs inside `asyncio.timeout(60)`. The data's key set is exactly those four: llm_api is never passed and attachments never sent. `instructions` is byte-identical to the prompt the page shows (`render_tuning_prompt(brief, lang)`, or `render_setup_prompt(brief, lang, notes)`). On success it returns `answer_from_structured(response["data"])`. Errors are mapped to one *AssistantTransportError* with two kinds:
- unavailable: availability false, or `ServiceValidationError` from upstream.
- failed: `TimeoutError`, `HomeAssistantError`, or a response that is not a dict.

The caller turns each into one form error or one action error. Nothing is written and no repair issue is raised (parent invariant 6). Nothing of the prompt, response or reasons is logged (parent invariant 3).

**Surfaces.**
1. *Options page* (`async_step_assistant`, submit 1). When available, an optional entity selector (domain `ai_task`, supported_features GENERATE_DATA) joins the paste field; the feature filter is allowed here only because this selector is built in Python and only when availability holds, so the floor never resolves it, and its description carries the A disclaimer. A submit with only the entity calls the transport with the shown prompt and goes on to the review exactly as a paste does. Both filled is the error *assistant_one_source*. Neither filled is today's back-to-menu. When not available, the schema is byte-identical to part 2's.
2. *First-time setup.* `finish_setup` gains *assistant_setup_ai_task* only when available. Its step, in `ConfigAssistantMixin`, shows the setup prompt, an optional free-text description passed as `notes`, the entity selector and the A disclaimer. The transport's answer goes through `parse_setup_answer`, then to `quick_setup` as C does. The entity pick and the notes are flow-local and never stored (class N-entry-data-placement).
3. *Action* `suggest_settings`. `answer` becomes Optional, and a new optional *ai_task_entity* (`cv.entity_id`) is added. The handler needs exactly one of the two, else `ServiceValidationError` *assistant_one_source*. With the entity, the handler builds the prompt from the same brief it returns and calls the transport. Unavailable or failed raises `ServiceValidationError` or `HomeAssistantError` with the keys *assistant_ai_task_unavailable* and *assistant_ai_task_failed*. The response keys are unchanged. `services.yaml`: `answer` loses `required`, and *ai_task_entity* has an entity selector filtered by `domain: ai_task` **only**. No `supported_features` filter: upstream resolves that string by importing `homeassistant.components.ai_task` (helpers/selector.py:92-120, ModuleNotFoundError -> Invalid), `services.yaml` fields are validated on load (helpers/service.py:169), and an Invalid makes the loader return `{}` for the whole file (service.py:476-482), so at the floor 2025.6.0 every heatpump_optimizer action would lose its description and fields, breaking A1. The feature bit is owned by the handler's availability check and upstream's own entity check (`task.py:119-162`, mapped to unavailable).
4. *Card* (setup tab, admins). The picker is shown when `hass.services.ai_task?.generate_data` exists and an `ai_task.` state has bit 1. "Ask" calls `suggest_settings` with `{ai_task_entity, stage: false}`. Apply sends the returned accepted items as an hpo-suggest/1 text in `answer` with `stage: true`, the way rev 1's Apply does, so the model is not asked twice and validation runs again. With no ai_task the tab renders byte-identically.

```
surface ── shown prompt ──> AF.async_answer_from_ai_task ── async_call(ai_task.generate_data, structure, 60 s) ──> provider
        <── answer text <── answer_from_structured(data) <───────────────────────────────────────────── {data}
        ── same parse_*_answer ──> part 2 review / quick_setup / action response   (errors: one form/action error)
```

**Disclaimer, third statement, A** (rev 1 text): "Home Assistant sends the text shown here to the AI Task entity you choose; its provider, or your own local model, receives it and applies its own retention." For setup it adds "and the description you type". It goes on the entity field's description in `options.step.assistant`, the A setup step's description and a new card `STRINGS` row. Each is in `strings.json`, the six `translations/*.json` and the card table in six languages. Part 2's C texts stay byte-identical. `README.md` "Data and privacy" gains the A sentence beside part 2's.

**Minimum model capability** (rev 1 bullets, A half). Add to the existing paragraphs at `docs/configuration.md` (AI setup assistant section) and `docs/setup.md`:
- the entity must support Generate data and honour a structured output;
- the 60 s limit;
- the 8k-token context and about-7B guidance, both labelled estimates.

The fixer re-reads each cited source before the docs cite it.

**Invariants added.** (A1) An install where availability is false renders, stores and calls exactly what part 2 does, at the floor and at the typed version. (A2) The only outbound call is the one generate_data per user action, and its `instructions` equals the shown text. (A3) A and C give one parser result for one model output on every surface.

## 4. Decisions, each with the alternative that lost

1. **Call the action through `hass.services`.** Lost: importing `async_generate_data`. The module is absent at the floor, so the import needs a version guard. The function also takes an llm_api, the parameter the brief forbids.
2. **Three typed value fields and a rename.** Lost: one text `value` that is then coerced. That breaks the parser's no-coercion rule and parity with C. Lost: an untyped object value. No selector serialises to one (section 1), and OpenAI strict refuses free objects.
3. **Key as a select over the catalog.** It narrows constrained decoding, and the parser still gates. Lost: free text, which raises unknown-key refusals with no gain.
4. **Apply re-sends the accepted items as text.** Lost: re-calling the entity, which costs a second request and can return a different answer than the one reviewed.
5. **Gate on the action and a capable entity, not the HA version.** Lost: a version compare. A typed install with no ai_task integration configured must hide the option too.

## 5. D12 matrix and sibling sites

Sites: `grep -rn "parse_tuning_answer\|parse_setup_answer\|suggest_settings" custom_components/heatpump_optimizer` gives the four surfaces of section 1. The review-time calls inside `AF` (`_revalidate_items`, `_recheck_kept_errors`) are out of A's reach: they re-check accepted items. Plant axes (`python3 tools/audit/enumerate.py d12-cells`) do not change: catalog and brief are inherited. They are reached through parity: every config cell part 2's `tests/assistant.py` builds is re-run with the same model output through A and through C.

| Axis | Row | Behaviour tested |
|---|---|---|
| HA version | floor 2025.6.0 (no ai_task service) | menu, page schema, card tab and action identical to part 2; the action with an entity raises unavailable |
| HA version | typed 2026.12.x with the stub | A rendered on all four surfaces |
| HA version | `services.yaml` at floor and typed | every field selector of every action validates under upstream's selector validator; no entity filter names a `supported_features` string of a domain absent at the floor, so the descriptions and fields of all actions load at 2025.6.0 |
| ai_task presence | service only, no entity | hidden |
| ai_task presence | entity without bit 1 | hidden |
| ai_task presence | entity removed between render and submit | unavailable error |
| outcome | valid output | parser result equal to C |
| outcome | 60 s timeout | failed, nothing written |
| outcome | `HomeAssistantError` | failed, nothing written |
| outcome | upstream `ServiceValidationError` | unavailable, nothing written |
| outcome | `data` not a dict | unknown-format |
| outcome | item with two value fields | malformed-item |
| outcome | item with no value field | malformed-item |
| outcome | numeric string in *value_text* for a number key | wrong-type |
| outcome | 13 items | too-many-items |
| outcome | strict-mode nulls | accepted |
| sources | both answer and entity | *assistant_one_source* on page and action |
| control surface | options page, setup step, action, card | one parser result per output |
| plant cells | every part 2 cell | A result equal to C (parity) |
| language | six | strings in all six files and the card table |

**Null controls.**
1. No ai_task, assistant never opened: `entry.data`, `entry.options`, `tests/golden/config_flow.json` and the card goldens are byte-identical. Both claim files are untouched, so a golden that moves is a failure, not a claim.
2. The stub registered but A never chosen: no `async_call` to ai_task is recorded.
3. A C paste with an entity present: result identical to part 2's.
4. Removing the availability check makes floor row 1 fail.
5. Re-adding `supported_features: [ai_task.AITaskEntityFeature.GENERATE_DATA]` to *ai_task_entity* in `services.yaml` makes the services.yaml floor row fail on the PR gate (offline check) and in the floor image (contract).

## 6. Evidence plan

- **Stub.** *tests/hastub/homeassistant/components/ai_task.py* mirrors the upstream constants: domain, action, feature bit. Its generate_data handler validates the four keys plus `attachments` with extra keys prevented, so an llm_api key raises as upstream does. It raises the three upstream `ServiceValidationError`s and returns `{conversation_id, data}`. The hastub `ServiceRegistry` gains `has_service` and `async_call(..., return_response=True)` where missing, each read against `homeassistant/core.py` at 2026.12.2. The reading is recorded in `tests/ha_contract.py` (`tests/README.md` stub rule). The new file is classified in a measured closure or on `tests/closure.py` `INERT`.
- **Failing tests first, in `tests/assistant.py`:**
  - floor-vs-typed: the same flow, page, action and card render with and without the stub, asserting row 1 and null control 1;
  - the timeout and error rows of section 5, each driving a stub behaviour (the timeout by a patched clock or a handler awaiting past a shortened limit, with the 60 s constant asserted separately);
  - parser parity over part 2's cells;
  - the call-data key set and `instructions` equal to the shown prompt;
  - the structure literal validated by upstream's `selector.selector` in `/opt/hpo/venv-ha` through `tests/ha_contract.py`, so a selector shape upstream refuses fails here.
- **`services.yaml` floor row, two checks** (today no test under `tests/` runs upstream's selector validator on it, and the stub never loads the file):
  - a contract in `tests/ha_contract.py` on upstream helpers/selector.py's validate_selector: every `fields.*.selector` of every action in `custom_components/heatpump_optimizer/services.yaml` validates. It runs against `/opt/hpo/venv-ha` (typed) and in the nightly floor image, where the feature string fails to import;
  - an offline PR-gate check in `tests/entities.py` beside its `services.yaml` reads: every `supported_features` string under an `entity` filter names a domain whose `module:homeassistant.components.<domain>` answer in `tests/ha_floor_names.json` is true; a missing key or `false` refuses. The fixer records any new floor answer with `tests/ha_floor.py record` (its header's procedure), never by hand.
  - Both are shown failing with the feature filter re-added and passing without it; both runs go in the body.
- The card: `node tests/card.mjs` gets cases for the picker hidden and shown, Ask and Apply. Its call shapes are asserted.
- `tests/entities.py`: translations, `services.yaml` fields, the manifest's `after_dependencies`. `tests/doc_claims.py`: the README sentence.
- Mutation targets:
  - each availability conjunct and the bit test;
  - the 60 s literal;
  - each exception mapping;
  - the exactly-one rename;
  - the call key set;
  - instructions equal to the prompt;
  - the key enum;
  - the one-source checks on page and action;
  - the setup menu gate;
  - the card gate;
  - the `services.yaml` *ai_task_entity* filter (null control 5: re-adding the feature filter fails both checks).

  The round note's vacuous probe and `tools/audit/archscore/score.py --diff` run before handoff.
- **Floor fact owed by the fixer.** A missing `after_dependencies` integration must not fail setup at 2025.6.0. The fixer reads `homeassistant/loader.py` at the 2025.6.0 tag, records the reading in `tests/ha_contract.py` and stops if it fails setup.

## 7. Hot files, serial position, carries

One pull request, after R11-AI-SETUP-ASSISTANT-P2 (merged). No p1/p2 split: nothing is registered with a restoring-job grader. Hot files:
- `AF`, `assistant.py`, `services.py`, `services.yaml`;
- `strings.json` and the six translations, the card;
- `manifest.json`, `README.md`, `docs/setup.md`, `docs/configuration.md`;
- `tests/assistant.py`, `tests/hastub`, `tests/ha_contract.py`, `tests/closures.json`.

`CF` gains only the menu conditional. Any step wrapper that a part 2 step needed at CF:3005 is mirrored only if a walker requires it. The net is measured with `python3 tests/structure.py` and paid or asked, never raised quietly (CLAUDE.md rule 2).

- No earliest release carrying both ai_task.generate_data and ObjectSelector `fields` was read. If a release in between refuses the structure, the result is a failed error (section 3), and nothing is written. Carry: R11-AI-SETUP-ASSISTANT-P3
- Google's `_format_schema` treatment of nullable optional fields is unread. The rename rule takes absent or null alike. Carry: R11-AI-SETUP-ASSISTANT-P3
- A provider may log a bad reply itself (OpenAI does on JSON error). That is the provider's retention, named by the disclaimer. Carry: dismissed: outside this integration's code

## 8. Fixer brief: notes carried from design review round 1

- **readme-placement.** README.md "## Data and privacy" carries no assistant sentence at the base; part 2's text sits under the assistant section. Place the A sentence where `tests/doc_claims.py` pins part 2's, and name the place in the body. This replaces section 3's "beside part 2's". Carry: R11-AI-SETUP-ASSISTANT-P3
- **setup-step-disclaimers.** The new first-time A setup step carries all three statements plus the R2 line (the assistant never proposes comfort or hot-water temperatures), as the parent c2f7dd7b69 section 3 requires at each config-flow assistant step, not only the third statement. Section 3's surface 2 reads that way. Carry: R11-AI-SETUP-ASSISTANT-P3
- **card-drift-browser.** Run `tests/card_drift.mjs` and `tests/card_browser.mjs` for the tab; null control 1 holds the card goldens byte-identical, so claim nothing. Carry: R11-AI-SETUP-ASSISTANT-P3
- **number-selector-mode.** The structure's *value_number* keeps a NumberSelector config with no min, max or mode: upstream infers `box` (helpers/selector.py:1496-1505), and an explicit slider is refused, which the `tests/ha_contract.py` structure validation catches. Carry: R11-AI-SETUP-ASSISTANT-P3
- **consolidation-rebase.** design/r11-options-flow-consolidation (9a1dd03326) re-homes the options assistant page under a new menu; whichever merges second re-runs the page-schema floor-vs-typed test after its rebase. Carry: R11-AI-SETUP-ASSISTANT-P3
