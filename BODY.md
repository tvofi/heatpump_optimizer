Owner directive 2026-12-14 (R11-OPTIONS-FLOW-CONSOLIDATION), built to the approved design `design.md` at `9a1dd033265a4daae294763e93e1144b6b85051f`. The options flow's two menus (`init` with 10 pages plus `advanced`, `advanced` with 18 pages) become one registry, `config_flow._MENU_NODES`, of 28 leaf pages and 9 submenus, each row naming the menu that lists it. `init` lists 7 entries; every other menu ends in Back. Leaf step ids, stored option keys, `_OPTION_FIELDS`, `_SAVES` and `_OPTIONAL_ENTITY_KEYS` are unchanged (owner decoupling ruling 2026-12-16 19:30Z).

- `settings_index.py` owns the menu mechanics: `Menu`, `INIT_STEP`/`BACK_STEP`/`BACK_LABEL`, `pages_of`, `menu_children`, `parent_of`, `menu_step`, `show_menu`, `parent_menu`, `back_step`, and the `# L1 > L2 > Page` breadcrumb (`_trail`) of the all-settings text. It still never imports `config_flow`.
- `config_flow.py`: `_OPTION_PAGES` and `_TOP_MENU` are derived from `_MENU_NODES`; `_TOP`, `_ADVANCED`, `_ADVANCED_MENU`, `_ADVANCED_LABEL`, `_menu` and `async_step_advanced` are deleted. A page returns to the menu listing it (`_save_or_menu(user_input, step_id)`, `_page` passing its step); `setup_overview`, unconfirmed `factory_reset`, an untouched `quick_setup` and the text page return the same way. A return to `init` goes through `async_step_init`, so a proposal staged from the dashboard still opens first.
- `assistant_flow.py`: the assistant page returns to its menu; a review staged from the dashboard (opened on `init`) returns to `init` (`review_staged`).
- `scenario_savings` (#4298) is not on main at this base, so the tree holds 28 leaves, not the design's 29 (forward-carry below).

Departures from the design, each a smaller surface:
1. `parent_menu` calls `flow.async_step_init()` for `init` and `show_menu` otherwise, instead of `getattr(flow, f"async_step_{...}")()`, which read as `computed_attr_access` 27->28 and `reflective_writes` 10->11 (inadmissible) in `tools/audit/archscore/score.py --diff`.
2. No `_OPTION_MENUS` constant in `config_flow.py`: production never reads it (`dead_top_level_symbols` 0->1); tests derive it from `_MENU_NODES`.
3. `quick_setup` and `modbus_prefill` do not pass their step id: their submit always follows their own form render, which sets `cur_step`, and the argument survived its LINE_REVERT probe.
4. The find page (`settings_index.find_step`) keeps its base empty-submit return to the first menu and its `_OPTION_PAGES` argument. It is listed on the first menu, so the design's parent lookup and node argument there changed nothing a test can observe: both lines read SURVIVED (equivalent) in the revert sweep below and are back at their base text.

Alternatives (the design's section 4 holds): a flat `init` plus one `advanced` list breaks the 7-entry cap; per-parent back steps add 9 class attributes and translation keys; hosting the menu helpers in `config_flow.py` spends `module_excess_loc` at zero headroom.

## Head

`b538fee29a76439733388407dc5a2f713188ca27`, measured against merge base and `origin/main` tip `3c9e55217d209d7f9ff5726a3cfe9473d2d1d8ee` (unmoved) at 2026-12-17T01:49:37Z.

## Mutation proof

```
PROOF custom_components/heatpump_optimizer/settings_index.py:336 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/config_flow.py:3522 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/assistant_flow.py:454 LINE_REVERT: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit
```

Each by `python3 tools/audit/seat/mutant_run.py --probe --diff 3c9e55217d...HEAD --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/<script>.py'`, at `e287f8d`/`a4b663a`, whose production differs from the head only in the find page's two lines (departure 4).

Every LINE_REVERT the vacuous probe enumerates at `e287f8d` (57, `vacuous_probe.py --spec-out`), less `config_flow.py:1545`, whose head line is blank (`mutant_run.py` refuses it: "old is empty"), run by `mutant_run.py --spec <that spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py'`: 53 KILLED, 3 SURVIVED. `assistant_flow.py:454` is killed by `tests/assistant.py` (PROOF above); `config_flow.py:3567` and `settings_index.py:313` were the find page's equivalent changes, reverted by departure 4, so neither line is in the diff.

The sweep's per-mutant lines, killed by `tests/config_flow_steps.py` (at `e287f8d`; each site's line and base text are the same at the head):

```
KILLED assistant_flow.py:360 LINE_REVERT
KILLED config_flow.py:1540 LINE_REVERT
KILLED config_flow.py:1541 LINE_REVERT
KILLED config_flow.py:1542 LINE_REVERT
KILLED config_flow.py:1543 LINE_REVERT
KILLED config_flow.py:1544 LINE_REVERT
KILLED config_flow.py:1547 LINE_REVERT
KILLED config_flow.py:1549 LINE_REVERT
KILLED config_flow.py:1550 LINE_REVERT
KILLED config_flow.py:1551 LINE_REVERT
KILLED config_flow.py:1552 LINE_REVERT
KILLED config_flow.py:1553 LINE_REVERT
KILLED config_flow.py:1554 LINE_REVERT
KILLED config_flow.py:1555 LINE_REVERT
KILLED config_flow.py:1556 LINE_REVERT
KILLED config_flow.py:1557 LINE_REVERT
KILLED config_flow.py:1558 LINE_REVERT
KILLED config_flow.py:1559 LINE_REVERT
KILLED config_flow.py:1560 LINE_REVERT
KILLED config_flow.py:1561 LINE_REVERT
KILLED config_flow.py:1562 LINE_REVERT
KILLED config_flow.py:1563 LINE_REVERT
KILLED config_flow.py:1564 LINE_REVERT
KILLED config_flow.py:1565 LINE_REVERT
KILLED config_flow.py:1566 LINE_REVERT
KILLED config_flow.py:1567 LINE_REVERT
KILLED config_flow.py:1568 LINE_REVERT
KILLED config_flow.py:1569 LINE_REVERT
KILLED config_flow.py:1570 LINE_REVERT
KILLED config_flow.py:1571 LINE_REVERT
KILLED config_flow.py:1572 LINE_REVERT
KILLED config_flow.py:1573 LINE_REVERT
KILLED config_flow.py:1574 LINE_REVERT
KILLED config_flow.py:1575 LINE_REVERT
KILLED config_flow.py:1576 LINE_REVERT
KILLED config_flow.py:1577 LINE_REVERT
KILLED config_flow.py:1578 LINE_REVERT
KILLED config_flow.py:1579 LINE_REVERT
KILLED config_flow.py:1580 LINE_REVERT
KILLED config_flow.py:1581 LINE_REVERT
KILLED config_flow.py:1582 LINE_REVERT
KILLED config_flow.py:1583 LINE_REVERT
KILLED config_flow.py:1584 LINE_REVERT
KILLED config_flow.py:1585 LINE_REVERT
KILLED config_flow.py:1588 LINE_REVERT
KILLED config_flow.py:3522 LINE_REVERT
KILLED config_flow.py:3568 LINE_REVERT
KILLED config_flow.py:3585 LINE_REVERT
KILLED config_flow.py:3603 LINE_REVERT
KILLED config_flow.py:3686 LINE_REVERT
KILLED settings_index.py:308 LINE_REVERT
KILLED settings_index.py:336 LINE_REVERT
KILLED settings_index.py:337 LINE_REVERT
KILLED assistant_flow.py:454 LINE_REVERT  (tests/assistant.py, PROOF above)
SURVIVED config_flow.py:1545 LINE_REVERT  (blank head line; the revert re-adds the unused `_TOP` constant: equivalent)
```

Every drawn diff mutant at `10cac7d`, by `mutant_run.py --diff 3c9e55217d...HEAD --cmd "env PYTHONPATH=tests/hastub sh -c 'python3 tests/config_flow_steps.py && python3 tests/assistant.py'"`, which prints survivors only: two SURVIVED lines. `config_flow.py:1545 LINE_REVERT` puts the unused `_TOP: Final = "top"` on a blank line: equivalent. `settings_index.py:107 RETURN_DEL` (`parent_menu`'s `init` branch) is killed at the head by `tests/assistant.py`'s "Back to the first menu with staged proposal opens the staged review": by hand, that line replaced by `pass`, `FAIL Back to the first menu with staged proposal opens the staged review`, `1 of 92 assistant checks FAILED`. `config_flow.py:3690 LINE_REVERT` (quick setup's explicit step id) SURVIVED its probe; the argument was deleted, not pinned (departure 3).

Assistant return target, by hand on `assistant_flow.py`'s `back = ...` line, `PYTHONPATH=tests/hastub python3 tests/assistant.py`:
- `back = "assistant"`: `FAIL staged review saved returns to init`, `FAIL staged review with no change returns to init`.
- `back = "init"`: `FAIL pasted review saved returns to menu_overview_setup`, `FAIL pasted review with no change returns to menu_overview_setup`.

Card path walker (`tests/card.mjs`), by hand: English `advisor.step_grid`'s last segment `Fuse and peak guards` -> `Fuse guards`: `en advisor.step_grid: ["Savings, grid & solar","Grid tariffs & fuse protection","Fuse guards"] is no menu path`, `1 CARD CHECK(S) FAILED`.

## Null control

- Goldens: `PYTHONPATH=tests/hastub GOLDEN_MODE=drift python3 tests/golden.py` green with `config_flow` the only claimed fixture; inside it, every key but `_menu` and the find page's dropdown is byte-identical, and the dropdown holds the same option multiset (28356 seeded, 24345 unseeded) in the tree's page order (a JSON walk of `git show 3c9e55217d:tests/golden/config_flow.json` against the head's file, sorted-multiset compare).
- Card: `node tests/card_drift.mjs`: 8 states moved and claimed (each a Configure-path sentence), 42 identical.
- Untouched saves: `tests/config_flow_steps.py` saves every page untouched and asserts nothing persists beyond the page's own rows (971 checks); the menu walk opens every submenu and Back with no write.

## Figures

- Scoped gate: `python3 tests/closure.py select --diff 3c9e55217d --workdir $D` printed `MODE: SCOPED -- 28 script(s) run, 14 scoped out`; each `scope.run` script run with `PYTHONPATH=tests/hastub GOLDEN_MODE=drift`: at `d90b7492612acbf405bb624f00c102d7d274ee7c` (the head's later production delta is departures 3 and 4, re-checked by `config_flow_steps.py` (971) and `assistant.py` (92) at the head; its other later commits are the card claims, the structure record, the ledger and pins): 26 rc=0, `card_drift.mjs` rc=1 (7 unclaimed states, claimed in `tests/golden/card_claimed_drift.txt`, then `card_drift: 8 state(s) moved and claimed, 42 identical`), `structure.py` rc=2 (2 rows improved, recorded in its own commit).
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 971 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/structure.py --record`: `module_excess_loc` 21599 -> 21594, `class_excess_loc` 16580 -> 16574.
- `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`.
- Menu tree, by `tests/entities.py`'s tree check (registry walk from `init`): 28 leaves each reached once, depth <= 3, `init` 7 entries, 9 submenus each ending in `back`.

## Architecture score

`Architecture score: dS +0.0000` (NULL, admissible), by `python3 tools/audit/archscore/score.py --diff origin/main` at the head.

## D12 matrix

The change reaches the menu each option page sits under, never a field, `when=` predicate or save; the axes reached are those whose pages move:

| axis | rows | behaviour | test |
|---|---|---|---|
| layout / buffer / mixing valve / combi tank / wood / hybrid / room source | `building` under Heating system & building | same form and `_plumbing_errors`; save returns to `menu_heating_building` | `tests/config_flow_steps.py` building saves |
| two-zone mode | `thermal_model_zones` under Thermal model & zones | save returns to `menu_thermal_model` | same |
| DHW on/off | `hot_water` (L2), `hot_water_tank`/`hot_water_pumps` (L3) | returns to `menu_comfort_hot_water` / `menu_hot_water_hardware` | same |
| solar present/absent | `solar_pv` under Savings, grid & solar | returns to `menu_savings_energy` | `tests/entities.py` solar_pv check |
| optional entity present/cleared | every `_STORED` row, unchanged pages | clearing semantics unchanged | `tests/config_flow_steps.py` optional-entity checks (unchanged, green) |
| language (en, sv, de, fi, nb, da) | 9 submenus, Back, card strings | every submenu title equals its parent's label; init and submenus match the flow in order | `tests/entities.py`, `tests/doc_claims.py` `menu_title_mismatches`, `tests/card.mjs` path walker |

Null control: installs setting none of these keys see the same forms and goldens (above).

## Red checks

- `tests / mutation`: predicted red until `mutation-autofix` pins the sites under `## Unpinned sites`; each is killed locally (above). The cheaper detector is the local `mutant_run.py --diff` run this body cites, already run; no further detector exists for a pin that only the lane writes.

## Unpinned sites

Each killed at `10cac7d` by the drawn-mutant run above (no SURVIVED line names it; `settings_index.py:106`/`:107` by the staged Back check at the head); pinned by `mutation-autofix`:
- `custom_components/heatpump_optimizer/assistant_flow.py:454 RETURN_DEL` -- killed; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant_flow.py:466 RETURN_DEL` -- killed; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant_flow.py:471 RETURN_DEL` -- killed; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3548 RETURN_DEL` -- killed; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3552 RETURN_DEL` -- killed; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3686 RETURN_DEL` -- killed; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:71 RETURN_DEL` -- killed; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:78 RETURN_DEL` -- killed; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:83 RETURN_DEL` -- killed; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:93 RETURN_DEL` -- killed; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:106 GUARD_OFF` -- killed; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:108 RETURN_DEL` -- killed; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:119 RETURN_DEL` -- killed; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:276 RETURN_DEL` -- killed; pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:286 RETURN_DEL` -- killed; pinned by mutation-autofix

## Forward-carry

- The design's revalidation step, at this base: the AI assistant page's step id is `assistant`, placed under System overview & setup; `scenario_savings` (#4298) is open and unmerged, so its page is not placed. Whichever of #4298 and this PR lands second takes the other's registry: `scenario_savings` belongs under `menu_savings_energy` (design section 3.1), its `advanced` menu entry moves to `options.step.menu_savings_energy.menu_options` in 7 string files, and its `shows_menu(..., "advanced")` checks name `menu_savings_energy`. Carry: dismissed: a merge of main into the second head, which the orchestrator resolves by fixer.md step 6, not a later stage's brief
- Card and setup screenshots in `docs/img/card/` and `docs/img/setup/` that show the old first menu or Advanced settings are not refreshed here (design section 7). Carry: R11-DOCS-TRUTH-AUDIT
- From R11-OWNER-TOPOLOGY-ROLE-SLOTS (orchestrator NOTE 1): no mixing-valve position feedback option key exists; adding one is a new stored option key, which the decoupling ruling keeps out of this group. Carry: R11-OWNER-TOPOLOGY-ROLE-SLOTS
- Carry 0 (roster, from R11-OWNER-TOPOLOGY-ROLE-SLOTS body item 8c0e5004): 17 of 21 earlier slots accept more domains than their options picker offers (`_OPTION_FIELDS` selector filters against `ASSIGNABLE_KEYS`). Not built here: widening a picker changes which entities an options page offers, a selector decision this diff does not touch (every `_OPTION_FIELDS` row is unchanged, under the owner decoupling ruling 2026-12-16), and narrowing a slot removes a card assignment; either needs that seam's choice of direction. Carry: R11-OWNER-TOPOLOGY-ROLE-SLOTS

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
