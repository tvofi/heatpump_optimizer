# Study: an AI-assisted setup assistant

Feature study, round 11. Code read at `origin/main` 86376ab4 (`VERSION` 10.4.0,
`hacs.json` floor Home Assistant 2025.6.0). Web sources fetched 2026-12-12 and
listed in section 9. This is a study, not a design note: each of the three
designs is cut so that a designer (`dev/governance/roles/designer.md`) can take
it as a group brief. One owner-only note withheld.

`CF` below is `custom_components/heatpump_optimizer/config_flow.py`; other
paths are relative to `custom_components/heatpump_optimizer/` unless they start
with `tests/`, `docs/` or `dev/`.

## 1. The ask, restated as requirements

| # | Requirement | Where it comes from |
|---|---|---|
| R1 | First-time setup from the user's free-text description of the plant | the ask |
| R2 | Later tuning from the diagnostics file, with no personal data leaving | the ask |
| R3 | Reuse a commonly used Home Assistant AI integration, or a token to a common backend | the ask |
| R4 | A suggestion is shown as a diff the user confirms; nothing is written silently | brief |
| R5 | Every suggested value is checked against the settings registry's own bounds | brief |
| R6 | The AI never writes an actuator | brief |
| R7 | Diagnostics text and entity names are untrusted input to the model | brief |
| R8 | The feature works, or is absent without residue, on every D12 cell | `dev/governance/dimensions/D12.md`, `designer.md` step 5 |
| R9 | No regression of a quality-scale rule the tree records as done | `dev/governance/dimensions/D10.md`, `quality_scale.yaml` |

## 2. What the tree already has

**Setup flow.** `user` (CF:2721) and `user_sensors` (CF:2760) are the only
required screens (`quick_setup.py:3-7`). `finish_setup` (CF:2933) is a menu:
`quick_setup`, `temperature` (the full wizard) or `finish_now`. Every path ends
at `setup_overview` (CF:2972) and `_create_setup_entry` (CF:2980).

**A deterministic description-to-settings mapper exists.** `quick_setup.derive()`
(`quick_setup.py:170`) maps five yes/no house questions and the building
questionnaire (`building_describe` CF:3070, `building_extras` CF:3093; the D12
axes `structure`, `foundation`, `era`, `emitter`) to config keys. The physical
numbers are computed by this code, not typed by the user.

**A suggest-then-confirm page pattern exists.** The device and Modbus prefill
pages are one page submitted twice (CF:2807-2900 in setup, CF:4073-4162 in
options): submit 1 builds a preview whose fields carry `suggested_value`
(`_prefill_fields` CF:2205), filtered by range in `_prefill_fits` (CF:2185);
submit 2 saves what the user kept, and a blanked field is dropped.
`modbus_prefill.py:14` states the rule "suggest, never assume", and a value
equal to the current setting is never suggested (`modbus_prefill.py:17-19`).

**The settings registry.** `_OPTION_FIELDS: tuple[_F, ...]` (CF:1661-1976),
rows of `_F(step, key, default, widget, required, when, group)` (CF:1544) over
23 pages in `_OPTION_PAGES` (CF:1579-1616). Bounds, step and unit live inside
the widget built by `_number(min, max, step, unit)` (CF:674);
`option_range(key)` (CF:1979) returns them and `services.py:92` already builds
`vol.Range` from it. `when` gates a row on the install's plant. Cross-field
rules are per page: `_band_errors` (CF:973), `_power_errors` (CF:993),
`_partload_errors` (CF:1006), `_heat_curve_errors` (CF:2369), run by `_page`
(CF:3488); `_save_or_menu` (CF:3445) writes with `async_update_entry`.
**There is no function that validates a whole dict of options against the
registry**; every design below needs one, and it is the shared core's first
piece.

**Diagnostics.** `async_get_config_entry_diagnostics` (`diagnostics.py:403`)
redacts by key with Home Assistant's `async_redact_data` over `TO_REDACT`
(`diagnostics.py:104`: the Tibber token, `name`, `LOCATION_KEYS`), removes
`person.*` and `calendar.*` ids by pattern (`_without_private_ids`,
`diagnostics.py:120`), then removes every keyed-out value wherever it recurs
(`_without_values`, `diagnostics.py:147`). It **keeps** other entity ids, MQTT
topics, building and tariff settings and sensor readings, by decision
(`diagnostics.py:23-28`, `README.md` "Data and privacy"). The debug bundle's
replay half is stricter: `replay_doc.py` is an allow-list with id masking
(`mask_ids`, `replay_doc.py:583`) and a refusal check (`refusals`,
`replay_doc.py:636`).

**Consequence for R2.** The diagnostics download is cut for a human supporter
who needs entity ids. It is not a safe model prompt as it stands: it carries
entity ids, topics and free-text messages. Each design therefore sends a
**tuning brief**, a second projection built from the redacted payload by
allow-list (section 3.2), never the download itself.

**Nothing AI-related exists.** No reference to `conversation`, `llm`,
`ai_task`, or any provider in `custom_components/` or `docs/`.
`manifest.json`: `dependencies: ["http"]`, `after_dependencies: ["mqtt",
"recorder"]`. `README.md` "Data and privacy" states that Tibber and Open-Meteo
are the only outbound calls.

## 3. The shared core (all three designs)

The three designs differ only in **transport**: how the prompt reaches a model
and how the answer comes back. Everything that decides what is sent, what is
accepted and how it is applied is one core, described once here.

### 3.1 Catalog: what the assistant may suggest

A projection of `_OPTION_FIELDS`, default-deny. A row is suggestible only if
all hold:

1. its widget is a number, a boolean, or a select with a closed option list;
2. its `when` predicate is true for this install (the same predicate that
   shows the field on its options page, so the D12 gating is not re-implemented);
3. it carries an explicit suggestible mark (a new attribute on `_F`, false by
   default).

Never suggestible, whatever the mark: any entity selector or text field (every
sensor role, every written entity, `valve_write_target`), MQTT topics and
QoS/retain, the price source and its token, location, `operation_mode`, away
and holiday options, debug collection, and the protective settings (frost
hold, legionella and disinfection, power guard, fault hold, flow limit). A
test asserts the catalog holds no entity or text selector and none of those
keys.

For first-time setup the catalog is narrower still: the **answers to the
existing questionnaire** (`quick_setup.py`'s yes/no questions and the building
enums). The model picks enum levels; `derive()` computes the numbers. A model
therefore cannot place a physical parameter directly during setup.

### 3.2 Brief: what is sent

Two briefs, both built by allow-list (the `replay_doc.py` approach), both
plain JSON inside a fixed prompt.

**Setup brief.** The questionnaire as a schema (question id, allowed levels,
one-line meaning), plus the user's free text. Nothing from Home Assistant state.

**Tuning brief.** Built from the already-redacted diagnostics payload, then
projected:

| Kept | Dropped |
|---|---|
| catalog keys with current value, bounds, unit | every entity id (replaced by `role mapped: true/false`) |
| learner summaries (scales, sample counts) | MQTT topics, entity and device names, serials |
| `last_diagnosis` attribution numbers | `problem_messages` and every other free string |
| input health classes per role (`ok`/`stale`/`missing`) | coordinates, entry name, token (already redacted upstream) |
| plan summary counts and totals | per-step series, store documents, the debug bundle |
| plant shape as enums (DHW yes/no, zones, layout) | timestamps finer than the day |

Leaves are numbers, booleans and enum members only; a string leaf that is not
a registered enum member fails the brief's own check and the brief is refused
(as `replay_doc.refusals` does). Target size under 8 kB so design C's
copy/paste stays practical.

**Opt-in widening** (off by default, one checkbox each, stated per use): the
user may add entity ids of one domain to the setup brief to get help mapping
roles. Ids are then charset-filtered, JSON-encoded inside a marked data block,
and any role the model proposes must name an id that exists and passes
`name_match.py`'s domain, device-class and unit filters. Friendly names,
areas, serials and location are not offered even on opt-in.

### 3.3 Answer: what is accepted

One strict format, `hpo-suggest/1`: a list of at most 12
`{key, value, reason}`. The parser:

- refuses unknown top-level or item keys, and any item whose `key` is not in
  the catalog for this install ("not part of this installation");
- checks type, then `option_range(key)` or the select's options; an
  out-of-range value is **refused, not clamped**, so the diff shows only
  values the model actually stated;
- runs the owning page's cross-field check (`_band_errors` and siblings) on
  current-plus-accepted values and drops the items a failing check names;
- treats `reason` as untrusted text: capped at 200 characters, markdown and
  URLs stripped, because flow descriptions render markdown and an image link
  would make the browser fetch a model-chosen URL.

### 3.4 Review and apply

The review step is the existing prefill preview pattern: one optional field
per accepted suggestion, `suggested_value` set to the proposed value, the
description listing key, current value, proposed value, bounds and reason, and
the refused items with why. A blanked field is dropped. Submit goes through
`_page`'s checks and `_save_or_menu`, exactly as a hand edit of the same pages
would. An answer equal to current settings yields "no changes" and writes
nothing. The apply path is `async_update_entry` on options and nothing else:
the core imports no coordinator write path and no service handler.

### 3.5 Rules common to all designs

- **Nothing logged or stored.** The description, the brief and the answer live
  in the flow instance only; no `_LOGGER` call at any level carries them; no
  config-entry key, store document or debug-bundle section holds them. Errors
  are logged by class.
- **Prompt-injection posture** (OWASP LLM01 mitigations, section 9): no free
  string from Home Assistant state enters the default brief, so there is
  nothing to inject through; output is validated by deterministic code against
  an allow-list; the human confirms; the feature holds no privilege beyond
  writing options the user could type.
- **Failure.** Any transport failure, timeout or malformed answer returns the
  user to the manual path with nothing changed. The assistant never raises a
  repair issue and never blocks setup.
- **Language.** The prompt is English; the model is asked to write `reason` in
  the Home Assistant language. New strings go in `strings.json` and all six
  `translations/` files (`tests/entities.py:10736-10743` requires identical keys).

### 3.6 D12 matrix and null control (the core's, inherited by each design)

Axes from `python3 tools/audit/check_scopes.py --repo . --population`;
`python3 tools/audit/enumerate.py d12-cells` prints 216 cells.

| Cell | Catalog and brief behaviour | Refusal that must hold |
|---|---|---|
| No DHW entities / `combi_tank` off | no `hot_water*` key in catalog; brief says DHW `false` | a DHW key in the answer is refused; no tank is invented |
| DHW, each `combi_tank` level | tank keys per `when` | keys of the other tank shape refused |
| `two_zone_mode` each level | zone keys only when two-zone | zone key on one-zone refused |
| `layout` each level, buffer present/absent | layout is context in tuning, an enum answer in setup | layout change in tuning refused |
| `mixing_valve_mode` each level | valve tuning keys per `when`; write target never | `valve_write_target` refused always |
| Wood, external heat (`wood_type`, extra-heat roles) | keys per `when` | wood key without wood refused |
| `solar_source` each level, PV roles absent | `solar_pv` keys only with PV | PV key without PV refused |
| `compressor_modulation` each level | frequency keys only when modulating | frequency key on on/off pump refused |
| `price_source`, `grid_fee_mode` | tariff values are user facts: context only | any tariff key refused |
| Each of the 51 `optional_entity` axes, present and absent | `role mapped` flag; dependents leave the catalog when absent | dependent key refused when its role is unmapped |
| Unit axes | brief states registry units; values in registry units | — |
| `language` each level | strings present in all six files | — |
| `ha_version_floor` 2025.6.0 and `ha_version_typed` 2026.12.0 | per design (sections 4-6) | — |

**Null controls.** (1) An install that never opens the assistant: `entry.data`
and `entry.options` byte-identical, no new stored key, no new import executed,
no outbound request, diagnostics golden unchanged. (2) The fully mapped
reference plant (`coord_all_features`): catalog is a subset of the fields its
options pages show. (3) Perturbation: dropping DHW, wood, PV or one zone must
shrink the catalog; a harness whose count does not move is void (`D12.md`
step 6). (4) A canned answer restating current values produces an empty diff
and no write.

### 3.7 Structure and closure facts every design meets

- `config_flow.py` is 4163 lines against `MODULE_LOC_LIMIT` 2000
  (`tests/structure.py:280`): each line added there adds one to
  `module_excess_loc`. The flow classes are past `GOD_CLASS_LOC_LIMIT` 300, so
  each method added adds to `class_excess_loc`. Headroom was not measured by
  this study.
- `import_cycle_modules` is 0. The registry lives in `config_flow.py`; a core
  module that imports it while `config_flow.py` imports the core for its steps
  is a cycle. Either the core takes the catalog as an argument, or the
  registry moves to its own module. The second is a seam decision with two
  current readers (`config_flow.py`, `services.py`) and belongs to the
  designer (`designer.md` step 2).
- The parser must be table-driven to stay under `functions_cc_over_15`; the
  core must not read enough `const` names to enter `const_modules_over_50`.
- A new production module enters `env_drift.py`'s closure automatically
  (`tests/closure.py:1890-1897`). A new test script is recorded with
  `./tests/derive_closures.sh --single` and committed with
  `tests/closures.json` (`tests/README.md:140-149`).
- `tests/golden/config_flow.json` moves when a flow step or page is added; the
  designer names whether that fixture is claimed (`claim-files.md`).

## 4. Design A — reuse the user's Home Assistant AI Task entity

The integration holds no key and makes no outbound request of its own. It asks
Home Assistant's `ai_task` integration to run one structured-output task on an
entity the user already configured (OpenAI, Anthropic, Google Generative AI,
Ollama, OpenRouter, Home Assistant Cloud).

**Why `ai_task` and not `conversation`.** A conversation agent with the Assist
API enabled receives the exposed-entity inventory in its system prompt
(`helpers/llm.py` at 2025.6.0), so `conversation.process` would send entity
names the brief is built to exclude. An AI task attaches no LLM API unless the
caller passes one, cannot control devices, and returns data shaped by a
`structure` argument.

**Call shape.** The action `ai_task.generate_data` with `task_name`,
`instructions` (the fixed prompt plus the brief), `entity_id` and `structure`
(field to `{description, required, selector}`), `blocking=True,
return_response=True`. Using the action rather than the Python helper avoids
the helper's schema type, which changed from `voluptuous` to `probatio` between
the 2026.9.0 and 2026.10.0 tags. `llm_api` is never passed.

**User flow, first-time setup.**
1. After `user_sensors`, the `finish_setup` menu shows a fourth entry,
   "Describe your system", only when `ai_task` is loaded and at least one
   AI Task entity exists.
2. Step `describe`: a multiline text field, an entity selector filtered to the
   `ai_task` domain defaulting to the preferred entity, and a consent line
   naming that entity and stating that the text and the questionnaire leave
   through it.
3. `async_show_progress` while the task runs (one task; timeout 60 s).
4. Review: the existing questionnaire pages, pre-filled with the proposed
   levels as `suggested_value`, each with its reason. The user edits or accepts.
5. `derive()` computes settings; `device_prefill` then `setup_overview` as today.

**User flow, later tuning.**
1. Options, advanced menu, new page "Tuning review".
2. The page shows the tuning brief verbatim in a collapsed code block ("this
   is what will be sent"), the entity selector and the consent line.
3. Progress, then the review form of section 3.4. Submit saves through
   `_save_or_menu`.

**Where it lives.** One config-flow menu entry and step; one options page;
optionally a read-only action `heatpump_optimizer.suggest_settings` that
returns the validated proposal as response data and applies nothing. No repair
issue. No Assist tool (section 7, A′).

**Privacy.** What leaves: the brief and, in setup, the user's own text, to the
provider behind the entity the user picked; a local Ollama entity keeps it on
the LAN. The provider's retention is the provider's. `ai_task` keeps a chat
log for the task in memory under a `conversation_id`; the design does not
reuse it. `README.md` "Data and privacy" gains one bullet; the integration's
own outbound-call list is unchanged.

**Safety.** Section 3. Backend absent: the menu entry and the options page do
not render. Backend failing: `HomeAssistantError` (which covers the
`ServiceValidationError` raised from 2026.11.0) maps to one form error and the
manual path.

**D12.** Section 3.6, plus the version axis: at the 2025.6.0 floor `ai_task`
does not exist and `structure` arrives in 2025.8.0, so the feature is absent
below 2025.8 and the null control (1) is the expected result there. Imports
are guarded; the stub at `ha_version_typed` carries the action.

**Dependencies.** `after_dependencies` gains `ai_task` (documented as "can
use, but does not need"). No requirement. `hacs.json` floor unchanged.

**Effort.** L standalone (core, two flow surfaces, an `ai_task` stub in the
harness, six translations, docs). M if the core already exists from design C.
Structure: section 3.7; the steps add lines to `config_flow.py` unless they
live in a module the flow delegates to. Closure: one production module, one
test script.

## 5. Design B — the integration's own backend connection

The integration holds an endpoint and, where needed, a token, and calls the
model itself.

**Backend shape.** One config subentry of a new type, "assistant backend":
kind (`OpenAI-compatible chat completions` covers OpenAI, OpenRouter, Ollama's
`/v1`, LM Studio and llama.cpp; `Anthropic Messages` as a second adapter),
base URL, model, optional API key. Ollama needs a URL and no key; cloud
backends need a key.

**User flow, first-time setup.** As design A steps 1-5, except that step 1's
entry is shown always and, with no backend configured, leads first to the
subentry flow (URL, model, key; a models-list call as the test before saving).

**User flow, later tuning.** As design A, with the backend named in the
consent line in place of an entity.

**Where it lives.** A subentry flow with reauth; the same two flow surfaces; a
fixable repair issue through `issues.set_issue` when the backend returns 401;
the same optional read-only action.

**Privacy.** What leaves: the same brief, to a host the user typed. A
credential now rests in the config entry. It goes in subentry `data`, never
`options`; `TO_REDACT` gains its key so the keyed pass and the value pass of
`diagnostics.py` both cover it; `debugger._public` and `replay_doc` are
checked for the same key. `README.md`'s "Nothing else" bullet no longer holds
and is rewritten.

**Safety.** Section 3, plus what a self-held connection adds: `https` required
unless the host is loopback or private; redirects not followed; request and
response size caps; timeout; the session from `async_get_clientsession`
(`inject-websession`). Structured-output support differs per backend, so the
section 3.3 parser is the only gate relied on. Backend absent: the flow
surfaces lead to backend setup; failing: form error, manual path.

**D12.** Section 3.6. Works at the 2025.6.0 floor (subentries predate it), and
on an install with no Home Assistant AI integration. Extra cells: backend
kind × key present/absent × reachable/unreachable/401.

**Dependencies.** None added to the manifest. Quality-scale rows that gain
obligations: `test-before-configure`, `reauthentication-flow`,
`inject-websession`, `repair-issues`, `diagnostics`, `docs-data-update`.

**Effort.** XL standalone; L on top of the core. Two HTTP adapters, a subentry
flow, reauth, a repair, redaction changes with their goldens, and a DX0
universe that grows by a credential and an outbound endpoint.

## 6. Design C — offline-first export and import

The integration never contacts a model. It shows a prompt the user copies to
any assistant, and accepts the pasted answer.

**User flow, first-time setup.**
1. `finish_setup` menu entry "Describe your system with an assistant
   (copy and paste)", always shown.
2. Step `assistant_export`: the setup prompt (instructions, questionnaire
   schema, answer format) in a code block to copy. The user adds their
   description in the assistant they use.
3. Step `assistant_import`: a multiline field for the pasted answer.
4. Review and continue as design A steps 4-5.

**User flow, later tuning.**
1. Options, advanced menu, page "Tuning export".
2. The tuning brief inside the prompt, in a code block; the same text is
   available from a read-only action `heatpump_optimizer.export_tuning_brief`
   for users on a phone.
3. Paste the answer; review form of section 3.4; save.

**Where it lives.** Two flow steps in setup, one options page (submitted
twice), one read-only action. No repair, no Assist tool, no entity.

**Privacy.** What leaves is exactly the text on screen, carried by the user.
No credential, no outbound request, `README.md`'s outbound list unchanged.

**Safety.** Section 3. The pasted answer is untrusted by construction (it can
come from anywhere), which is the case the parser is written for. Backend
absent is not a state this design has. Malformed paste: a field error naming
the first refusal.

**D12.** Section 3.6 with no version or backend axis; identical at the floor
and at the typed version.

**Dependencies.** None. Floor unchanged.

**Effort.** L standalone, because the core is the bulk of it; the transport
itself is S. Structure: the smallest flow addition of the three. Closure: one
production module, one test script.

## 7. Alternatives considered and why each lost

- **A′, an Assist tool** (`llm.async_register_api`, or an `llm.py` platform)
  so a conversation agent can ask for the brief and propose settings. A chat
  or voice pipeline has no surface for a reviewed diff (R4); the tool would
  hand the brief to whichever agent calls it, on the agent's initiative rather
  than the user's; tool names must carry the `<domain>__` prefix from 2027.3.
  A read-only tool can follow design A later without changing the core.
- **`conversation.process` on the user's agent.** Entity inventory in the
  system prompt (section 4); free-text reply instead of structured data.
- **Sending the diagnostics download itself.** It keeps entity ids, topics and
  message strings by decision (section 2); R2 and R7 both fail.
- **Clamping out-of-range answers into bounds.** The diff would show a value
  the model never stated; refusal keeps the diff honest.
- **A repair issue offering "ask AI".** The `repair-issues` rule requires an
  issue to be actionable; an advertisement for a feature is not a fault.

## 8. Comparison and recommendation

| | A: AI Task entity | B: own backend | C: export/import |
|---|---|---|---|
| Key held by this integration | no | yes (optional for local) | no |
| Outbound request by this integration | no | yes | no |
| Steps for the user per run | 2 (describe, review) | 2, plus backend setup once | 4 (copy, ask, paste, review) |
| Works with no HA AI integration | no (hidden) | yes | yes |
| Works at the 2025.6.0 floor | no (needs 2025.8) | yes | yes |
| Local model | yes, via the Ollama entity | yes, via URL | yes, any |
| User sees the exact payload | yes (shown before send) | yes (shown before send) | yes (it is the payload) |
| New quality-scale obligations | docs | six rules (section 5) | docs |
| Manifest change | `after_dependencies: ai_task` | none | none |
| Redaction code changed | no | yes (`TO_REDACT`, goldens) | no |
| D12 cells beyond section 3.6 | HA version | backend kind × key × reachability | none |
| Effort standalone | L | XL | L |
| Effort on top of the core | M | L | S |

**Recommendation: build the core with design C first, then design A as a
transport over the same core. Do not build design B unless A and C prove
insufficient.**

Reasons, each from the code or the product:

1. The core (sections 3.1-3.4) is the same code in all three and carries R4-R8.
   C exercises all of it with the smallest flow addition and no new failure
   mode, so the registry-wide validator and the catalog land and are tested
   before any transport exists.
2. C's export text is A's "this is what will be sent" panel. A then adds one
   action call and a progress step, and R3's "existing commonly used
   integration" is met by the six providers that ship AI Task entities,
   including a local one.
3. A keeps `README.md`'s outbound-call statement true and adds no credential,
   so `diagnostics.py`'s redaction set, its goldens and the DX0 universe do
   not change.
4. B's distinct reach is an install on Home Assistant below 2025.8 or with no
   AI integration; C already serves both. B's cost is a second place a
   credential lives, six quality-scale obligations and two HTTP adapters that
   duplicate what the provider integrations maintain.
5. The order C then A lets the null controls of section 3.6 be recorded once
   against the core; A adds only the version axis.

**Open questions a designer must close before a fixer starts.**
- Where the registry lives once it has a third reader (section 3.7).
- Which of the `_OPTION_FIELDS` rows carry the suggestible mark; the study
  names the excluded classes, not the included rows.
- Whether the first-time flow may propose `layout` and DHW presence as
  questionnaire answers, or only the building enums `derive()` reads today.
- Headroom of `module_excess_loc` and `class_excess_loc` at the design's base.

## 9. Sources

Home Assistant's developer documentation now redirects from
`developers.home-assistant.io` to `contributors.home-assistant.io`; the
redirect and the `ai_task/task.py` signature on `dev` were confirmed directly
by this study. Other items were read once each on 2026-12-12.

**AI Task**
- Integration page (introduced 2025.7; preferred entity): https://www.home-assistant.io/integrations/ai_task/
- Action `ai_task.generate_data` (fields, response): https://www.home-assistant.io/actions/ai_task.generate_data/
- AI Task entity developer page (`structure`, result): https://contributors.home-assistant.io/core/entities/ai-task/
- Source, helper signature and errors: https://raw.githubusercontent.com/home-assistant/core/dev/homeassistant/components/ai_task/task.py
- Release 2025.8 (AI Task announced, "Suggest with AI"): https://www.home-assistant.io/blog/2025/08/06/release-20258/
- AI in Home Assistant overview (an AI task cannot control devices; provider list): https://www.home-assistant.io/docs/ai/
- AI blog post: https://www.home-assistant.io/blog/2025/09/11/ai-in-home-assistant

**Conversation and the LLM API**
- Action `conversation.process`: https://www.home-assistant.io/actions/conversation.process/
- Conversation entity developer page (AI tools option): https://contributors.home-assistant.io/core/entities/conversation/
- Selectors (`conversation_agent`, entity filter): https://www.home-assistant.io/docs/blueprint/selectors/
- LLM API developer page: https://contributors.home-assistant.io/core/internals/llm-api/
- LLM API announcement: https://developers.home-assistant.io/blog/2024/05/20/llm-api
- Tool result change: https://developers.home-assistant.io/blog/2026/09/26/llm-tool-result
- MCP server integration: https://www.home-assistant.io/integrations/mcp_server/
- Source, prompt assembly at the floor: https://raw.githubusercontent.com/home-assistant/core/2025.6.0/homeassistant/helpers/llm.py

**Providers**
- OpenAI: https://www.home-assistant.io/integrations/openai_conversation/
- Anthropic: https://www.home-assistant.io/integrations/anthropic/
- Google Generative AI: https://www.home-assistant.io/integrations/google_generative_ai_conversation/
- Ollama: https://www.home-assistant.io/integrations/ollama/ and https://docs.ollama.com/faq
- OpenRouter: https://www.home-assistant.io/integrations/open_router/
- Config subentries: https://contributors.home-assistant.io/blog/2025/02/16/config-subentries/
- Release 2025.7 (AI integrations adopt subentries): https://www.home-assistant.io/blog/2025/07/02/release-20257/

**Developer rules**
- Config flow (reauth, reconfigure, subentry flows): https://contributors.home-assistant.io/core/integrations/config-flow/
- Flow steps (menus, `async_show_progress`): https://contributors.home-assistant.io/core/integrations/flow-steps/
- Repairs: https://contributors.home-assistant.io/core/integrations/repairs/
- Diagnostics and `async_redact_data`: https://contributors.home-assistant.io/core/integrations/diagnostics/
- Quality-scale rule `diagnostics`: https://contributors.home-assistant.io/core/quality-scale/diagnostics/
- Config entries (`data` for connection details and tokens): https://contributors.home-assistant.io/core/integrations/config-entries/
- Quality-scale rules list: https://contributors.home-assistant.io/core/quality-scale/rules/
- Rule `inject-websession`: https://contributors.home-assistant.io/core/quality-scale/inject-websession/
- Manifest `after_dependencies`: https://contributors.home-assistant.io/core/integrations/manifest/#after_dependencies
- HACS publishing requirements: https://www.hacs.xyz/docs/publish/integration/

**Prior art and prompt injection**
- Configuring Home Assistant with AI (tools change settings without asking; backup advised): https://www.home-assistant.io/common-tasks/general/configuring-with-ai/
- OWASP LLM01:2025 Prompt Injection: https://genai.owasp.org/llmrisk/llm01-prompt-injection/
- Anthropic, mitigating jailbreaks and prompt injection: https://platform.claude.com/docs/en/test-and-evaluate/strengthen-guardrails/mitigate-jailbreaks

**Not verified by this study**
- That config-entry data is stored unencrypted under `.storage/`: not stated in the current developer docs.
- That `"ai_task" in hass.config.components` is the documented runtime check.
- Whether the exposed-entity inventory is still inlined in the conversation prompt on current releases (verified only at the 2025.6.0 tag).
- AI Task support in the OVHcloud, LiteLLM and llama.cpp integrations.
- Whether "Suggest with AI" lets the user edit a suggestion before saving.
- OpenAI's own prompt-injection guidance was not fetched.
