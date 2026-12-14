# R11-D0-GUESS-ENERGY-SEED: seed two-zone `_dhw_space_starts` with 0.20x of the guess energy and re-derive `#921` on the production objective

## Head

`82f3e59aab7c6d63c20a80cd2348b79e025e1045` (base `3d7b9f6f88b39f038ec22b5887984ea524913536`, post-`#4240` merge).

## Summary

- **`tests/optimality.py` (`#921` stop-rule re-derivation, commit `aa682e1620`)**: Re-derived the `#921` stop-rule check on the optimizer's actual returned production objective (`_r7.objective_value` + `_r7.dhw_breach_penalty`) instead of space-only `score_plan` energy cost. With the 8th candidate (`guess * 0.20`) present in `_dhw_space_starts`, the loosened `ftol=1e-3` arm reaches `space=78.47` by shipping `deferred_energy_cost=19.19` and a worse full objective `108.72` vs production `ftol=1e-6`'s `106.47` (`space=80.22`, `def=14.30`, `+2.11%` gap), bounded at `1.03%` across `Haswell`, `Sandybridge`, and `Nehalem`.
- **`tests/optimality.py` (`D0-s1-01` race & gating tests, commit `aa682e1620`, comment wrap `82f3e59aab`)**: Extended `D0-s1-01`'s anchored challenger with `guess * 0.20` (`_DEEP_LOW_ENERGY_START_FRACTION`) on two-zone solves, added the failing-test-first assertion that `_dhw_space_starts` includes `guess * 0.20` for `two_zone=True` and omits it for `two_zone=False`, and wrapped long comments cleanly under the 40-word comment ratchet.
- **`custom_components/heatpump_optimizer/optimizer.py` (`_dhw_space_starts`, commit `b5248411a1`)**: Added `ranked(energy * _DEEP_LOW_ENERGY_START_FRACTION)` inside the `if two_zone else ()` tuple of `_dhw_space_starts`. Single-zone and space-only paths are unchanged.

Carry 0: resolved in `b5248411a1` and `aa682e1620` — re-derived `#921` on production full objective (1.03% bound across `Haswell`, `Sandybridge`, `Nehalem`), added two-zone-only `guess * 0.20` seed to `_dhw_space_starts` (`108.632169 -> 108.459112` `Haswell`, `108.646299 -> 108.462872` `Nehalem`), and verified D12 matrix + null controls. Carry: R11-D0-GUESS-ENERGY-SEED (items 54637350)

### Failing-test-first proof (`aa682e1620`, Haswell)

Before adding the seed (`b5248411a1`), running the `D0-s1-01` check on `flat` at `aa682e1620` failed `2 of 4` slice checks:
- `DHW flat`: `f_prod=108.632169 f_challenger=108.459112 gap=+0.173058 candidates=6 challenger_candidates=9` -> `FAIL`
- `the DHW path's guess 0.20x seed is a two-zone start only`: `two-zone carries it: False, single zone carries it: False` -> `FAIL`

## Mutation proof

All 7 diff and hand-written mutants probed with `tools/audit/seat/mutant_run.py --probe --diff 3d7b9f6f88b39f038ec22b5887984ea524913536...HEAD` against `tests/optimality.py` (`#921` + `D0-s1-01` on `Haswell`):

- `PROOF custom_components/heatpump_optimizer/optimizer.py:2297 LINE_REVERT: killed by tests/optimality.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/optimizer.py:2295 STMT_DEL: killed by tests/optimality.py, which the diff changed; green on the head and on an inert edit` (advisory rule C: neighbour statement)
- `PROOF ungate_guess_020_single_zone: killed by tests/optimality.py, which the diff changed; green on the head and on an inert edit` (removes `two_zone` guard on `guess * 0.20`)
- `PROOF ftol_1e5: killed by tests/optimality.py, which the diff changed; green on the head and on an inert edit` (advisory rule C: neighbour `ftol` line)
- `PROOF ftol_1e4: killed by tests/optimality.py, which the diff changed; green on the head and on an inert edit` (advisory rule C)
- `PROOF ftol_1e3: killed by tests/optimality.py, which the diff changed; green on the head and on an inert edit` (advisory rule C)
- `PROOF ftol_1e2: killed by tests/optimality.py, which the diff changed; green on the head and on an inert edit` (advisory rule C)

`PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base 3d7b9f6f88b39f038ec22b5887984ea524913536`:
`475 unpinned site(s) of 9479 candidate sites, 475 at the ratchet base 3d7b9f6f88b39f038ec22b5887984ea524913536; the ledger agrees with the deterministic inventory`
`PIN KILLED -- 0 new unpinned site(s) against 3d7b9f6f88b39f038ec22b5887984ea524913536 to drive`

## Null control

- **Single-zone `_dhw_space_starts` gating (`tests/optimality.py`)**: `the DHW path's guess 0.20x seed is a two-zone start only` passes (`two_zone=True` contains `guess * 0.20`; `two_zone=False` omits it) and `ungate_guess_020_single_zone` is `PROOF`-killed.
- **Golden scenario drift (`tests/env_drift.py`, 56 scenarios on `Haswell` vs `3d7b9f6f88`)**: `drifted=0`; `54` of `56` scenarios are byte-identical to `3d7b9f6f88`, including every space-only scenario, every single-zone scenario (`winter_single_dhw`, `winter_single_no_dhw`, `dhw_cold_tank`, `dhw_large_tank`, `dhw_learned_windows`, `dhw_schedule_off`, `valve_storage_*`, `wood_coil`), `flat_prices`, all 5 `coord_*` scenarios, and `config_flow`. The only 2 moved scenarios are both `may_drift` two-zone DHW scenarios (`shoulder_two_zone` and `tariff_plus_two_zone`), leaving `tests/golden/claimed_drift.txt` untouched (`claims hygiene: origin/main ok`).
- **Two-zone `flat` vs `Sandybridge`**: On `Sandybridge`, where `guessdeep` (`108.868056`, `+0.226739`) does not beat `prod1` (`108.641316`), multi-start retains `prod1` (`108.641316`, `gap=+0.000000`).

## Figures

Kernel availability on this host: `Haswell`, `Sandybridge`, and `Nehalem` executed natively; `SkylakeX` could not execute here (`OPENBLAS_CORETYPE=SkylakeX` aborts with `SIGILL`, exit `132`, because this CPU lacks `avx512f`). Prior `SkylakeX` `#4240` reference at `308922ce70` was `-0.185` on `flat` and `78.47` vs `80.22` on `#921`.

### 1. `dev/audit/harnesses/r11_d0_solver_basins.py probe flat` (baseline `3d7b9f6f88` vs head `82f3e59aab`)

Commands run on `Haswell`, `Sandybridge`, and `Nehalem`:
- `OPENBLAS_CORETYPE=Haswell python3 dev/audit/harnesses/r11_d0_solver_basins.py probe flat`
- `OPENBLAS_CORETYPE=Sandybridge python3 dev/audit/harnesses/r11_d0_solver_basins.py probe flat`
- `OPENBLAS_CORETYPE=Nehalem python3 dev/audit/harnesses/r11_d0_solver_basins.py probe flat`

| Kernel | Base `3d7b9f6f88` (`ncand=6`) | Head `82f3e59aab` (`ncand=7`) | `guessdeep` delta (`base -> head`) |
| --- | --- | --- | --- |
| `Haswell` | `prod=108.632169` | `prod=108.459112` | `d=-0.173058 -> d=+0.000000` |
| `Sandybridge` | `prod=108.641316` | `prod=108.641316` | `d=+0.226739 -> d=+0.226739` |
| `Nehalem` | `prod=108.646299` | `prod=108.462872` | `d=-0.183427 -> d=+0.000000` |

### 2. `tests/optimality.py` across kernels (`#921`, `#3881` continuation, and `D0-s1-01` 9-cell D12 matrix)

Executed cleanly as AST slices on `tests/optimality.py` to stay under the 600s host command ceiling (`Haswell` also verified `1..665` plus `#1409` `ALL 17 OPTIMALITY #1409 PASSED` in standalone runs):

| Check / Cell | `Haswell` | `Sandybridge` | `Nehalem` | `candidates` / `challenger` |
| --- | --- | --- | --- | --- |
| `#921` stop-rule (`stop-prod` vs `stop-rule`) | `106.47` (`space 80.22`) vs `108.72` (`space 78.47`), `viol 0.000` | `106.47` (`space 80.22`) vs `108.72` (`space 78.47`), `viol 0.000` | `106.47` (`space 80.22`) vs `108.72` (`space 78.47`), `viol 0.000` | `ok` |
| `#3881` `continuation_low_tank` | `j_on=105.640213`, `j_off=105.640213`, `reg=+0.000000` | `j_on=105.647294`, `j_off=105.647294`, `reg=+0.000000` | `j_on=105.647614`, `j_off=105.647614`, `reg=+0.000000` | `ok` |
| `winter_typical` (2-zone DHW) | `87.493397` (`gap=+0.000000`) | `87.931122` (`gap=+0.000000`) | `87.873200` (`gap=+0.000000`) | `7` / `10` |
| `winter_moderate` (2-zone DHW) | `106.867625` (`gap=+0.000000`) | `106.631031` (`gap=+0.000000`) | `106.875485` (`gap=+0.000000`) | `7` / `10` |
| `flat` (2-zone DHW flat prices) | `108.459112` (`gap=+0.000000`) | `108.641316` (`gap=+0.000000`) | `108.462872` (`gap=+0.000000`) | `7` / `10` |
| `flat-48h` (2-zone DHW 48h) | `166.536965` (`gap=+0.000000`) | `166.536965` (`gap=+0.000000`) | `166.536958` (`gap=+0.000000`) | `5` / `7` |
| `away-setback` (2-zone DHW setback) | `90.494588` (`gap=+0.000000`) | `90.494587` (`gap=+0.000000`) | `90.494576` (`gap=+0.000000`) | `5` / `7` |
| `combi` (1-zone combi mixing valve) | `88.123771` (`gap=+0.000000`) | `88.123771` (`gap=+0.000000`) | `88.123771` (`gap=+0.000000`) | `5` / `7` |
| `priced-stops` (2-zone priced stops) | `88.607258` (`gap=+0.000000`) | `88.607265` (`gap=+0.000000`) | `88.607263` (`gap=+0.000000`) | `7` / `10` |
| `wood-coil` (2-zone wood DHW sensed) | `103.291312` (`gap=+0.000000`) | `103.297819` (`gap=+0.000000`) | `103.186307` (`gap=+0.000000`) | `7` / `10` |
| `wood-coil-unsensed` (2-zone wood DHW unsensed) | `111.156621` (`gap=+0.000000`) | `111.156650` (`gap=+0.000000`) | `111.156661` (`gap=+0.000000`) | `7` / `10` |

### 3. D12 Matrix & Governance Gates

- **D12 axis coverage**: Single-zone (`combi`, `winter_single_dhw`, `winter_single_no_dhw`), two-zone (`winter_typical`, `winter_moderate`, `flat`, `flat-48h`, `away-setback`, `winter_two_zone_dhw`, `winter_two_zone_no_dhw`), combi store behind mixing valve (`combi`), 504 L / large buffer / storage (`dhw_large_tank`, `valve_storage`, `valve_storage_small_tank`, `wood_two_tank`), priced switch stops (`priced-stops`), wood DHW coil with tank sensor read (`wood-coil`, `wood_coil`) and absent (`wood-coil-unsensed`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (21/21 metrics `ok`, `class_excess_loc=16746`, `module_excess_loc=21648`, `seam_cut_total=415`, `max_cc=44`).
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 473 checks PASSED` (`long_units_base=2262`, `long_units_head=2261`, 40-word comment ratchet passed).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- Full 56-scenario golden drift check on `Haswell` (`0..25`, `25..34`, `34..37`, `37..39`, `39..42`, `42..56` vs `3d7b9f6f88`): `drifted=0`, `54` byte-identical, `2` `may_drift` moved (`shoulder_two_zone`: `predicted_cost 9.136423 -> 9.0971`, `predicted_savings 10.311503 -> 10.325971`; `tariff_plus_two_zone`: `predicted_savings 61.912111 -> 62.178518`).

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I agree to the contributor licence terms for this repository.
Third-party: none
