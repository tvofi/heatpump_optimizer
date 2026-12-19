R11-DOCS-TRUTH-DELTA: the docs-truth delta over every product merge since 2f8bf998 (#4335, #4341, #4345, #4342, #4301, #4348, #4339, #4347, #4350, #4352, #4354, #4353, #4349; enumerator `git log --first-parent --merges 2f8bf998..origin/main`), plus a re-verification at merged main of every sentence the part-2 handoff (ce76e47d, never opened) changed. Docs only: no file under `custom_components/` or `tests/` differs from main (`git diff --stat origin/main...HEAD -- custom_components tests` prints nothing).

How the base was built: the dispatch said to cut from the part-2 handoff (ce76e47d) and merge origin/main. Done that way, the merged history held 41 commits of the still-open #4333 (`comm -12 <(git rev-list origin/main..<merged>|sort) <(git rev-list origin/main..pull/4333/head|sort) | wc -l`, null control: 0 on a branch cut from origin/main) with their content restored to main's, so landing it would mark #4333's commits merged and empty its later merge. The branch is therefore cut from origin/main and carries the net diff `git diff origin/main <merged handoff>` of `docs/`, `README.md` and the D6 register only, as one commit, plus the corrections below. #4324 is not a merge since 2f8bf998 and carries no delta here.

## Head

c1c842e9051e0389d536110c98e5493099f71aec, cut from and measured on origin/main f7c25200b361996a1ef9845244048871cbf72ce8 at 2026-12-19T10:40:48Z. Predecessor heads re-audited as deltas: #4341 88a9de23 -> 6bde7428, #4339 17971e40 -> e1be8680, wood heater P2 19644267 -> #4301 e0c1f89a and #4349 a342aedd; #4347, #4348, #4350, #4352, #4353, #4354 read whole (`git diff <merge>^1 <merge>`). #4335, #4342, #4345 change no product file under `custom_components/`, `README.md` or `docs/`.

Corrections (sentence, then the code that decides it, at the head):
- configuration.md, Heat pump heat energy meter domain: `sensor` only (`config_flow.py` entities_metering row for `CONF_HEAT_ENERGY_ENTITY`, `_entity_of('sensor', 'energy')`); the electricity meter row is `sensor`/`number`/`input_number` (`ASSIGNABLE_KEYS[CONF_ENERGY_ENTITY]` = `topology._TEMP`). #4347 had the two swapped.
- configuration.md, room-source A/B firing sensor domains add `sensor` (`topology.FLAG_DOMAINS`, used by `config_flow._flag_entity`).
- configuration.md, Room heat sources: picking a kind stores its preset in each empty field (`config_flow._room_source_preset_fill`), so "learned when empty" needs a cleared field.
- configuration.md, options AI assistant: an empty submit is refused (`assistant_flow.assistant_source` -> `assistant_no_source`, #4352); a sole capable AI Task entity is preselected and a pasted reply beside it wins.
- dashboard-card.md, Heat price: was "leaves out part-load losses"; `heat_price.space_heat_cops` and `dhw_heat_cops` both apply `partload_at` (#4348).
- dashboard-card.md: the HA-starting line needs the plan sensor missing or restored (`startupPhase`, #4341); the card's **Ask** button and busy state added (#4352, `setup.assistant_btn_ask`).
- configuration.md + how-it-works.md, space circulation pump and peak guard: the floor is `coordinator._delivered_floor` (away/holiday setback in force), pump margin `SPACE_PUMP_FLOOR_MARGIN_C` 0.3 °C (#4354).
- how-it-works.md + configuration.md, holiday: a holiday temperature below the minimum lowers the planned floor (`optimizer.get_temp_bounds`, `min(floor, setback)`, #4339), so the handoff's "not a setback" was false; a per-weekday hot-water window outranks the holiday windows (`dhw_schedule`).
- Handoff sentence corrected: setup.md device suggestions. A device suggests the compressor frequency sensor and fault alarm (`device_prefill`, `name_match`); hot-water windows, legionella, night-mode schedule and max power come from the Modbus register package (`modbus_prefill`).
- Handoff sentence corrected: configuration.md `set_thermal_parameters` two-zone refusal names `thermal_model.TWO_ZONE_FIELDS` (per-floor masses, inter-zone transfer, radiator share), not "per-floor and inter-zone fields".
- Handoff sentences verified true at the head, kept: README scenario savings (`const.py` scenario templates), room heat sources (`ROOM_SOURCE_SLOTS`), away/holiday feature line, diagnostics redaction (`diagnostics.AWAY_ENTITY_KEYS`, `PRIVATE_ENTITY_ID`), architecture.md 2025.6.0 (`hacs.json`), setup comfort screen and its refusals (`comfort_band.errors`, holiday `floored=False`), Two-zone model path, COP-loss row on the options page only, 29 pages with three nested groups, Heating system and heat storage contents, legionella cap (`thermal_model` `dhw_max_temp`/`dhw_cycle_temp`), Health tab and scenario-savings editor toggle, heat-curve fourteen settings (8 + 3 + 3 `when=_heat_curve_persistent`), index.html cards.
- Group brief items (1) `03-menu.png` and (2) the card setup PNGs, and Carry 0 (screenshots in `docs/img/card/` and `docs/img/setup/` showing the old first menu or Advanced settings), all of R11-DOCS-TRUTH-DELTA: `docs/img/setup/03-menu.png` re-rendered from `translations/en.json` `config.step.finish_setup` by `docs/img/setup/render_first_screen.mjs`, extended to draw it with every entry `config_flow.async_step_finish_setup` offers; alt text in setup.md and index.html and the index.html image height (866 -> 1126) follow, and the setup.md heading "three ways to finish" (the menu offers up to five) becomes "how to finish", its two links updated. Control: the unmodified script re-renders `01-first-screen.png` with a byte diff in this environment, so 01 is left at main's bytes. `docs/img/card/setup-{dark,light}.png`: `HPO_PAGES_OUT=docs/img/card node tests/card_browser.mjs` at main's card (ALL BROWSER CHECKS PASSED) reproduces the handoff's re-render byte for byte (`git status` clean on both), so they show the shipped hint; the run also rewrote health, savings and tile PNGs with `pages.json` unchanged, left at main's bytes as outside the carried menu scope. No "Advanced settings" remains in README.md or docs/ (`grep -rni 'advanced settings' README.md docs` prints nothing).
- Verified true, not edited: room-source presets, ranges and forecast bounds (`room_source._PRESETS`, `_stored_forecast`), 38 assignable keys (#4353), #4347 picker rows other than the two meters, Planning pill and first-plan lines (#4341), wood-cheaper sensor (#4348). #4350 changes no documented sentence.

Repair head 45413d81d357a4d724ad4d847ee4fc22be7cb352 (3c1add71 plus one commit, `dev/audit/rounds/round4/D6/claims.py` header line only), measured on origin/main 82fd691f54742ebb498b9e79363e1ec14a6a2eda at 2026-12-19T13:03Z. It answers the red of CI run 50484587076, `tests / fast (3.14, 3/3)`: `tests/harness_headers.py` refused `config_ranges_compared matches header [header='111' printed='110']`.

## Deferred to after #4333

Left at main's text, to be verified once #4333 merges (the handoff had written them against the two-tank P2 stack); the owner order of 2026-12-19 splits them to a follow-up of this group:
- Carry 1 (deferred: post-#4333 follow-up): configuration.md options Thermal model (expert): the *Heat pump maximum outlet temperature* row (`heat_pump_max_outlet_temp`). Carry: R11-DOCS-TRUTH-DELTA
- Carry 2 (deferred: post-#4333 follow-up): how-it-works.md: the **The charging outlet** paragraph (learned charging offset, max-outlet taper). Carry: R11-DOCS-TRUTH-DELTA
- Carry 3 (deferred: post-#4333 follow-up): configuration.md topology: the two-tank plumbing answers table (`tank_coupling`, `pump_inlet`), the `apply_topology` services-table row and its field paragraph. Carry: R11-DOCS-TRUTH-DELTA
- Carry 4 (deferred: post-#4333 follow-up): how-it-works.md: the **Tanks joined by pipes** paragraph. Carry: R11-DOCS-TRUTH-DELTA
- Carry 5 (deferred: post-#4333 follow-up): docs/img/card/setup-{dark,light}.png: re-render after #4333 if its card changes reach the setup tab (`HPO_PAGES_OUT=docs/img/card node tests/card_browser.mjs`). Carry: R11-DOCS-TRUTH-DELTA

## Mutation proof

n/a: documentation only; no production or test line changed.

## Null control

At origin/main the corrected sentences read as quoted in the diff's `-` lines; each correction cites the code above that contradicts the old text. `dev/audit/rounds/round4/D6/claims.py` at the head: 123 true, 0 false, 2 unverifiable (C109, C111 by design).

## Figures

- D6 register: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` -> 123 true, 0 false, 0 stale, 2 unverifiable; C108 113 links, C31 110 ranges.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` -> MODE: SCOPED, 6 scripts. Run at the head with `PYTHONPATH=tests/hastub`: `tests/doc_claims.py` ALL 475 checks PASSED, `tests/plan_view.py` OK, `node tests/md_tables.mjs` doc_misrendered_lines=0, `node tests/card_drift.mjs` identical in all 50 states. `tests/entities.py` (stopped at the 30-minute background limit) and `tests/harness_headers.py` (still passing at a 100 s cut-off) did not finish here; CI runs both.
- Card render: `HPO_PAGES_OUT=docs/img/card node tests/card_browser.mjs` -> ALL BROWSER CHECKS PASSED.
- `python3 tests/structure.py` -> STRUCTURE RATCHET PASSED.

## Red checks

- `tests / fast (3.14, 3/3)` (run 50484587076, job 155774467466), `python3 tests/harness_headers.py`. Cause: this diff. It deleted the setup-screen table row "Heat pump COP loss at max power | 0 | 0–0.5, 0.01 steps" from docs/configuration.md, because that field (`heat_pump_cop_partload_derate`) exists only in `options.step.thermal_model` in `strings.json`, not on the setup screen; the options-page row (kept, now carrying the full text) is still compared. The D6 claims harness counts one range row per table row whose label is a NumberSelector label, so it printed 110 where the header said 111. Measured by dumping each compared row at 82fd691f54 and at 3c1add71: `diff` of the two dumps is that one row, 111 -> 110 (null control: the same dump at the head prints the options row at both ends, so the loss is the setup row alone). Repair: header line `RESULT config_ranges_compared` is now 110 with the reason beside it; the harness code is unchanged, and C31 still reports no mismatch. Cheaper detector: `python3 tests/harness_headers.py` (about 3.5 minutes locally) is the detector, and the scoped gate selects it for this diff (`RUN tests/harness_headers.py` in `./tests/run.sh`'s scope list). `prepr.sh` did not run it: harness_headers.py is a `gate_lock.py needs-lease` (exclusive) script that prepr leaves to CI by design, and its step 6g reruns the D6 register and compares the committed `claims.json` and `claims.md`, which this diff had already regenerated, but does not compare the harness header's EXPECTED RESULT figures. The prior head's body already printed `C31 110 ranges`, so the drift was visible at the previous handoff; the miss was the previous seat not running the scoped gate's `harness_headers.py` to the end (it was cut off at 100 s). No new countermeasure: running the selected script is the existing process (state b), and a prepr copy of the header comparison would cost about 3.5 minutes on every run against a per-occurrence cost of one CI round.

## Forward-carry

- strings.json/translations `room_source_*` flag description says "On/off switch or binary sensor" while the picker also takes `sensor`; incomplete, not false, left untouched (product strings in six languages). Carry: dismissed: incomplete, not false
- Carry 6 (deferred: post-#4333 follow-up): strings.json `assistant_bad_format` (services) still says "or leave it empty to go back"; the service refuses an empty call (`assistant_one_source`); predates this delta; a six-language string fix, left for the post-#4333 follow-up of this group. Carry: R11-DOCS-TRUTH-DELTA

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
