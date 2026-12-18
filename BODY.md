Owner directive 2026-12-14 (R11-OPTIONS-FLOW-CONSOLIDATION), built to the approved design `design.md` at `9a1dd033265a4daae294763e93e1144b6b85051f`. The options flow's two menus (`init` with 10 pages plus `advanced`, `advanced` with 18 pages) become one registry, `config_flow._MENU_NODES`, of 29 leaf pages and 9 submenus, each row naming the menu that lists it. `init` lists 7 entries; every other menu ends in Back. Leaf step ids, stored option keys, `_OPTION_FIELDS`, `_SAVES` and `_OPTIONAL_ENTITY_KEYS` are unchanged (owner decoupling ruling 2026-12-16 19:30Z).

- `settings_index.py` owns the menu mechanics: `Menu`, `INIT_STEP`/`BACK_STEP`/`BACK_LABEL`, `pages_of`, `menu_children`, `parent_of`, `menu_step`, `show_menu`, `parent_menu`, `back_step`, and the `# L1 > L2 > Page` breadcrumb (`_trail`) of the all-settings text. It still never imports `config_flow`.
- `config_flow.py`: `_OPTION_PAGES` and `_TOP_MENU` are derived from `_MENU_NODES`; `_TOP`, `_ADVANCED`, `_ADVANCED_MENU`, `_ADVANCED_LABEL`, `_menu` and `async_step_advanced` are deleted. A page returns to the menu listing it (`_save_or_menu(user_input, step_id)`, `_page` passing its step); `setup_overview`, unconfirmed `factory_reset`, an untouched `quick_setup` and the text page return the same way. A return to `init` goes through `async_step_init`, so a proposal staged from the dashboard still opens first.
- `assistant_flow.py`: the assistant page returns to its menu; a review staged from the dashboard (opened on `init`) returns to `init` (`review_staged`).
- `scenario_savings` (#4298) joined at the merge of `origin/main` `266f81f4cf` under `menu_savings_energy` (design section 3.1), so the tree holds the design's 29 leaves.

Departures from the design, each a smaller surface:
1. `parent_menu` calls `flow.async_step_init()` for `init` and `show_menu` otherwise, instead of `getattr(flow, f"async_step_{...}")()`, which read as `computed_attr_access` 27->28 and `reflective_writes` 10->11 (inadmissible) in `tools/audit/archscore/score.py --diff`.
2. No `_OPTION_MENUS` constant in `config_flow.py`: production never reads it (`dead_top_level_symbols` 0->1); tests derive it from `_MENU_NODES`.
3. `quick_setup` and `modbus_prefill` do not pass their step id: their submit always follows their own form render, which sets `cur_step`, and the argument survived its LINE_REVERT probe.
4. The find page (`settings_index.find_step`) keeps its base empty-submit return to the first menu and its `_OPTION_PAGES` argument. It is listed on the first menu, so the design's parent lookup and node argument there changed nothing a test can observe: both lines read SURVIVED (equivalent) in the revert sweep below and are back at their base text.

Alternatives (the design's section 4 holds): a flat `init` plus one `advanced` list breaks the 7-entry cap; per-parent back steps add 9 class attributes and translation keys; hosting the menu helpers in `config_flow.py` spends `module_excess_loc` at zero headroom.

## Head

`97d56bb7c5cd8ec14ad7ff11a168c1332330732e` repair (fixer-r11-options-flow-4324-img): `docs/index.html` declared `img/card/advisor-light.png` at 1056x716; this PR's commit d5d982a797 redrew that PNG to 1056x730 (main's PNG is still 716, so this PR caused the red, not main). The declared height is now 730; every other `<img>` in the file was re-checked against its PNG header and matches. No other file changed.

`65653bdab71506ce6363cb37d63bb7013f428e9a` merges the authored code head `548c667a37077396e6131fd6f7e36571b69eab77` and then merges origin/main `edecd2c82e` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`3d0ad4cd059d9fcbc1132ef9b570fe7d73038cd3` merges the authored code head `548c667a37077396e6131fd6f7e36571b69eab77` and then merges origin/main `edecd2c82e` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`7168fb476b884b896f894af261c9e7ad36d089f6` merges the authored code head `0dcecbc23614277b859053e1c04f3c80a26cfdd4` and then merges origin/main `99d5cea938` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`0dcecbc23614277b859053e1c04f3c80a26cfdd4` is the head: the merge below plus its one D6 register regeneration (`0dcecbc236`, last bullet but two).

`faf730377c63ecbf90a9dcde71426e671767fc5e` merges `origin/main` `266f81f4cf` (the v10.4.16 stamp, after #4298 scenario savings) into `69f1001d90`, measured against merge base `266f81f4cf` (the `origin/main` tip when merged; `origin/main` has since moved to `99d5cea938`, `git merge-tree --write-tree origin/main HEAD` reports no conflict) at 2026-12-17T20:45Z. With the repository drivers installed (`python3 tests/env_drift.py --install-merge-driver`), the claim files, `tests/structure_budgets.json` and the D6 register merged by driver; 13 files conflicted, each resolved as a union:
- `config_flow.py`, the page registry: this PR's `_MENU_NODES` tree kept; main's one added row, `_P("scenario_savings", "Scenario savings", _ADVANCED)`, placed as `_P("scenario_savings", "Scenario savings", _SAVINGS)` after Solar panels (design section 3.1). Main's scenario fields, `_EntityByHass`, `scenario_offer` and `async_step_scenario_savings` merged cleanly and are unchanged; nothing in the package names `_ADVANCED` or `_TOP` (`grep -rn '_ADVANCED\b\|_TOP\b' custom_components/heatpump_optimizer/*.py` prints nothing).
- `strings.json` and `translations/{da,de,en,fi,nb,sv}.json`: this PR's `menu_learning_system` options kept (main's side re-listed five pages this PR moves to their own submenus); main's `scenario_savings` label, in each language as main wrote it, added to `options.step.menu_savings_energy.menu_options` after `solar_pv`. Main's `scenario_savings` step strings (config and options) merged cleanly. Read back: each file parses, `menu_savings_energy` lists `tuning, menu_grid, solar_pv, scenario_savings, back`, and no `advanced` step remains.
- `README.md`, `docs/architecture.md`, `docs/configuration.md`: this PR's three-level wording kept, the page count 28 -> 29 (main's count with scenario savings); `docs/configuration.md` gains main's Scenario savings row in the Savings, grid & solar table, and drops main's re-listed Learning-table rows as before.
- `tests/config_flow_steps.py`: this PR's reachability check kept over main's flat advanced-menu list; main's `scenario_savings_flow_checks` kept, its two `shows_menu(..., "advanced")` saves now name `menu_savings_energy`, the page's parent.
- `tests/golden/config_flow.json`: re-recorded by its own recorder, `python3 tests/golden.py --record --only config_flow`. Union check: the recorded `find_setting` option values number 263, = main's 263, HEAD's 255 plus main's 8 `scenario_savings/*`, none lost from either side, none extra; the keys only main changed (`_initial`, `_seed`, `scenario_savings`) equal main's byte-for-byte. Null control: the pre-merge HEAD golden reads 8 values short of main, which the same comparison would print as lost had the page been dropped.
- `0dcecbc236` (on the merge): `tests/harness_headers.py` failed `the executed harnesses leave their committed output byte-identical` (`M dev/audit/rounds/round4/D6/claims.json`, `claims.md`): the D6 register's merge driver kept main's C28/C29 rows ("ten on the first menu and nineteen more behind Advanced settings", "29 option pages behind two menus"), and `claims.py` re-run reads the merged docs' text ("a three-level menu whose first level has seven entries", "29 option pages in a three-level menu"), both `**true**`. Committed as regenerated; `tests/harness_headers.py` then prints `ALL 112 HARNESS HEADER CHECKS PASSED`.
- Scoped gate at the merge, `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) PYTHONPATH=tests/hastub ./tests/run.sh`: `MODE: SCOPED -- 28 script(s) run, 14 scoped out`, `1 TEST SCRIPT(S) FAILED` (`tests/harness_headers.py`, repaired as above; its re-run passes); `tests/config_flow_steps.py`, `tests/entities.py`, `tests/golden.py`, `tests/doc_claims.py`, `tests/card.mjs` and `tests/card_drift.mjs` ok in that run. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin` (`0 new unpinned site(s)`).
- Claims: none re-applied; the stamp emptied main's claims (`claims-for: 10.4.16`), and this merge claims no drift (the config_flow golden was re-recorded, not drifted).

Previous head:

`69f1001d9010963acbb2d5eb54c93dee818b95c2` merges the authored code head `862fe4ea48a7cd7bbbbea494a3d04abe30c5aa3c` and then merges origin/main `1a50e099de` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`862fe4ea48a7cd7bbbbea494a3d04abe30c5aa3c` (the orchestrator's structure re-record on top of its clean merge of `origin/main` `1a50e099de` into the fixer's `fc5697e61975c44a12819c817c8c21500bf03cb1`; the merge drivers resolved every file, no hand resolution), with the fixer's code measured against merge base = `origin/main` `9700a28d8b56671e0ee926c029df3eb1c675c69c` (after #4325 and the v10.4.15 stamp) at 2026-12-17T12:31Z. Four commits over the `-cf-` head `63ac8fc3ba2d636e780bd6d2a2ee20b8412ef364`, whose `tests/config_flow_steps.py` repair is kept:

- `f4624c1764` merges `origin/main` `9700a28d`. `git merge-tree --write-tree origin/main 63ac8fc3` conflicted in two files, both semantic (#4325 added the AI Task transport to the assistant page; this PR moved that page into the consolidated index). Resolved by union, per hunk:
  - `assistant_flow.py`, `OptionsAssistantMixin.async_step_assistant`: main's clauses kept (`entity` read from `AI_TASK_FIELD`; both filled -> `assistant_one_source`; the entity path through `build_entry_brief` and `async_answer_from_ai_task`); this PR's clause kept (an empty submit returns through `self._parent_menu("assistant")`, now on `not answer and not entity`, where main called the deleted `async_step_advanced`). Read back: `grep -n "async_step_advanced" assistant_flow.py` prints nothing; `_parent_menu` is called at the empty-submit and review-save sites only.
  - `docs/configuration.md`, the menu table: main's four re-added rows (Fuse and peak guards, Transfer fees and contract, Heat curve control, AI setup assistant) dropped from the Learning table, since this PR lists each under its own submenu; main's wording "or ask an AI Task entity directly" moved into this PR's System overview & setup row. The settings table: this PR's "return to **System overview & setup**" plus main's added `AI Task entity` row.
- `019465be49` builds the carry from #4325's merge verdict (`Forward-carry` below): new `assistant_flow.transport_errors(hass, err)` keys an `AssistantTransportError` on `ai_task_entity` only while `ai_task_available(hass)` holds, else on `base`; both callers (`OptionsAssistantMixin.async_step_assistant`, `ConfigAssistantMixin.async_step_assistant_setup_ai_task`) use it. Before it, an entity removed between render and submit set an error on a field the re-render omits, so no message showed. `tests/assistant.py`'s "entity removed before submit" check asserted that defect (`errors == {ai_task_entity: ...}`); it now asserts `base` and the field's absence, with a setup-step twin and a null control (another capable entity remains: the field is shown and keeps the error). Alternative not taken: always keying on `base` loses the field-anchored message for timeouts and provider errors while the field is shown (the `if False` mutant under `## Mutation proof`: 6 checks fail).
- `35824ddff9` pins `transport_errors.RETURN_DEL` in `tests/mutation_ledger/killed_by/` (`mutation_table.py --pin-killed`).
- `fc5697e619` repairs the scoped `tests/entities.py` red the merge caused (`tests/features.py` one line over its frozen cap; `## Figures`).

Previous head:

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

At the merge `faf730377c`, every `LINE_REVERT` that `vacuous_probe.py --spec-out` draws over `git merge-base origin/main HEAD`...HEAD (56; the merge shifted the earlier proofs' line numbers), `mutant_run.py --probe --diff <base>...HEAD --spec <spec>` with `PYTHONPATH=tests/hastub`: 3 `assistant_flow.py` sites under `--cmd 'python3 tests/assistant.py'`, 52 `config_flow.py`/`settings_index.py` sites under `--cmd 'python3 tests/config_flow_steps.py'`. The 56th, `config_flow.py:1479` (a blank line whose base text was `_TOP: Final = "top"`), is refused by `mutant_run.py` (`old is empty`): its revert adds a name nothing reads, an equivalent mutant.

```
PROOF assistant_flow.py:450:LINE_REVERT: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit
PROOF assistant_flow.py:557:LINE_REVERT: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit
PROOF assistant_flow.py:642:LINE_REVERT: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1474:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1475:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1476:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1477:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1478:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1481:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1483:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1484:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1485:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1486:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1487:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1488:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1489:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1490:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1491:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1492:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1493:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1494:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1495:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1496:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1497:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1498:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1499:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1500:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1501:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1502:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1503:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1504:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1505:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1506:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1507:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1508:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1509:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1510:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1511:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1512:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1513:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1514:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1515:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1516:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1517:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1518:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1519:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1520:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:1523:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:3469:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:3515:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:3532:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:3550:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF config_flow.py:3633:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF settings_index.py:336:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
PROOF settings_index.py:337:LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit
```

Earlier proofs (line numbers before the merge):

Carry fix (`019465be49`), `mutant_run.py --probe --diff HEAD~1...HEAD --mutant '<site>' --cmd 'python3 tests/assistant.py'` with `PYTHONPATH=tests/hastub`, every mutant `--list` draws:

```
PROOF custom_components/heatpump_optimizer/assistant_flow.py:642 LINE_REVERT: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/assistant_flow.py:642 CALL_DEL: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/assistant_flow.py:99 RETURN_DEL: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/assistant_flow.py:464 RETURN_DEL: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/assistant_flow.py:98 STMT_DEL: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit
```

The predicate, by hand (`assistant_flow.py:98`, `if ai_task_available(hass)` replaced): `if True` (the pre-fix behaviour) fails `presence: last entity removed before submit errors on base, the field gone` and its setup twin, `2 of 164 assistant checks FAILED`; `if False` fails the null control `presence: entity removed while another remains keeps the error on the shown field` the four `outcome:` transport checks and `setup: transport error shows on the entity field`, `6 of 164 assistant checks FAILED`. `assistant_flow.py:464`'s multi-line revert is not drawn as `LINE_REVERT`; the `if True` mutant is its behaviour.

The merge moved this PR's two `assistant_flow.py` sites (the empty-submit return and the review-save return, earlier `:360` and `:454`), re-proven at this head by `mutant_run.py --probe --diff 9700a28d8b...HEAD --cmd 'python3 tests/assistant.py'`:

```
PROOF custom_components/heatpump_optimizer/assistant_flow.py:450 LINE_REVERT: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/assistant_flow.py:557 LINE_REVERT: killed by tests/assistant.py, which the diff changed; green on the head and on an inert edit
```

Earlier proofs:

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

At the head (merge base = `origin/main` `9700a28d8b56671e0ee926c029df3eb1c675c69c`, 2026-12-17T12:31Z), every command with `PYTHONPATH=tests/hastub`:
- Carry, `python3 tests/assistant.py`: `ALL 164 assistant checks PASSED`. Null control: the same command at `f4624c1764` (the merge, carry fix absent, the new checks applied) prints `FAIL presence: last entity removed before submit errors on base, the field gone  [{'ai_task_entity': 'assistant_ai_task_unavailable'}]`, its setup twin likewise, `2 of 164 assistant checks FAILED`.
- `python3 tests/config_flow_steps.py`: `ALL 978 checks PASSED`, `RESULT step_opt_building happy=48/48 error_branches=10/10`. Null control: the `-cf-` repair reverted (`shows_menu(_hy_menu, "advanced")`) on this tree prints `FAIL hybrid source with wood off and mixing valve saves`, `happy=47/48`, `1 of 978 checks FAILED`.
- Scope, `python3 tests/closure.py select --diff 9700a28d8b --workdir $D`: `MODE: SCOPED -- 28 script(s) run, 14 scoped out`. Each `scope.run` script, `GOLDEN_MODE=drift`, at `35824ddff9`: 27 rc=0 (`card_drift: 8 state(s) moved and claimed, 42 identical`; `ALL CARD CHECKS PASSED`), `tests/entities.py` rc=1, `4 of 3173 ENTITY CHECKS FAILED`, each naming `lines: tests/features.py has 106243 lines, above the 106242 tests/features_frozen_budgets.json records`. Cause: `git show <ref>:tests/features.py | wc -l` reads 106242 at both `origin/main` and `63ac8fc3` (cap 106242 at both); each side grew the file from the merge base by its own lines, this branch's hunk by one net line, so the merged file read 106243. Repaired by joining the reset-menu check's `menu_children(...)` call onto one line (`wc -l tests/features.py` 106242, the cap), no budget moved. After it, at `fc5697e619`: `python3 tests/entities.py` `ALL 3173 ENTITY CHECKS PASSED`, `python3 tests/features.py` `ALL 6489 FEATURE CHECKS PASSED`; the failing run above is the null control.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 tools/audit/archscore/score.py --diff origin/main`: `Architecture score: dS +0.0000 NULL`. `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: 1 pinned, 0 left unpinned` (`transport_errors.RETURN_DEL`, killed by `tests/assistant.py`), committed `35824ddff9`. `vacuous_probe.py --head HEAD --base 9700a28d8b --body BODY.md`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (55 line revert(s), 0 hand-owed)`; before the two re-proofs above it printed `C 2` (`:450`, `:557` unmeasured). Scoped `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`: `rc=0` at this head.

Previous figures:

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

`Architecture score: dS +0.0000` (NULL, admissible), by `python3 tools/audit/archscore/score.py --diff origin/main` at the head (merge base `9700a28d8b`).

## D12 matrix

The change reaches the menu each option page sits under, never a field, `when=` predicate or save; the axes reached are those whose pages move:

| axis | rows | behaviour | test |
|---|---|---|---|
| layout / buffer / mixing valve / combi tank / wood / hybrid / room source | `building` under Heating system & building | same form and `_plumbing_errors`; save returns to `menu_heating_building` | `tests/config_flow_steps.py` building saves |
| two-zone mode | `thermal_model_zones` under Thermal model & zones | save returns to `menu_thermal_model` | same |
| DHW on/off | `hot_water` (L2), `hot_water_tank`/`hot_water_pumps` (L3) | returns to `menu_comfort_hot_water` / `menu_hot_water_hardware` | same |
| solar present/absent | `solar_pv` under Savings, grid & solar | returns to `menu_savings_energy` | `tests/entities.py` solar_pv check |
| emitters / house size | `building_preset` under Heating system & building (was advanced) | save returns to `menu_heating_building`; the preset arms from the same answers | `tests/config_flow_steps.py` "enabling the preset derives physics from the answers" |
| control surface (ECL110 MQTT, climate, number, switch) | `heat_curve` under Heating system & building (was advanced) | same form and MQTT wiring; save returns to `menu_heating_building` | `tests/config_flow_steps.py` "the heat curve page saves its MQTT wiring" |
| on/off vs modulating pump, pump telemetry | `entities_pump` under Sensors & heat pump (was advanced) | same fault-text refusal; save returns to `menu_sensors` | `tests/config_flow_steps.py` "five fault-text entities are refused with their own error; null control, four save" |
| room sensors / zones | `rooms` under Comfort & hot water (was top) | save returns to `menu_comfort_hot_water` | `tests/config_flow_steps.py` "a submitted list saves as the list" |
| power / solar sensors present or cleared | `entities_metering` under Sensors & heat pump (was advanced) | save returns to `menu_sensors` | `tests/config_flow_steps.py` "a location whose default cannot be recomputed is kept, not dropped" |
| peak tariff / fuse / transfer fees | `grid`, `grid_fees`, `grid_connection` under Grid (was top or advanced) | save returns to `menu_grid` | `tests/config_flow_steps.py` "the grid page saves, converting the window dropdown to minutes", "a catalog DSO product writes its own rules and mode over the page", "a cleared silent-mode window saves as no window, on an ungrouped page" |
| scenario savings on/off | `scenario_savings` under Savings, grid & solar (was advanced) | save returns to `menu_savings_energy`; off writes no offer store | `tests/config_flow_steps.py` "untouched False -> False options submit writes no scenario_offer store" |
| savings vs comfort weighting | `tuning` under Savings, grid & solar (was top) | save returns to `menu_savings_energy` | `tests/config_flow_steps.py` "the tuning page saves and returns to its menu" |
| self-learning on/off | `learning` under Learning, diagnostics & reset (was advanced) | save returns to `menu_learning_system` | `tests/config_flow_steps.py` "the learning page saves its watchdogs and does not carry detection" |
| comfort band, away mode | `comfort`, `away` under Comfort & hot water (was top) | saves return to `menu_comfort_hot_water` | `tests/config_flow_steps.py` "a valid comfort page saves and returns to its menu", "the away page saves temperatures and keeps an optional person" |
| thermal model preset armed | `thermal_model` under Thermal model & zones (was advanced) | save returns to `menu_thermal_model` | `tests/config_flow_steps.py` "re-submitting the derived values as they are keeps the preset armed" |
| heat pump device present or absent | `modbus_prefill`, `quick_setup` under System overview & setup (was top) | no device: null control writes nothing; saves return to `menu_overview_setup` | `tests/config_flow_steps.py` "null control: no Modbus entities, no suggestions, and the save writes nothing", "submitting writes quick_setup.derive's keys onto the entry's options and returns to the menu" |
| optional entity present/cleared | every `_STORED` row, unchanged pages | clearing semantics unchanged | `tests/config_flow_steps.py` optional-entity checks (unchanged, green) |
| AI Task entity: none, one capable entity removed before submit, another capable entity remaining | the Options assistant page and the setup AI Task step | the transport error shows on `ai_task_entity` while the re-rendered form shows it, else on `base`; with no entity the field is hidden and the empty submit returns to `menu_overview_setup` | `tests/assistant.py` `presence:` and `outcome:` checks |
| language (en, sv, de, fi, nb, da) | 9 submenus, Back, card strings | every submenu title equals its parent's label; init and submenus match the flow in order | `tests/entities.py`, `tests/doc_claims.py` `menu_title_mismatches`, `tests/card.mjs` path walker |

Null control: installs setting none of these keys see the same forms and goldens (above).

## Red checks

At `69f1001d9010963acbb2d5eb54c93dee818b95c2`, each red named by `merge_train.py owed-reds`:
- `tests / coverage`: `cancelled`, the cloud CI run that stalled at 14:58Z; no measurement was taken, so there is nothing this diff caused. CI measures it at this head.
- `tests / coverage-ratchet`: `##[error]Unable to download artifact(s): Artifact not found for name: coverage-json`, because `tests / coverage` was cancelled before it uploaded; not caused by this diff. Cheaper detector: none owed, the cause is the stalled runner, outside this repository's code.
- `pr-contract / pr-contract`: `check \`tests / coverage-ratchet\` is red and \`## Red checks\` does not name it`; named here.
- `gate`: reports the reds above; no cause of its own.

`tests / nightly-ha (floor)`, `tests / nightly-ha (stable)` and `tests / nightly-status` were also red at that head and are outside the owed set.

Earlier:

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

none: at this head `mutation_table.py --pin-killed --base origin/main` printed `PIN KILLED: 1 pinned, 0 left unpinned`; earlier, `mutation_table.py --pin-killed --base origin/main` pinned all 15 the predictor listed at `b538fee29a` (`PIN KILLED: 15 pinned, 0 left unpinned`).
- `code-scanning alert 83 (py/incomplete-url-substring-sanitization)`: open on `refs/heads/main` before this branch and in no file this diff touches; this PR did not cause it. #4335 (R11-HOTFIX-CODESCAN) closes it. The cheaper detector: the same CodeQL query runs only in CI's CodeQL workflow; a local run needs the CodeQL CLI and a database build, minutes per push. Carry: R11-HOTFIX-CODESCAN
## Forward-carry

- Received from #4325's merge verdict (`refs/heads/probe/rev-4325-8d05bab9` `3fbd6a7507`): an AI Task entity that loses availability between render and submit had its error keyed on `ai_task_entity` in `OptionsAssistantMixin.async_step_assistant` and `ConfigAssistantMixin.async_step_assistant_setup_ai_task`, a field the re-render omits, so no message showed. Built here (`019465be49`, `## Head`). Carry: R11-OPTIONS-FLOW-CONSOLIDATION
- The design's revalidation step: the AI assistant page's step id is `assistant`, placed under System overview & setup; `scenario_savings` (#4298) landed on main first and is placed under `menu_savings_energy` by this head's merge (`## Head`). Carry: dismissed: resolved in this pull request's merge of main
- Card and setup screenshots in `docs/img/card/` and `docs/img/setup/` that show the old first menu or Advanced settings are not refreshed here (design section 7); R11-OWNER-ROLE-SLOT-PICKERS changes these same menus next and refreshes them once (after-edge on this group). Carry: R11-OWNER-ROLE-SLOT-PICKERS
- From R11-OWNER-TOPOLOGY-ROLE-SLOTS (orchestrator NOTE 1): no mixing-valve position feedback option key exists; adding one is a new stored option key, which the decoupling ruling keeps out of this group. R11-OWNER-TOPOLOGY-ROLE-SLOTS is carries-open and `carry_audit.py check --pr-group R11-OPTIONS-FLOW-CONSOLIDATION` lists no live group after this one. Carry: R11-OWNER-ROLE-SLOT-PICKERS (orchestrator ruling 2026-12-17: the new group receives the option-key question)
- Carry 0 (roster, from R11-OWNER-TOPOLOGY-ROLE-SLOTS body item 8c0e5004): 17 of 21 earlier slots accept more domains than their options picker offers (`_OPTION_FIELDS` selector filters against `ASSIGNABLE_KEYS`). Not built here: widening a picker changes which entities an options page offers, a selector decision this diff does not touch (every `_OPTION_FIELDS` row is unchanged, under the owner decoupling ruling 2026-12-16), and narrowing a slot removes a card assignment; either needs that seam's choice of direction, and R11-OWNER-TOPOLOGY-ROLE-SLOTS is carries-open with no live group after this one (same audit). Carry: R11-OWNER-ROLE-SLOT-PICKERS (orchestrator ruling 2026-12-17: pickers widen to slot domains, slots never narrow)

## Friction

This head does not merge cleanly with origin/main: `git merge origin/main` conflicts in README.md, assistant_flow.py, config_flow.py, strings.json, six translations, docs/architecture.md, docs/configuration.md, tests/config_flow_steps.py, tests/golden/claimed_drift.txt and config_flow.json. Resolving them is a production-code merge outside this seat's one-file brief, so none was attempted and prepr's `merged tree` step REFUSEs for that reason only; the one-line fix is otherwise untouched.

- finding-propagation.md: stale: the inherited body's two `Carry: R11-OWNER-TOPOLOGY-ROLE-SLOTS` lines were refused by `carry_audit.py` (BAD-DEST: that group is carries-open, no live group after this one) once the roster moved; rerouted under `## Forward-carry` as pending an orchestrator ruling. Carry: dismissed: the audit already refuses the stale destination, no process change

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.








