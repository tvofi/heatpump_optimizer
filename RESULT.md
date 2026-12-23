# RESULT: merge #4809's handoff onto wave 2b

Head: `bcd41aa8cd51c762ee9186345243b0b6ed4bdaed` on `refs/heads/handoff/r12-fix-4809-w2b`.
Parents: `2ac6510a6fa4ad7638102fa55eebd1ab5d1e1192` (handoff/r12-fix-4809) and `a19c1343a92f5416c3eb996dfde7bcd195866e54` (batch/r12-w2b).
Merge base of the two: `ed93672c04138000de371b57df5c5c09f228bab3`. No pull request opened or edited; no batch/ ref or pull request branch pushed.

## Conflicts git reported

Every mutant ran in its own worktree at the head. "Red" quotes the check that failed.

| file | #4809 wanted | wave 2b wanted | resolution | #4809's mutant | wave 2b's mutant |
|---|---|---|---|---|---|
| coordinator.py, the pending settlement | `pending_scenario_field(..., owner=self.entry)`: the refused-row latch lives on the config entry | `pending_settlement` takes `_live_reader(self)`, not a second `entry_reader(...)` built in place | both lines | `owner=None`: red, `R12 N-log-flood barrier owners` (refused `_record_accuracy` / `pending_scenario_field`) | the inline `entry_reader(...)` put back: red, `tests/structure.py` class_excess_loc 16296 > 16295, max_class_loc 7386 > 7385, module_excess_loc 21451 > 21450 (see Limits) |
| price_model.py, `pull_prices` | `currency` scales the plausibility bound; `owner` holds the latch | VAT and surcharge parsed by `EntryConfig.from_mapping`, the try/except removed | wave's parse, then `currency, owner=owner`; no second reader of either option | `currency` dropped: red, `_keep_plausible_rows rejects bool and pull_prices forwards currency (#4502)`, the one red of 377. `owner` dropped: red, `R12 N-log-flood barrier owners` | VAT read raw from the mapping: red, `pull_prices agrees with EntryConfig on every price_vat and price_surcharge probe (#4710)` |
| tests/entities.py, `_egb3_resolve` | the `grid_view_bundle` pin with `owner=self.entry` | the `coordinator_payload` pin with `_live_reader(self)` | one entry from each side | production passes `owner=self`: red, `EG-B3: every merge source in the payload producers is resolved` | production builds `entry_reader(...)` in the lambda: red, the same check, naming `hybrid_source.coordinator_payload` |
| tests/features_frozen_budgets.json | cap 106220 (features.py shrunk by 4) | cap 106190 (shrunk by 34) | re-recorded from the merged file: 106186 | wave's features.py, so #4809's cut undone: red, 106190 above 106186 | #4809's features.py, so the wave's cut undone: red, 106220 above 106186 |
| tests/features_surface.py | the #4502 one-warning-per-spell section | the #4710 option-readers section | both sections, whole | the two scenario latches share one key: red, both #4502 checks | `describe_setup` reads the wood tank volume itself with its own default: red, `every reader of a parsed number reads what EntryConfig reads` (#4710) |

## Conflicts git did not report

Both are wave tests written against signatures #4809 changed. They merged cleanly and failed when run.

1. tests/entities.py, #4710: the stub of `prices_from_entity_state` took three arguments, and `pull_prices` now also passes `currency` and `owner`.
   Unfixed: `TypeError: <lambda>() got an unexpected keyword argument 'owner'`. The stub now accepts them; the assertion is unchanged.
2. tests/features_surface.py: nine calls lacked the `owner` #4809 requires (`_entity_price_check` 4, `_resolve_entity_price` 4, `entry_live_scenario_state` 1).
   Unfixed: `TypeError: _entity_price_check() missing 1 required positional argument: 'owner'`. Each passes `owner=None`, as #4809's own calls in that file do; no assertion changed.
   An AST sweep of custom_components/, tests/, tools/ and dev/audit/harnesses/ found these nine and no other failing call. It matches by name, so an aliased import would escape it.

## Budgets, measured on the merged tree

No number rises above either parent.

| metric | #4809 | wave 2b | merged, measured |
|---|---|---|---|
| class_excess_loc | 16331 | 16326 | 16295 |
| max_class_loc | 7397 | 7410 | 7385 |
| module_excess_loc | 21485 | 21469 | 21450 |
| functions_cc_over_15 | 25 | 24 | 24 |
| in_function_copies | 8 | 10 | 8 |
| features.py lines | 106220 | 106190 | 106186 |

- structure_budgets.json was written by the merge driver as a sum of deltas; `python3 tests/structure.py` then measured the tree and every metric equals its budget. `recorded_at` is #4809's.
- `features_freeze.py --record` also dropped the span id `R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on`. Neither parent's tests/features.py has that span (it is in tests/features_surface.py); both manifests still listed it.
- stress_budgets.json is wave 2b's, byte for byte.

## Limits

- Wave 2b's coordinator.py mutant behaves the same as the resolution, so only the line ratchet catches it. No behaviour test pins that call to `_live_reader`.
- The `EG-B3` and `R12 N-log-flood` mutants ran those check statements, taken from tests/entities.py with the 52 statements they depend on, not the whole script. The unmutated control was green on both.

## Commands and their rc, all at the head

`GATE_SCOPE=auto GATE_SCOPE_BASE=a19c1343a92f GOLDEN_MODE=drift GOLDEN_REF=ab2570b5d14d ./tests/run.sh` read `MODE: SCOPED -- 38 script(s) run, 6 scoped out`.
It was stopped by hand once only one serial lane was left (**no overall rc**), with nothing red. The remaining scripts ran directly at the same commit, two at a time, and the two that need the machine alone ran one after the other. Every script the scope names has a result below.

| how | command | rc |
|---|---|---|
| run.sh | `env_drift.py --claims-only`, `env_drift.py --all`, `closure.py selftest`, `validate.py`, `edge.py`, `backtest.py`, `arch_score_head.py`, `boost_drift_replay.py`, `optimality.py`, `plan_view.py`, `card.mjs`, `card_drift.mjs`, `features.py`, `features_plan.py` | 0 each |
| direct | `entities.py` (3286 checks) | 0 |
| direct | `features_surface.py` (868 checks), `features_model.py`, `features_inputs.py`, `features_actuation.py`, `features_cycle.py`, `features_dhw.py`, `block_duty.py`, `boost_duration.py`, `wood_advisor.py`, `config_flow_steps.py`, `assistant.py`, `cycle_lane.py`, `structure.py`, `typing_ruler.py`, `manual_plan.py`, `solar_alignment.py`, `guard_pins.py`, `debug_collect.py`, `finite_boundary.py`, `class_ratchet.py`, `layout.py`, `deployment_shape.py` | 0 each |
| direct, alone | `harness_headers.py`, `stress.py` (136 checks) | 0 each |
| direct | `doc_claims.py` | **1**, inherited, see below |
| not run | `golden.py`: run.sh replaces it with `env_drift.py --all` in drift mode | - |
| direct | `features_freeze.py --check` | 0 |
| mutants | seven from the conflict table: `structure.py`, `features_plan.py`, `features_surface.py` twice, `features_freeze.py --check` twice, `case_select.py run tests/entities.py` on `Config entry migration` | 1 each |
| mutants | the other four, on extracted `entities.py` checks (`owner=None`, `owner` dropped, `owner=self`, inline reader) | the check printed FAIL; the extract itself exits 0 because it omits the script's closing exit |

prepr.sh and handoff_push.sh were not run: the second opens a pull request, which this job forbids.

## Red inherited from wave 2b

`tests/doc_claims.py` fails 1 of 478: the comment ratchet refuses `tests/harness_headers.py`, long units 5 -> 6, "Frozen baseline files that predated this check are grandfathered per exact defect ...".
The same script at a19c1343a92f alone fails the same single check. #4809 and this resolution do not touch that file (its blob is the wave's), so it is left as it is: the wave needs that sentence shortened.

Comms topic used: `resolve-4809-w2b`; `seat_comms.sh` refuses the one named in the brief (spaces and `#`).
