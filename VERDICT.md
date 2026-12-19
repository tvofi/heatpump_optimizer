Fix review: merge 9bf2e792569f41b25bec565ad1ef923867cd230b

bus-nonce: 71eb161484c93b18a80ca2434d992ba1

Round 1 (first review of #4355). Docs-only diff: no path under custom_components/ or tests/ differs from the merge base 82fd691f54; VERSION, manifest and RELEASE_NOTES untouched. The head 9bf2e792 is a merge of 45413d81 into its own parent 3c1add71: `git diff 45413d81 9bf2e792` is empty.

## Evidence

- RESULT classify: `GREEN 9bf2e792569f41b25bec565ad1ef923867cd230b pending: none red: none` (ev/classify.txt, rc 0). `tests / nightly-status` is red in the packet digest but is not in `merge_train.py owed-reds`, so it is neither answered nor a block.
- RESULT merge-tree: `git merge-tree --write-tree origin/main 9bf2e792569f41b25bec565ad1ef923867cd230b` exit 0, no conflict.
- RESULT roles drift: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` empty.
- RESULT prior red: `tests / fast (3.14, 3/3)` (run 50484587076, harness_headers.py 111 vs 110) is answered under the body's `## Red checks` with cause, state (b) and cost test; the repair head's header now reads 110.
- RESULT D6 harness both ends: base 82fd691f54 `claims_true=123 claims_false=0 config_ranges_compared=111` (ev/d6_base.txt); head `claims_true=123 claims_false=0 claims_stale=0 claims_unverifiable=2 config_ranges_compared=110` (ev/d6_head.txt). Body figures re-derived.
- RESULT doc_claims at head: `ALL 475 checks PASSED` (ev/doc_claims_head.txt).
- RESULT mutant 1 (step 14, the 111 -> 110 move is earned): re-inserting main's setup-screen row "Heat pump COP loss at max power | 0 | 0–0.5, 0.01 steps" into docs/configuration.md makes the D6 harness print `config_ranges_compared=111` against the committed header 110 and rewrites claims.json/claims.md: the shape harness_headers.py refused in CI run 50484587076. Restored.
- RESULT mutant 2: index.html 03-menu.png height 1126 -> 866 makes tests/doc_claims.py print `FAIL every declared width and height equals the PNG header [docs/index.html: img/setup/03-menu.png declares 1360x866, file is 1360x1126]` (ev/doc_claims_mutant_height.txt). PNG header read directly: 03-menu.png 1360x1126, 01-first-screen.png 1360x1906 (unchanged bytes).
- RESULT enumeration rule: `git log --first-parent --merges 2f8bf998..82fd691f54` prints 13 merges, exactly #4301 #4335 #4339 #4341 #4342 #4345 #4347 #4348 #4349 #4350 #4352 #4353 #4354 (ev/enumerator.txt), the body's list; none undispositioned in the body.
- RESULT code citations checked at the head: setup config steps carry no `heat_pump_cop_partload_derate`, only `options.step.thermal_model` does (setup row removal is correct); `CONF_HEAT_ENERGY_ENTITY` picker is `_entity_of('sensor','energy')` and `CONF_ENERGY_ENTITY` uses `topology.ASSIGNABLE_KEYS` / `_TEMP = (sensor, number, input_number)` (the swap correction holds); `topology.FLAG_DOMAINS` includes `sensor` and both room-source flag pickers use `_flag_entity()`; `SPACE_PUMP_FLOOR_MARGIN_C = 0.3`; `optimizer.get_temp_bounds` returns `min(floor, setback)` on holiday dates; `diagnostics.TO_REDACT` includes `AWAY_ENTITY_KEYS` (presence, return, holiday calendar); the options registry has three nested menus (`_HOT_WATER_KIT` under Comfort, `_GRID` under Savings, `_THERMAL` under Heating); the finish-setup menu order in `async_step_finish_setup` equals the renderer's `MENU` list.
- RESULT steps 2/3: no finder's harness named (docs delta); the D6 claims harness and doc_claims were run at both ends / under mutation above. Mutation proof: n/a, no production or test line changed; CI's `tests / mutation` is GREEN.
- RESULT step 4: no golden or claim file in the diff.
- Body figure not re-derived here: `tests/entities.py`, `tests/harness_headers.py` and `card_browser.mjs` byte-reproduction were not re-run; CI's `tests / fast` and `tests / browser` are GREEN at this head.

## Findings

- Residual: docs/configuration.md Room heat sources now says "Picking a kind stores its preset in each empty field", and keeps "An entered value is always used as given"; `config_flow._room_source_preset_fill` (config_flow.py:533-545) writes every preset field, entered or not, when the kind of an already-active slot is changed (`if was_active or key not in cleaned`). Incomplete for a kind change, true for a first pick; docs only, so not a block. Carry: R11-DOCS-TRUTH-DELTA
