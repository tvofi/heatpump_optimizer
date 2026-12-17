# STUDY: a "loading" state in the card during start-up and the first solve

Tree: `origin/main` at `266f81f4cf` (v10.4.16). Every line number below is from that tree.
The card is `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (CARD below).
Home Assistant (HA) sources read: the installed 2026.12 package (`~/.local/state/hpo/venv-ha`) and a 2026.2.3 package. The floor HA version (2025.6.0, `hacs.json`) was **not** read.

## 0. What the start-up window looks like now

`async_setup_entry` (`__init__.py:300-391`) builds the coordinator with `skip_first_solve=True` (`:327-331`) and awaits `async_config_entry_first_refresh()` (`:343`). That refresh is `_async_first_refresh_light` (`coordinator.py:5970-5975`, `6075-6118`). It does not solve, but it does read the sensors, fetch prices, weather and solar, and learn the price shape (`:6098-6102`). After that, setup forwards the platforms (`__init__.py:375`) and starts the real solve as an entry background task (`:384-388`). #4329 moved the remaining refresh paths onto background tasks and a background debouncer (`coordinator.py:3644`, `3697`, `6059`; away.py `_watch`). The effect is that HA's `async_start` no longer waits on the solve. HA waits on tracked tasks after `EVENT_HOMEASSISTANT_START` (HA `core.py:591-599`), so before #4329 the solve finished while HA was still "starting".

The card can therefore see up to four phases:

| phase | HA core state | config entry | plan sensor state object |
|---|---|---|---|
| P0 | `NOT_RUNNING`/`STARTING` | `not_loaded` / `setup_in_progress` | **absent**: HA writes nothing for an entity no platform has added before START |
| P1 | `STARTING`/`RUNNING` | `setup_in_progress`, or `setup_retry` | `unavailable` with **`restored: true`**. HA `entity_registry.py:3029-3039` writes this at START for every enabled registry entity not yet in the state machine; `write_unavailable_state` `:500-524` keeps only `restored`, capabilities, device_class, icon, friendly_name, supported_features and unit. **No `plan_kind`, no `setup_topology`** |
| P2 | `RUNNING` | `loaded` | state `"no plan"` (`sensor.py:1560-1561`) with the no-plan attributes `plan_kind`, `setup_topology`, `sensor_advisor`, ... (`sensor.py:1580-1600`); `optimization_status` = `not_run` (`coordinator.py:3300`, `8084-8087`; `sensor.py:479-486`); `_last_optimization` = None (`coordinator.py:3812`) |
| P3 | `RUNNING` | `loaded` | plan published |

**The owner's text puts the observation in P1, or in an own-entity outage.** `diagnose()` (CARD `9770-9789`) prints `errors.diag_unavailable` ("… is unavailable") only when the state object exists and is `unavailable`/`unknown` (`:9776`). In P2 it would print `errors.diag_no_forecast` instead ("has no forecast attribute yet. It appears after the first optimization run.", `:864-866`). Two causes can make the plan sensor `unavailable`:
- (a) **registry-restored (P1).** The entry is not loaded yet: setup is in progress, or it is in `setup_retry`. HA logs `ConfigEntryNotReady` at **INFO** (HA `config_entries.py:848`) with backoff `min(2**tries*5, 600)` s (`:834`, `SETUP_RETRY_MAX_WAIT=600`). Before HA is running, the retry waits for STARTED. Both fit "a few minutes, recovers, no log entries" at the default log level.
- (b) **our own entity with `coordinator.last_update_success` False.** A refresh raised `UpdateFailed`. This does log an ERROR (price outage: `issues.py:92`; DataUpdateCoordinator's own "Error fetching" log), so the owner's "no log entries" makes (a) the likelier cause.

This is not verified on the owner's install. **The fixer's first step is to capture the plan sensor's state object during the window and check for `restored: true`.** The study's design covers both causes either way.

## 1. Every error, empty or unavailable message the card renders, and what triggers it

### Card body and the dialog's Plan page
| site | text (en key) | trigger |
|---|---|---|
| CARD `9760-9764` `noPlanHtml()`, called at `19228` (card) and `19268` (dialog Plan page) | `errors.no_plan_data` "No plan data available yet." + `diagnose("space")` + `diagnose("dhw")` | `anyData` false (`19180`: no series has data). The forecast is read via `forecast()` `9601-9613`, which returns null for `unavailable`/`unknown` |
| `diagnose` `9773-9775` | `errors.diag_not_found` "…no entity found. Looked for … set `<kind>_entity` in the card config" | state object absent: **P0**, and the DHW line on a no-DHW install (entity disabled by default, so HA writes no restored state) |
| `9776-9781` | `errors.diag_unavailable` "{label}: {id} is {state}." | `unavailable` or `unknown`: **P1**, or cause (b) |
| `9783-9785` | `errors.diag_no_forecast` | state present, no `forecast` attribute: **P2** |
| `9786-9788` | `errors.diag_empty_forecast` / `9789` `errors.diag_out_of_window` | forecast `[]` / no point inside the chart window |

### Header
- `statusPill` (CARD `12887-12922`): returns no pill when both plan sensors are `unavailable`/`unknown` (`12895-12899`), so P1 shows **no pill**. In **P2** every usable plan is `"no plan"`, so it shows `status.fallback` "Fallback: pump's own curve" with **tone `crit`** and the title "The integration has no plan yet, so the pump runs on its own curve." (`12900-12903`; strings `1024-1026`). This is a critical-toned badge during a normal first solve.
- `healthPillHtml` (`13633-13645`): empty while `_input_problem` is unavailable or unknown.
- Expandability (`19206-19211`): `expandable = anyData || anySetup`. `anySetup` needs `setup_topology`, which a restored state does not carry. **In P1 the dialog cannot be opened**, so "other tabs show various error messages" is P2, or a dialog that was already open.

### Dialog pages
| page | site | text | trigger in the window |
|---|---|---|---|
| Setup | `_setupPageHtml` `19603-19608` | `setup.not_published` "The setup description has not been published yet…" (`706-708`) | `setup_topology` absent (P1) |
| Savings | `_savingsPageHtml` `19477-19492` | `savings.empty` "No settled savings months yet." (`360`); scenario banner if `scenario_savings.status` is `entity_unavailable` | `_plan_monthly_savings` unavailable. It is a `_WaitsForEvidenceMixin` sensor (`sensor.py:527`, `553-558`), and HA drops its attributes while it is unavailable |
| Advisor | `advisorRow` `13296-13308` → `advisorRowHtml` `13446-13450` | `advisor.unavailable` "This advice is unavailable right now" (`277`); `advisor.waiting` when `unknown`+`waiting_for` | each `ADVISOR_SUFFIXES` sensor (`13271-13276`) is `unavailable`, or `unknown` with no `waiting_for` |
| Advisor | `advisorInboxHtml` `13500-13513` | `advisor.inbox_empty` "Nothing to do: the plan is already as cheap as your settings allow." (`271`) | no rows and no feedback gaps. **Wrong before any plan exists** |
| Advisor | `advisorPageHtml` `14222-14232` | `advisor.empty` "Every optional temperature sensor… is already set up" (`252`) | `sensor_advisor` absent, which is the P1 case (no attributes). **Wrong in P1** |
| Health | `healthPlanHtml` `13716-13733` | (nothing: the Plan block is omitted) | `planAge` null (`12487-12490`) while `_last_optimization` is unknown |
| Health | `healthLearningHtml` `13762-13766`, `healthWaiting` `13737-13740` | "Still learning …" rows | `HEALTH_WAITING` sensors (`13604-13609`) unavailable: true in the window for a different reason than learning |
| Health | `healthInputsHtml` `13686-13714`, `healthModelHtml` `13884-13886` | (omitted) | `_input_problem` / `_learning_model_status` unavailable or unknown |
| Health | `healthChecklistHtml` `13941-13958` | unchecked "prices", "weather" | status sensor attributes `{}` (`sensor.py:488-499`) |
| Plan widgets | `13061-13064` | `whynow.no_data` | no `why_now` (before the first solve) |
| What-if | `15059` | `stats.no_plan_to_compare` | no plan |
| Slots | `15152` | `slots.no_plan_to_pin` | no plan |
| History | `10310-10322` | `plan.history_unavailable` / `plan.history_loading` | recorder answer: independent of start-up |

The action errors (`errors.could_not_*`, `errors.no_answer`, `errors.not_connected`, `16848-17111`) and the config errors (`18717-18763`) fire only on a user action or a bad card config. They are outside the window.

All of these strings live **inside the card**, in `STRINGS` for six languages: en `48`, sv `1051`, de `1999`, fi `2761`, nb `3514`, da `4267`. `tests/card.mjs:421-436` refuses a missing key in any language, with null controls.

## 2. What the backend and HA expose during the window

- **Entity states.** P0: absent. P1: `unavailable` + `restored: true`, with no extra attributes (HA `entity_registry.py:500-524`). P2: plan sensors `"no plan"` with `plan_kind` and the configuration-derived attributes (`sensor.py:1580-1600`). `optimization_status` = `not_run` with `solve_time_ms 0`, `prices_available`, `weather_forecast_available` (`sensor.py:479-499`). `_last_optimization` unknown. The `_WaitsForEvidenceMixin` sensors are **unavailable** (`sensor.py:400-428`): `available = super().available and _waiting_for is None`. HA hides their `waiting_for` while they are unavailable; the mixin's docstring says so (`:412-417`). The score sensor is the one exception: it stays `unknown` with `waiting_for` (`sensor.py:2745-2765`). **`waiting_for` therefore cannot serve as a loading marker:** it is invisible on the unavailable sensors, and it means "no evidence yet", which also holds for weeks after a normal start.
- **Coordinator flags.** `last_update_success` reaches the card only as availability: our entities go `unavailable` without `restored`. `_skip_solve_once` (`coordinator.py:3849`) is consumed by the light refresh (`:5972-5974`), so it is already False during P2. **No first-solve-in-progress marker exists.** `not_run` is not one either: `_apply_unsolved_payload` runs whenever `result` is falsy (`:8084-8087`), so a later cycle with no result also publishes `not_run`.
- **HA core state.** HA fires `EVENT_CORE_CONFIG_UPDATE` on `starting` and on `running` (HA `core.py:589-591`, `626-628`), so the frontend's `hass.config.state` is live. This should be confirmed in the browser lane.
- **Config entry state.** The websocket commands `config_entries/get` (domain filter) and `config_entries/subscribe` are **not** `require_admin` in 2026.12 (HA `components/config/config_entries.py:674-744`) or in 2026.2.3 (`:620`). They return `state` (`not_loaded`, `setup_in_progress`, `loaded`, `setup_retry`, `setup_error`, `migration_error`, `failed_unload`) and `reason` (HA `config_entries.py:702-720`). The floor (2025.6) was not checked; the fixer must confirm it with `tests/ha_floor.py` or by reading the 2025.6 source. The card already maps itself to its entry with `config/entity_registry/get` on its plan sensor (`configEntryId`, CARD `13571-13577`). That lookup works for a restored entity, because the registry entry exists.

## 3. Design options

| | option | changes | masks a real error? | D12 | cost |
|---|---|---|---|---|---|
| A | **Backend `first_solve: "pending"` attribute on both plan sensors** (no-plan attributes, `sensor.py:1580`), from coordinator construction until the first full refresh returns or raises, then cleared in a `finally`. Not set after a reload handover, which already publishes a plan | coordinator ~10 lines, sensor ~2; tests in `tests/entities.py`/`features.py`; no backend translations (attribute) | No: cleared on any outcome; an `UpdateFailed` makes the entity unavailable and the old text returns | identical on every setup (two plan sensors, both with the attribute; no-DHW DHW sensor stays unavailable/absent and its line keeps its own diagnosis) | S |
| B | New `optimization_status` state `pending` instead of `not_run` until first solve | coordinator, sensor, `strings.json` + 6 `translations/*.json` state names; card reads status sensor | No, same as A | same | S-M; changes a public entity state automations may test, so A is cheaper |
| C | Dedicated "loading"/status entity | new entity, registry classification in `tests/entities.py`, 6 translations, docs entity list | No | same | M; no information A lacks |
| D | **Card reads entry state** via `config_entries/get` (or `subscribe`) for its own entry | card: one async read (or subscription) cached on the host, re-render on change; 6-language strings | No, if `setup_retry`/`setup_error`/`not_loaded`-while-running keep the old diagnosis (retry additionally shows HA's `reason`) | entry-level, setup-independent; multi-entry handled by `configEntryId` | M |
| E | Card reads `restored: true` + `hass.config.state` (sync, no websocket) | card only | **Yes alone**: `restored` holds for in-progress, retry **and** setup_error/import failure alike. Usable only as the "HA not RUNNING" half, or gated by D | same | S |
| F | Time since HA start (e.g. "loading" for N minutes) | card only | **Yes**: shows "loading" over a setup_error for N minutes; HA's own retry backoff runs up to 600 s per try (`SETUP_RETRY_MAX_WAIT`), so no N is both short enough and long enough. **Rejected** | n/a | S |

## 4. Recommendation

**A + D, with E used only for P0.** All of it goes into one card classifier, `startupPhase(host)`. It is the single owner the empty state, `statusPill`, the Advisor and Health pages and the Setup page consult, which keeps `tests/card.mjs:4244`'s "built in exactly one place" rule. It returns:

1. `ha_starting`: `hass.config.state` is not `RUNNING` **and** the plan sensor is absent or `restored`. Text: "Home Assistant is starting…".
2. `loading`: the entry state (D) is `setup_in_progress`, or `not_loaded` while (1) holds. Text: "Heat Pump Optimizer is loading…".
3. `first_solve`: the entry is `loaded` and a plan sensor carries `first_solve === "pending"` (A). Text: "Calculating the first plan…". The status pill becomes a neutral "Planning…" (tone `idle`) instead of the `crit` fallback.
4. `retrying`: the entry is `setup_retry`. Text: "Heat Pump Optimizer could not start yet: {reason}. Home Assistant retries automatically." **The old `diagnose` lines are kept under it.**
5. Otherwise, including when the websocket refuses or fails: `null`, and **today's messages, unchanged**. A failure in this path must fall toward showing errors, never toward "loading".

While the phase is 1–3, the pages that currently claim something false say "loading" instead: Advisor (`advisor.empty`, `advisor.inbox_empty`, `advisor.unavailable`), Savings (`savings.empty`), Health ("Still learning" rows, the empty Plan block) and Setup (`setup.not_published`). About 5–6 new keys × 6 languages in `STRINGS`.

### Null control the fixer must show (each a planted fixture with the old text asserted present and the loading text absent)
- The entry is `setup_error` (or `not_loaded` with HA `RUNNING`) and the plan sensor is restored-unavailable: `errors.diag_unavailable` appears, no loading text.
- The entry is `setup_retry` with reason "no price covers now": the retry text **and** `diag_unavailable` appear.
- The entry is `loaded` and the plan sensor is `unavailable` without `restored` (coordinator `UpdateFailed`): old text only.
- The entry is `loaded`, the plan is `"no plan"`, and there is **no** `first_solve` (the first solve ran and produced nothing, e.g. a missing input): `status.fallback` crit pill and `diag_no_forecast` remain.
- The plan entity is absent with HA `RUNNING` (renamed or wrong config): `diag_not_found` remains.
- `callWS` rejects: today's output, byte for byte.
- Backend: the flag is cleared after a successful first solve, after `UpdateFailed`, after any other exception, and on unload or cancel. It is never set on a reload handover. A mutation that leaves it latched must fail a test.

Each quantified claim needs the reverse direction too. The loading text must appear in every phase 1–3 fixture, so that a classifier returning `null` always fails.

### Tests that pin it
- `tests/card.mjs` (Node vm, via `tests/card_rig.mjs`; `hass.callWS` is already stubbed at `card.mjs:4840`, `14030-14087`): the phase table above × every page, plus the six-language key check (`:421-436`).
- `tests/card_browser.mjs`: one real-Chromium check that `hass.config.state` and the re-render on an entry-state change reach the card.
- Backend: the flag's lifecycle against `tests/hastub` (`tests/entities.py` or `tests/features.py`, wherever the closure measures it). The hastub does not model registry-restored states or `config_entries/get`. Those stay card-fixture facts, and `tests/ha_contract.py` should pin that the two websocket commands exist and are non-admin at the floor.
- **D12 matrix:** no DHW (the DHW line stays `diag_not_found`/unavailable and never says "loading" once the entry is loaded); two zones; wood and hybrid; no indoor sensor; entity-priced vs Tibber; two config entries, with each card bound to its own entry's state.

## 5. Size and design

**M.** About 15 backend lines and one card classifier with five call sites. Roughly 6 keys × 6 languages, and two test files plus a contract pin. Run `tests/structure.py` for the card's function-size and host-member metrics; no budget key names the card directly. M is below decision 0014's L/XL threshold (`dev/governance/decisions/0014-…md:29-35`), so **no designer is required**. The fixer's brief should still carry the D12 matrix and the null controls above. If the orchestrator rules this a new user-facing feature rather than a fix to an existing empty state, the standing "new feature: design first" ruling would apply instead; that ruling is the orchestrator's, not this study's.
