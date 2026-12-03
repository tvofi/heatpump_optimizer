Tests-only pins for the input boundary seam's surviving `coordinator.py` mutants (#3755, class I1), judged at a826f55f8c (`handoff/audit-r11-judge-D3`), in the shape `dev/audit/rounds/round11/PLAN/ADR-011-survivor-pins.md` (at e8aefbb452) fixes. Of the group's 23 findings in `D3-FOLD.json` (e8aefbb452), 22 are pinned in one `_inp` block of `tests/guard_pins.py` and one is returned to the judge as a non-finding at this base (D3-wave-326b26f53972df61, below). No file under `custom_components/` is edited.

Each pin drives its finding's own entry point (a live `HeatPumpOptimizerCoordinator(FakeHass(...), FakeEntry(data=...))` method, or the module function `_dhw_inlet_c`, `_liquid_fraction`, `_outage_reading`, `_plausible_forecast_rows`, `_price_entity_state`) with the judge probe's moving input, and asserts the outcome the probe measured at the unpatched tree: a padded irradiance series, a log record's level, a held-row count, a humidity mean, a PV summary, a snow accumulator and damping flag, a kept or dropped boundary value. Each pin also asserts a null input the patch leaves alone in the same function. No pin restates the production expression.

`tests/mutation_ledger/killed_by/coordinator.py/` gets 21 new rows, one per anchor whose every inventory site the pins kill (23 sites; two anchors carry two sites each).

## Head

`5cfa8c94fcec8ad93a8ae9d4f6517c6f079fb003` (`handoff/r11-remerge-4024`): a merge of origin/main 9efc23202f2172208c822244580df78b2944b06b into the PR head `181652a606884f8237247bd62abc5a9ea40a43a0`, with no change to the PR's own diff. The measurements below were taken at `770e5d42ac` (its own diff is unchanged since).

## Mutation proof

The proof is `bash dev/audit/rounds/round11/D3/pins-inputs/run.sh`, which drives each spec beside it through `tools/audit/seat/mutant_run.py` (copy-tree, its NULL mutant first) with `env PYTHONPATH=tests/hastub python3 tests/guard_pins.py`. `guard_pins.json` is the group's 22 patches, each re-located by its text inside its finding's enclosing function at the merge base (`d3_fnstate.py` reads 18 same, 5 changed, 0 gone; the three `if not entity_id:` texts that occur five times each were resolved by enclosing function) and widened by following lines until it occurs once.

Failing test first, both runs against `tests/guard_pins.py`:

- before the pins (merge base 5b5d86ff38, `mutant_run.py --root <checkout at the base> --spec guard_pins.json`): `SURVIVED NULL`, and all 22 `SURVIVED`. No existing `tests/guard_pins.py` check kills any site.
- after the pins (7fefe47005, the commit that adds them): `SURVIVED NULL`, and all 22 `KILLED`, rc=0.

| finding | anchor | before | after | ledger row |
|---|---|---|---|---|
| 37e0face | `HeatPumpOptimizerCoordinator._apply_open_meteo CMP_BOUND ee355c86` | SURVIVED | KILLED | written |
| 68c8ce17 | `HeatPumpOptimizerCoordinator._apply_open_meteo GUARD_OFF dad3676f` | SURVIVED | KILLED | written |
| 640a1a68 | `HeatPumpOptimizerCoordinator._entity_state GUARD_OFF 84888766` | SURVIVED | KILLED | written |
| d05457b7 | `HeatPumpOptimizerCoordinator._fetch_weather_forecast GUARD_OFF 203fbdb5` | SURVIVED | KILLED | written |
| d943cc9f | `HeatPumpOptimizerCoordinator._fetch_weather_forecast BOOLOP 9b791856` | SURVIVED | KILLED | written |
| f0146f6f | `HeatPumpOptimizerCoordinator._forecast_arrays GUARD_OFF 1b2d45b3` | SURVIVED | KILLED | written |
| 3d83c32f | `HeatPumpOptimizerCoordinator._pv_forecast CMP_BOUND 12a0c427` | SURVIVED | KILLED | written |
| 002980a1 | `HeatPumpOptimizerCoordinator._pv_forecast GUARD_OFF 4fdd8846` | SURVIVED | KILLED | written |
| 1785780a | `HeatPumpOptimizerCoordinator._pv_forecast GUARD_OFF e0ce883c` | SURVIVED | KILLED | written |
| 349b2e11 | `HeatPumpOptimizerCoordinator._update_current_state GUARD_OFF 4b71d3f0` | SURVIVED | KILLED | written |
| 8ab42c4a | `HeatPumpOptimizerCoordinator._update_current_state BOOLOP 9f6c1950` | SURVIVED | KILLED | written |
| b871ff04 | `HeatPumpOptimizerCoordinator._update_snow_memory CLAMP_DROP 7b17a55a` | SURVIVED | KILLED | written |
| 813cb7ae | `HeatPumpOptimizerCoordinator._update_snow_memory CMP_BOUND 2cf3d63f` | SURVIVED | KILLED | written |
| aa6b718c | `HeatPumpOptimizerCoordinator._weather_fetch_failed GUARD_OFF 643e387c` | SURVIVED | KILLED | written |
| 18fe8955 | `HeatPumpOptimizerCoordinator._weather_fetch_recovered GUARD_OFF f115e126` | SURVIVED | KILLED | written |
| 4fd094e9 | `_dhw_inlet_c CMP_BOUND fabef3bb` | SURVIVED | KILLED | written |
| e2b030e0 | `_dhw_inlet_c CMP_BOUND f4464b0f` (2 sites) | SURVIVED | KILLED | written |
| 6f5898d3 | `_liquid_fraction CMP_BOUND 0cc7355e` | SURVIVED | KILLED | written |
| 845155d3 | `_outage_reading CMP_BOUND ad0739c1` | SURVIVED | KILLED | written |
| 3e68dcd5 | `_plausible_forecast_rows CMP_BOUND 9a9af603` (2 sites) | SURVIVED | KILLED | written |
| 88ecd932 | `_plausible_forecast_rows CMP_BOUND 9a9af603` (2 sites) | SURVIVED | KILLED | written |
| 4403a4c7 | `_price_entity_state GUARD_OFF d42163cf` | SURVIVED | KILLED | written |

Ledger: `ledger_guard_pins.json` is every inventory site (`tests/mutation_table.py`'s `inventory()`) of the 21 anchors above, named `<digest>.<KIND>[.<n>]`; `run.sh ledger_guard_pins` reads `SURVIVED NULL` and all 23 sites `KILLED`. The inlet anchor's second site (`-5.0 < value`) is outside the finding's patch; the pin also asserts a -5.0 degC inlet is kept and -5.1 degC dropped, so every site of that anchor is killed and its row asserts all of them.

Judge probes and the function-state enumerator are out of the tree (a826f55f8c and e8aefbb452): run from those exports in a checkout of 5b5d86ff38, 22 of the group's 23 probes move with their nulls held and 326b26f5's does not; the plan's function-state enumerator, run at 5b5d86ff38 for this group, reads 18 same, 5 changed, 0 gone.

## Null control

- `mutant_run.py`'s NULL mutant reads `SURVIVED` in every run above, at the base and at the head: the unedited tree passes `tests/guard_pins.py`, so no kill is a broken baseline.
- Each pin asserts its probe's null input in the same function, holding in both arms: an entity series as long as the horizon (37e0face), full Open-Meteo coverage logs nothing (68c8ce17), a configured entity is looked up (640a1a68, 4403a4c7), a configured weather entity calls the service (d05457b7), a raising fetch with nothing held fabricates 48 rows (d943cc9f), no Open-Meteo keeps the entity's 85 % (f0146f6f), a 6 kWp array summarises (3d83c32f), no meter keeps step 0 modelled and publishes no reading (002980a1, 1785780a), a probe never stale neither warns nor re-announces (349b2e11, 8ab42c4a), a 3 h gap credits 3 h and decay is unclamped (b871ff04), 1.5 cm does not damp (813cb7ae), no event logs nothing (aa6b718c, 18fe8955), one minute past the age limit and 0.1 degC past either inlet bound are refused (4fd094e9, e2b030e0), a step at twice the dry floor splits (6f5898d3), 91 minutes is an outage (845155d3), one unit past each field's window is dropped (3e68dcd5, 88ecd932).
- 640a1a68 and 4403a4c7: `tests/harness.py`'s `FakeStates.get` is `dict.get` and tolerates a falsy id, so the stub alone cannot tell the guard from its absence (the probe's `fake_states_differing=0`). The pins use a registry that counts lookups by a falsy id and assert zero, which separates the arms whatever the stub returns; Home Assistant's `StateMachine.get` lower-cases the id, so such a lookup raises there (the probe's `ha_contract_mutant=raises AttributeError`).

## Figures

- 22 of 22 patches SURVIVED before the pins, NULL SURVIVED: `python3 tools/audit/seat/mutant_run.py --root <worktree at 5b5d86ff38> --spec dev/audit/rounds/round11/D3/pins-inputs/guard_pins.json --cmd "env PYTHONPATH=tests/hastub python3 tests/guard_pins.py"`
- 22 of 22 patches KILLED at the head, NULL SURVIVED: `bash dev/audit/rounds/round11/D3/pins-inputs/run.sh guard_pins`
- 23 sites over 21 anchors KILLED, NULL SURVIVED: `bash dev/audit/rounds/round11/D3/pins-inputs/run.sh ledger_guard_pins`
- 409 of 409 guard pin checks pass at the head: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`
- structure ratchet passes: `python3 tests/structure.py`
- scope `MODE: SCOPED -- 3 script(s) run` (doc_claims, entities, guard_pins), each run at the head: `python3 tests/closure.py select --diff 5b5d86ff38 --workdir <dir>`
- dS 0: no production line changes (ADR-011, Consequences)

## Red checks

- `governance / policy-docs` (red at e7f1fab073, job 143760136786, also run 143725476394 at 346bf82523): `tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD` refuses `target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca, 48 down per 290)`. Inherited, not this diff: the same command in a checkout of origin/main 5b5d86ff38 with no diff (head = base) prints the identical FAIL line and rc=1. The count is of merges on main's history, which a tests-only diff cannot pay down, and the rule's only exemption (`ratchet-budgets.md`, over 20 % CI-time improvement) is not one this change earns. No cheaper detector is owed by this pull request: prepr.sh's machinery-ratchet step already reads it before the handoff. Carry: #3755
- `tests / closures` was red at `346bf825236dc86508d668b3adc3a95d3e30cf5e` (job 143728157225) on INERT READS UNDER-APPROXIMATED: `tests/harness_headers.py` opens the new `dev/audit/rounds/round11/D3/pins-inputs/run.sh`, which its committed `inert_reads` did not list. `closures-autofix` repaired it in `e7f1fab073` (`ci: re-record closures`, one `tests/closures.json` line), and `tests / closures` is green at `e7f1fab073` and at the current head. The cheaper detector exists: `python3 tools/pr/ci_predict.py --apply-inert` run locally before the handoff (`ci-autofix.md`); its standing cost is one local run per evidence landing that adds a script. It was not run for this handoff, so the process state is (b), and no new countermeasure is owed: the step is already in `ci-autofix.md` and the autofix job repairs the miss without a seat.
- `code-scanning alert 70 (py/overly-permissive-file)` (not re-read at this head: the code-scanning API returned 403 to this seat; the facts below are the earlier read): open on `refs/heads/main` since 2026-11-30, at `tests/case_select.py:1368`, a file this diff does not touch. Inherited, not this diff, so no cheaper detector is owed by this pull request; the alert is main's to close.
- `tests / nightly-status`: job 144007871179 at 181652a606 prints `NIGHTLY FAILED: nightly-ha (stable), slow failed in the last verification dispatch` and exits 1; the red it reports is main's own dispatched run 46965669175 (head b622014; failing jobs `nightly-ha (stable)` 143765814637 and `slow` 143765815502), which this diff does not touch. Not owed: `nightly-status` grades main and is outside the set `python3 tools/audit/seat/merge_train.py owed-reds` prints, and the red is one the branch inherits from main's run.

## Forward-carry

- D3-wave-326b26f53972df61 (`_pv_measured_production`, `if not entity_id:` to `if False:`), returned to the judge as a non-finding at this base under ADR-011 step 4: the plan's function-state enumerator (e8aefbb452) reads the function `changed`, and its probe's `ha_none` arm no longer moves (baseline and mutant both `surplus_sum=8.72`, no AttributeError) because the function now reads through `entry_reader(...).read_state_power_kw(...)`, which does not reach the state machine with a falsy id. No pin is written; the non-finding is recorded in `dev/audit/rounds/round11/D3/pins-inputs/run.sh` (its header) and the spec omits it. Carry: #3917 (returned to the D3 wave judge, `handoff/audit-r11-judge-D3`)
- The five survivors in functions the plan's function-state enumerator reads `changed` at this base (d05457b7, d943cc9f, 326b26f5, 349b2e11, 8ab42c4a) were re-located by patch text; four are pinned in `tests/guard_pins.py` and their probes move as judged. Carry: #3917 (R11-D3-PINS-inputs, built here)

## Friction

none
