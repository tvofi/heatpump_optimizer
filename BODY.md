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

`63ac8fc3ba2d636e780bd6d2a2ee20b8412ef364` repairs `tests / fast (3.14, 4/4)` (and `gate`, which reports it) at `2b6a7aafebd74fd853c684b37c1f260a2f7fdd99`: `tests/config_flow_steps.py` printed `FAIL hybrid source with wood off and mixing valve saves  [data=True opts=True]`, `RESULT step_opt_building happy=47/48`, `1 of 978 checks FAILED`. Cause: the check came from main (#4001, hybrid source) through the bot merge `164948ec9c` and asserted the save returns to the retired `advanced` menu; this PR moves `building` under `menu_heating_building`, and its test migration predates the check. Which tree fails, `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `origin/main` `2d8a4d09` `step_opt_building happy=48/48`, rc=0; the pre-merge head `cdf0e4c493` `happy=47/47` (the check absent: `git show cdf0e4c493:tests/config_flow_steps.py | grep -c 'hybrid source with wood off and mixing valve saves'` prints 0); `2b6a7aaf` `47/48`, rc=1. The merge did it, a semantic interaction. Fix: the check names `menu_heating_building`, as the file's other building-save checks do; no production change. Alternative not taken: asserting `settings_index.parent_of` output instead of the literal would move with a production regression and pin nothing.

Previous head:

`2b6a7aafebd74fd853c684b37c1f260a2f7fdd99` merges the authored code head `522363689337476358761b59c5d756f2f1d1e649`.

`522363689337476358761b59c5d756f2f1d1e649` is the head: the bot's `ci: merge main` 164948ec (main at 2d8a4d09, after #4295) over `cdf0e4c4`, plus one orchestrator figure commit. That commit sets `docs/index.html`'s declared height for `img/card/advisor-light.png` to 730, the height of the PNG `d5d982a7` redrew. Cloud CI ref `ciproxy/4324-cdf0e4c4` failed on it: `tests/doc_claims.py` printed `FAIL every declared width and height equals the PNG header [docs/index.html: img/card/advisor-light.png declares 1056x716, file is 1056x730]`. At 52236368, `tests/doc_claims.py` prints `ALL 473 checks PASSED`. Before that commit, `cdf0e4c493e1ebd9a0dab1d77883cac97c64e041` merged the authored code head `d5d982a797fafff9519682b092afc283616c768e`.

`d5d982a797fafff9519682b092afc283616c768e`, measured against merge base `870a610b01925eacfc0f9cba97b60791ba08c83c` and `origin/main` tip `173db73555bcffc771bffa235a073468fe63deec` at 2026-12-17T07:26:43Z. Repairs since `64a1995a3e108a0ae20d2532898ac2d795907721`, each answering a red CI read at that head:
- `tests / fast (3.14, 1/4)` (and `gate`, which reports it): `tests/entities.py` failed `A5 walks _OPTION_PAGES plus every menu, not a carried 23` with `src_has_23=False`, so the derived step tuple was wrong, not the literal. Cause: `tests/run.sh` exports `PYTHONPATH="$PWD/tests/hastub:${PYTHONPATH:-}"`, which with `PYTHONPATH` unset ends in an empty entry, putting the repository root on `sys.path`; `custom_components` is then importable, and `nightly_ha._prod_mod`, trying `custom_components.heatpump_optimizer.<name>` first, imported a second copy of the package. This PR's `option_step_ids` tests host `_MENU_NODES` rows with `isinstance` against that copy's `settings_index.Menu`, which none is an instance of, so every submenu was read as a leaf. Run as `PYTHONPATH=tests/hastub`, no empty entry, no second copy, green: the ci-proxy alone run. Fix, in `tests/nightly_ha.py`'s `_prod_mod`: a package copy already in `sys.modules` wins, in the same prefix order, so the container (which loads `custom_components.heatpump_optimizer`) resolves as before. Pinned by a new `tests/entities.py` check, `_prod_mod returns the loaded package copy, not a second one off sys.path`, which puts the repository root on `sys.path` itself so it reads the defect under any `PYTHONPATH`, then restores `sys.path` and drops the `custom_components` modules it loaded.
- `tests / browser`: `P40` read `advisor-dark.png`/`advisor-light.png` 716 px committed, 730 drawn (main green on `tests / browser` at the merge base and at its tip: this branch's longer Configure-path text grew the advisor page). Redrawn by `HPO_PAGES_OUT=docs/img/card node tests/card_browser.mjs`; only those two figures and their `pages.json` heights (716 -> 730, structure unchanged) are committed, every other redrawn figure restored.
- `pr-contract`: refused the body for not naming `tests / browser`; named below.

Alternatives for the A5 cause: dropping the empty entry in `tests/run.sh` (`${PYTHONPATH:+:$PYTHONPATH}`) removes this trigger only: any other route putting the repository root on `sys.path` (the working directory under `python3 -c`/`-m`, a caller's `PYTHONPATH`) re-opens the duplicate-import seam in `_prod_mod`; it also changes `sys.path` for every script run.sh launches (`tests/doc_claims.py` imports `custom_components.heatpump_optimizer.*`) and makes the gate `MODE: FULL`. Passing the `Menu` class into `option_step_ids` fixes one caller of `_prod_mod` and leaves `_async_open_options_step`'s `settings_index.parent_of` and every `_prod_mod("const")` reader on a second copy.

Earlier record (unchanged code since): `7498752a6b469300311a094099611f8ae2903cce`, measured against merge base and `origin/main` tip `870a610b01925eacfc0f9cba97b60791ba08c83c` at 2026-12-17T02:45:17Z. Repairs since the `b538fee29a` handoff:
- Merged `origin/main` `870a610b` (after #4297 and the v10.4.14 stamp) into the head, which `body_push.sh`'s predictor refused as unmergeable. The two conflicts were the claim files: main's stamp expired every claim, the branch still carried the expired `.setup-assistant` lines beside its own; kept only this branch's `R11-OPTIONS-FLOW-CONSOLIDATION` lines (`config_flow` in `claimed_drift.txt`; 8 card states in `card_claimed_drift.txt`), `claims-for: 10.4.14`. `tests/structure_budgets.json` merged by the ledger driver (`module_excess_loc` 21621, `class_excess_loc` 16577); `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`.
- Pinned the 15 added sites the predictor listed unpinned: `python3 tests/mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: 15 pinned, 0 left unpinned` (each `pinned ... killed by tests/assistant.py|tests/config_flow_steps.py`), committed as 15 `tests/mutation_ledger/killed_by/` files. Null control: the run's `null control ... NULL_COMMENT survived` lines for each driver (a driver red on an inert edit would have refused the pin).
- `vacuous_probe.py --head HEAD --base <merge base>`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (54 line revert(s), 0 hand-owed)`.
- Re-run at the merged head, `PYTHONPATH=tests/hastub GOLDEN_MODE=drift`: `tests/config_flow_steps.py`, `tests/assistant.py`, `tests/golden.py` rc=0 (the `config_flow` claim matched: a stale claim would fail the run); `tests/plan_view.py` then `node tests/card_drift.mjs` rc=0 (`card_drift: 8 state(s) moved and claimed, 42 identical`) and `node tests/card.mjs` (`ALL CARD CHECKS PASSED`). Scoped `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`: `rc=0` at this head.

## Mutation proof

This head's repair is one line under `tests/`, which `mutant_run.py --list` draws nothing from; mutated by hand as its own revert: the line back at `"advanced"` (the tree at `2b6a7aaf`) fails `tests/config_flow_steps.py` with `FAIL hybrid source with wood off and mixing valve saves`, rc=1; at the fix, `ALL 978 checks PASSED`. The production sites the check reaches (`settings_index.parent_menu`, `_save_or_menu`) keep their pinned kills (`tests/mutation_ledger/killed_by/`).

The A5 repair is under `tests/`, which `mutant_run.py --list --diff 64a1995a3e10...HEAD` draws nothing from (empty output, rc=0), so it is mutated by hand: `tests/nightly_ha.py:1035` `if f"{prefix}.{name}" in sys.modules:` -> `if False:` in a `git archive` copy, `env PYTHONPATH=tests/hastub python3 tests/entities.py`: `FAIL _prod_mod returns the loaded package copy, not a second one off sys.path [mod=custom_components.heatpump_optimizer.settings_index ...]`, rc=1 (its other four FAIL lines are the copy not being a git repository: baseline worktree twice, handover count, `updated-for` ancestry). The same mutant under the run.sh form (`PYTHONPATH="$PWD/tests/hastub:"`) also fails the A5 assertion (scratch probe running both assertions: `NEWCHECK FAIL`, `A5 FAIL`); with `PYTHONPATH=tests/hastub` only the new check fails (`NEWCHECK FAIL`, `A5 PASS`), which is why the new check, not A5, is the kill.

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

At `63ac8fc3ba2d636e780bd6d2a2ee20b8412ef364` (merge base = `origin/main` `2d8a4d093dd1c80de57d256f61254b739e57fd56`, 2026-12-17T12:02Z):
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 978 checks PASSED`, `RESULT step_opt_building happy=48/48 error_branches=10/10`. Null control: the same command at `2b6a7aaf` (the fix reverted) prints `1 of 978 checks FAILED`, `happy=47/48`, as CI's `tests / fast (3.14, 4/4)` log does.
- Class, every `shows_menu(<result>, "<literal>")` in `tests/config_flow_steps.py` names a menu that exists: a regex over the file against `{n.step for n in config_flow._MENU_NODES if isinstance(n, settings_index.Menu)} | {settings_index.INIT_STEP}` (10 ids): 67 literal sites, 11 distinct ids, unknown `find_setting` (3 sites) and `finish_setup` (3 sites), both step ids their own steps render as menus (the find page's result list; the config flow's `finish_setup`), green by the checks themselves. Null control: the same command at `2b6a7aaf` lists a third unknown, `advanced` at the hybrid check's line.
- Scope of this repair, `python3 tests/closure.py select --diff 2b6a7aaf --workdir $D`: `MODE: SCOPED -- 3 script(s) run, 39 scoped out`: `config_flow_steps.py` as above, `doc_claims.py` `ALL 473 checks PASSED`, `entities.py` `ALL 3168 ENTITY CHECKS PASSED`. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`. `vacuous_probe.py --head HEAD`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (54 line revert(s), 0 hand-owed)`.

Previous figures:

A5 repair, at `f0e1b8f857` merged with `origin/main` `173db73555bcffc771bffa235a073468fe63deec` (merge `2d3cb2f8e136`, not pushed; `git merge-tree --write-tree origin/main HEAD` reports no conflict, so the head carries no merge):
- run.sh's form, `env PYTHONPATH="$PWD/tests/hastub:" GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) python3 tests/entities.py`: `ALL 3168 ENTITY CHECKS PASSED`, rc=0, `ok A5 walks ...` and `ok _prod_mod returns ...`. Null control: the same form at `64a1995a` merged with main fails A5 (both ci-proxy runs' `1 of 3167 ENTITY CHECKS FAILED`, and CI's `tests / fast (3.14, 1/4)` log at that head: `FAIL A5 walks ... src_has_23=False`).
- alone, `env PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 3168 ENTITY CHECKS PASSED`, rc=0. 3168 = the proxies' 3167 plus the one check this repair adds.
- Scratch probe importing `harness`, `heatpump_optimizer.config_flow`/`settings_index` and `nightly_ha`, evaluating both assertions: fix in place, `NEWCHECK PASS`/`A5 PASS` under both `PYTHONPATH` forms; fix reverted (`git stash` of `tests/nightly_ha.py`), `NEWCHECK FAIL` under both, `A5 FAIL` under run.sh's form only. The run.sh-form `A5 FAIL` with the fix reverted is the reproduction; `_prod_mod("settings_index").__name__` reads `custom_components.heatpump_optimizer.settings_index` there and `heatpump_optimizer.settings_index` with the fix.
- Scope of this repair, `python3 tests/closure.py select --diff 64a1995a3e10 --workdir $D`: `MODE: SCOPED -- 5 script(s) run`; at the merged tree with `PYTHONPATH=tests/hastub`: `config_flow_steps.py`, `debug_collect.py`, `harness_headers.py`, `doc_claims.py` rc=0, `entities.py` as above. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.
- Browser: `node tests/card_browser.mjs` (no `HPO_PAGES_OUT`) after `python3 tests/plan_view.py`, at `d5d982a797`: `ALL BROWSER CHECKS PASSED`, rc=0. Null control: CI's `tests / browser` at `64a1995a`, `1 BROWSER CHECK(S) FAILED` (`P40 ... advisor-dark.png: height 716 committed, 730 drawn`).

Earlier figures (production code unchanged since):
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

At `2b6a7aafebd74fd853c684b37c1f260a2f7fdd99`, each red named by `merge_train.py owed-reds`:
- `tests / fast (3.14)` (shard `4/4`): `tests/config_flow_steps.py` `FAIL hybrid source with wood off and mixing valve saves`, caused by the merge of main into this branch (cause and fix under `## Head`). Cheaper detector: the scoped run of `tests/config_flow_steps.py` (22 s in CI) after a `ci: merge main` commit; the bot merges and pushes without running the scope its merge selects, state (a). No countermeasure built here: the cost is one scoped run per bot merge, and the ci-proxy run that caught this read it within the same cycle; recorded, not built. Carry: dismissed: the merge bot's lane is not this PR's seam
- `gate`: reports the `tests / fast (3.14, 4/4)` failure; no cause of its own.

`tests / nightly-ha (floor)`, `tests / nightly-ha (stable)` and `tests / nightly-status` were also red at that head and are outside the owed set.

Earlier:
- `code-scanning alert 78 (py/redos)`, `code-scanning alert 80 (py/redos)`, `code-scanning alert 81 (py/redos)` and `code-scanning alert 82 (py/redos)` are open on `refs/heads/main`, raised 2026-12-15 (78) and 2026-12-16 (80-82), at `tools/audit/seat/seat_gen.py:36`, `tests/entities.py:33313`, `tests/entities.py:40633` and `dev/audit/rounds/round4/D11/standards_scorecard.py:114`. This pull request's diff touches at least one of those files but not the alerted lines; the alerts predate it on main, owned by the code-scanning triage. Cheaper detector: none owed by this pull request.
At `64a1995a3e108a0ae20d2532898ac2d795907721`, each red named by `merge_train.py owed-reds`:
- `tests / fast (3.14)` (shard `1/4`): `tests/entities.py` `A5 walks _OPTION_PAGES plus every menu, not a carried 23`, caused by this PR (cause and fix under `## Head`). Cheaper detector: the new `tests/entities.py` check reads it under any `PYTHONPATH`, so the alone run a fixer makes now fails where CI does; standing cost one import of the package copy, under a second.
- `gate`: reports the `tests / fast (3.14, 1/4)` failure (`FAIL tests / fast (3.14, 1/4): failure (this run)`); no cause of its own.
- `tests / browser`: `P40` advisor figures 716 vs 730 px, caused by this PR, repaired under `## Head`. Cheaper detector: none that exists outside `card_browser.mjs`; fixer.md step 5 already names it ("No scope selects `card_browser.mjs`") and this branch's earlier handoffs did not run it on a card-text change. No new countermeasure: the instruction exists (state b), and the cost of running a browser lane at every card-string change is that lane's minutes.
- `pr-contract / pr-contract`: refused the body for not naming `tests / browser`; named here.

`tests / nightly-ha (floor)`, `tests / nightly-ha (stable)` and `tests / nightly-status` were also red at that head and are outside the owed set.

## Unpinned sites

none: `mutation_table.py --pin-killed --base origin/main` pinned all 15 the predictor listed at `b538fee29a` (`PIN KILLED: 15 pinned, 0 left unpinned`).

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




