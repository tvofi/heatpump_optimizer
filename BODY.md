R11-OWNER-ROLE-SLOT-PICKERS-P3 (setup-topology seam): builds its two carries. The slot table moves out of `topology.py` into `custom_components/heatpump_optimizer/setup_slots.py`, and the ten roles `tests/entities.py` held unpublished as `_FANOUT` become slot rows. Each one is drawn by `topology.describe_setup` only where the install assigns it.

- **Carry 0** (from r11-owner-topology-role-slots, item e8d8bad2): publish COP, heat energy, compressor-frequency sensor, backup heater, DHW booster, capacity limit, cold-water inlet, buffer-room temperature, indoor humidity and the disinfection switch. The payment is the slot table in its own module, which reads 42 `const` names. `const_modules_over_50` stays flat at 4. No budget was raised.
- **Carry 1** (from r11-owner-setup-process-view-p1-mm-1217, item 93ed3cfb): the roles are slot-table rows. The process view consumes them by place, the way it consumes every other slot (`topo.slots` filtered by `normPlace` in the card). The setup view lists them under their place.

What changed:
- **The owner module.** `setup_slots.py` holds the rows, `FLAG_DOMAINS`, `ASSIGNABLE_KEYS` and the draw rule `slot_driven`. `ASSIGNED_ONLY` lists the ten keys that are drawn only when assigned.
- **Who reads it.** `topology` draws the rows. `config_flow` and the `assign_entity` service in `services.py` read `ASSIGNABLE_KEYS` and `FLAG_DOMAINS` from it, not through `topology`. `topology` binds only `_SLOTS` and `slot_driven`, both of which it loads.
- **Where each role is drawn.**
  - At the heat pump: COP, heat energy, compressor frequency, backup heater, capacity limit.
  - At the hot-water tank: hot-water booster, cold-water inlet, disinfection switch.
  - At the buffer: buffer-room temperature.
  - In the house: indoor humidity.
- **Domains.** Each row's domains equal its options picker's. `config_flow_steps.py`'s `options_slot_pickers_offer_slot_domains` census now covers the ten and passes.
- **Labels.** Each row is labelled in sv, de, fi, nb and da in `topology`'s translation tables. The picker strings were already in `strings.json` and every `translations/*.json`; the walk below counts them.
- **Nesting.** This branch sits above #4356 (R11-OWNER-ROLE-SLOT-PICKERS-P2). Its head 8b64b344 is merged in. Its pins in `tests/entities.py` are kept unchanged: the scenario-price page rule and its 32-cell matrix read no row this diff adds.
- **Pins updated** where the new rows legitimately change what they read:
  - The three pump flags (`_PUMP_ONLY_KEYS`) were pinned "not a card slot". They are now pinned as slots in `ASSIGNED_ONLY`.
  - The disinfection switch was pinned "options-only". It is now pinned a slot, while its mode key stays a setting.
  - The ten `_FANOUT` entries and the `_FANOUT` reason are removed from `_UNPUBLISHED_ROLES`.
  - `docs/architecture.md`'s module map lists the new module.

Alternatives considered:
- An owner raise of `const_modules_over_50`, keeping the table in `topology.py`. It lost: the table is a concern of its own with three consumers, and a raise pays nothing.
- Drawing the ten as empty slots wherever their place is drawn, the way the earlier added slots are drawn. It lost: every install's setup description would change (the brief's null control forbids that), and an empty slot for a reading most pumps do not report is noise.
- Reading the ten pickers' domains from their rows. It lost: the lists are identical, so every such line would be an equivalent mutant (commit "config_flow: the ten role pickers keep their literal domains"). The census pins their equality instead.

## Head

d95a9cb53fd6c2998e025952fa5a10599bf1e939, measured against merge base 82fd691f54742ebb498b9e79363e1ec14a6a2eda (origin/main's tip c0f0017423 at 2026-12-19 16:42 UTC, `date -u`; `git merge-tree --write-tree origin/main HEAD` reports no conflict, so main is not merged before the handoff).

## Mutation proof

Killing check: `env PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/r11_pickers_p3_slots.py`. It reads its places, classes and domains from literals, not from a production table.

- The fix's own revert:
  `python3 tools/audit/seat/mutant_run.py --probe --diff 82fd691f54...HEAD --mutant 'custom_components/heatpump_optimizer/topology.py:1087 LINE_REVERT' --cmd '<check>'`
  `PROOF custom_components/heatpump_optimizer/topology.py:1087 LINE_REVERT: killed by dev/audit/harnesses/r11_pickers_p3_slots.py, which the diff changed; green on the head and on an inert edit`
- The moved table and each new row's draw rule, 22 hand mutants: each of the ten rows deleted, each re-homed to `outdoor`, the `ASSIGNED_ONLY` guard off, and the guard always true.
  `python3 tools/audit/seat/mutant_run.py --probe --diff 82fd691f54...HEAD --spec <spec> --cmd '<check>'`
  It printed 22 `PROOF` lines and exit 0. Example: `PROOF assigned_only_always: killed by dev/audit/harnesses/r11_pickers_p3_slots.py, which the diff changed; green on the head and on an inert edit`.
- `tests/entities.py` is red for the same reason with the fix absent. At commit d8870e55d1 (the test alone), these checks FAIL:
  - `every optional entity role is a setup slot or deliberately unpublished` (ten unplaced)
  - `each of the 10 published roles is drawn exactly when assigned ...`
  - `every published role is labelled ...`
- The hand-owed reverts: the 34 renames of `topology.ASSIGNABLE_KEYS`/`FLAG_DOMAINS` to `setup_slots.*` in `config_flow.py` and `services.py`. Each one is reverted by a spec mutant.
  `mutant_run.py --probe --diff 82fd691f54...HEAD --spec <spec> --cmd '<check>'`
  It printed 34 `PROOF` lines and exit 0. The harness's surfaces arm kills each: the assign service's schema and handler, and each picker.
  Each was hand-mutated as its LINE_REVERT and printed `PROOF ...: killed by dev/audit/harnesses/r11_pickers_p3_slots.py`: `custom_components/heatpump_optimizer/config_flow.py:1549 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1591 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1592 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1593 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1594 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1595 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1596 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1597 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1620 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1624 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1627 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1629 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1635 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1638 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1640 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1641 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1642 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1648 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1658 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1659 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1660 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1667 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1673 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1674 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1735 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1740 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1741 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1754 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1755 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1756 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1777 LINE_REVERT`, `custom_components/heatpump_optimizer/config_flow.py:1882 LINE_REVERT`, `custom_components/heatpump_optimizer/services.py:1097 LINE_REVERT`, `custom_components/heatpump_optimizer/services.py:235 LINE_REVERT`.
- `--pin-killed` on this head, for the two unpinned sites `ci_predict.py` names (`setup_slots.py` `slot_driven`'s two guards): `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base 82fd691f54... --scripts tests/features_surface.py,tests/entities.py` printed:
  - `pinned custom_components/heatpump_optimizer/setup_slots.py:266 GUARD_OFF -- killed by tests/entities.py`
  - `pinned custom_components/heatpump_optimizer/setup_slots.py:268 GUARD_OFF -- killed by tests/features_surface.py`
  - `PIN KILLED: 2 pinned, 0 left unpinned`

  The null control (`setup_slots.py:61 NULL_COMMENT`) survived both drivers. The two rows are committed in d95a9cb53f. The mutation is pinned, not unmeasured.

## Null control

An install assigning none of the ten roles describes byte-identically to main:

    PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/r11_pickers_p3_slots.py --null-base <merge-base worktree>
    RESULT null_cells=1536 null_identical=1

The 1536 cells are: hybrid/single source × one/two zones × wood heater on/off × hot water on/off × every mixing-valve mode × no buffer / a 500 l store × floor/radiator emitter × six languages. Each cell compares `describe_setup` and `render_text_summary`.

Perturbation, assigning one role in both trees:

    --null-extra '{"heat_pump_cop_entity": "sensor.cop"}'
    RESULT null_cells=1536 null_identical=0

The control bites. `GOLDEN_MODE=drift` against the merge base covers the options-flow and solver goldens (Figures).

## Figures

- P3 matrix at the head:
  `PYTHONPATH=tests/hastub:custom_components python3 dev/audit/harnesses/r11_pickers_p3_slots.py` printed `RESULT p3_cells=16 p3_roles=10 p3_bad=0 p3_untranslated=0`.
  The same harness run in the merge-base worktree printed `p3_bad=137`.
- D12 matrix: each of the ten roles assigned vs not, over single/hybrid source × one/two zones × with/without wood heater × hot water on/off (16 cells). In `tests/entities.py`, check `each of the 10 published roles is drawn exactly when assigned and its place is drawn, over all 16 D12 cells`.
  - Its precondition check `the P3 matrix reaches both ends of every axis it names` reads each axis off the description: `hybrid_source` present, `two_zone`, `wood.present`, `dhw`.
  - Per cell it asserts:
    - the role is absent when unassigned or assigned `None`/`""`;
    - when assigned, it sits at the literal place with literal class and domains where the place is drawn (the hot-water tank only with hot water);
    - assigning it moves nothing but its own slot;
    - its entity appears in the text summary.
  - Two other D12 axes are reached through the place map: the mixing-valve mode and the buffer volume. Neither one gates `heat_pump`, `buffer_tank`, `upper_zone` or `dhw_tank`, so they enter only through the null control's 1536 cells.
- Picker strings: a recursive key walk over `strings.json` and the six `translations/*.json` found each of the ten keys with a label and a description in every file (2 hits each; 6 for `compressor_freq_sensor` and `heat_pump_capacity_limited_entity`, which also sit on the prefill steps).
- Structure: `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED`. `module_excess_loc` went 21494 -> 21492 and was re-recorded (config_flow.py lost two lines); `const_modules_over_50` stays at 4.
- Architecture: `python3 tools/audit/archscore/score.py --diff 82fd691f54742ebb498b9e79363e1ec14a6a2eda` printed `Architecture score: dS +0.0000 NULL`.
- Scope: `python3 tests/closure.py select --diff 82fd691f54...HEAD` printed `MODE: SCOPED -- 34 script(s) run, 9 scoped out`. Closures were recorded for the 33 scripts whose closure held `topology.py`, using `derive_closures.sh --scripts-from <list> --record-only` on Linux, then merged with `closure.py merge --partial --allow-failures`. The only failed recording was `entities.py` (exit 1). The script ran to its end, and its sole reds were the three classification checks this merge satisfies, plus the stale `killed_by/topology.py/_slot_driven.GUARD_OFF.b346d119.json` pin, which is removed (its site moved to `setup_slots.slot_driven`).
- Harness headers: `PYTHONPATH=tests/hastub:custom_components:tests python3 tests/harness_headers.py` printed `ALL 112 HARNESS HEADER CHECKS PASSED`, which includes the new harness's EXPECTED RESULT lines. The live round-4 D6 harness now reads `setup_slots.ASSIGNABLE_KEYS`, and takes every backticked key of `configuration.md`'s list, since `compressor_freq_sensor` does not end in `_entity`. Its C24/C25 rows read 48 = 48, true.
- `python3 tools/pr/ci_predict.py --base 82fd691f54...` printed `no closures, fast, governance or instrument red predicted`, plus the two unpinned sites above.
- Gate: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=82fd691f54... ./tests/run.sh` was run on 2903c90add, the head minus d95a9cb53f's two ledger rows.
  - It printed `MODE: SCOPED -- 34 script(s) run, 9 scoped out` and `36 TEST SCRIPT(S) PASSED; 8 SCOPED OUT AND NOT RUN`, exit 0.
  - `env_drift.py --all` and `golden.py` ran green, so no golden moved and nothing is claimed.
  - The scoped-out set is the eight scripts whose measured closure holds no changed file: arch_score, backtest, edge, frontend, ha_contract, open_meteo, optimality, validate.
- At the head: `python3 tools/pr/ci_predict.py` printed `no closures, fast, governance or instrument red predicted` and no unpinned site.
  `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` printed rc=0 on this body.
  The round's `vacuous_probe.py` printed `VACUOUS-PROBE: PASS ... rule A 0, B 0, C 0`.

## Unpinned sites

none: the two sites `ci_predict.py` named are pinned (Mutation proof).

## Red checks

#4356 (R11-OWNER-ROLE-SLOT-PICKERS-P2) is the stacked predecessor: its head 8b64b344 is merged into this branch, and it lands first or with this one.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
