Re-measured `#4183` P2's all-off arm hot-water withdrawal bound (`_off_breaches_hot_water` and `_OFF_DHW_SHORTFALL_K`) against `origin/main` (`5d7d53fc11`, which includes `#4254` `R11-D0-COMBI-DHW-BREACH-PRICE` breach pricing in `_lowest_arm` / `_better_objective`) and removed it as dead code.

Why this is safe now:
- With `#4254` merged, `arm_through` computes `dhw_breach_cost = hot_water_breach_cost(self._dhw_requirement, walk[4], prices) * self.config.price_weight` and `_better_objective` ranks `objective_value + dhw_breach_cost` on both sides.
- Disabling `_off_breaches_hot_water` across all 318 checks of `tests/features_plan.py` leaves 316 checks green; the only 2 failures were the two checks asserting directly on `_off_breaches_hot_water` itself (`T1 under the hot-water gate`, which forced `off` to win `_better_objective`, and the unit check calling `_off_breaches_hot_water`).
- Unforced on T1 (`_cr1g`) and T2 (`_cr2`), the breaching all-off arm (`0.5756 K` / `0.4386 K` short, `dhw_breach_cost` `2216.0896` / `1688.4578`) now loses directly to the holding descended arm (`0.0231 K` / `0.0000 K` short, `dhw_breach_cost = 0.0`) through `_better_objective`.
- Deleted `_OFF_DHW_SHORTFALL_K`, `_off_breaches_hot_water`, and the unused `dhw_shortfall_k` field on `arm_through`'s `SimpleNamespace` (keeping `_dhw_shortfall_k`, still used by `_publish_breach_reports` for `dhw_floor_breach_c`), updated `tests/features_plan.py`, dropped the 3 obsolete `killed_by` ledger pins, and recorded the reduced `module_excess_loc` (`21593 -> 21583`) in `tests/structure_budgets.json`.
- Carry 0: answered here — re-measured `#4183` P2's `_off_breaches_hot_water` bound against `origin/main` (`5d7d53fc11`, `#4254` merged) and removed it as dead code.

## Head

ce7c41f1d8be0c255e888534bbad2a18f2e49e45

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --diff origin/main...HEAD --cmd "python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py section"` (baseline `105.4s`, `0` survivors across all 4 diff mutants: `optimizer.py:2157 LINE_REVERT`, `optimizer.py:6038 LINE_REVERT`, `optimizer.py:2157 STMT_DEL`, `optimizer.py:6036 STMT_DEL`; `rc=0`).
Manual single-mutant runs against `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py section`:
- `custom_components/heatpump_optimizer/optimizer.py:2157 STMT_DEL` (`pass` in place of `shipped = shipped if off is None else _better_objective(shipped, off)`): `5 of 14 ALL-OFF ARM SECTION CHECKS FAILED` (`T1`, `T1 with no buffer volume`, `T2`, `T5`, `T7`).
- `custom_components/heatpump_optimizer/optimizer.py:6038 LINE_REVERT` (restoring unused `dhw_shortfall_k=_dhw_shortfall_k(self._dhw_requirement, walk[4]),` on `arm_through`): `1 of 14 ALL-OFF ARM SECTION CHECKS FAILED` (`FAIL T1 unforced: the breaching all-off arm loses to a holding descended arm on breach-priced ranking  [breach_cost 0.0; site _co_optimize]`).
- `custom_components/heatpump_optimizer/optimizer.py:2157 LINE_REVERT` restores `_off_breaches_hot_water(off, shipped)` and fails with `NameError` because `_off_breaches_hot_water` is deleted.

## Null control

`PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py --unpriced` (zeroing `hot_water_breach_cost`):
- `combi store, 504 l buffer at 0 degC`: priced ships descended solve 0 (`0763a690658d4721`, `short_k 14.601`, `predicted_cost 9.4229`, `74639.7014` vs off `892612.1659`); unpriced ships all-off solve 0 (`1ba749323e987fed`, `short_k 25.944`, `predicted_cost 6.0013`, `16.9279` vs descended `22.9596`).
- `combi store, 504 l buffer, mild at 9 degC`: priced ships descended solve 1 (`beb751d49cd02308`, `short_k 6.152`, `predicted_cost 4.7567`, `119373.6166` vs off `170934.7085`); unpriced ships all-off solve 0 (`a451b5a1fbac6f86`, `short_k 15.998`, `predicted_cost 4.5525`, `21.9224` vs descended `22.1335`).
- Baseline `origin/main` (`5d7d53fc11`) vs head (`ce7c41f1d8`): all 7 rows of `r11_d0_combi_dhw_breach_price.py` (priced and `--unpriced`) and `r11_nightly_cold_rank_p2.py combi` print identical schedules, `short_k`, and `predicted_cost`.

## Figures

- `grep -rn "_off_breaches_hot_water\|_OFF_DHW_SHORTFALL_K\|dhw_shortfall_k" custom_components/heatpump_optimizer/` — 0 hits for `_off_breaches_hot_water`, `_OFF_DHW_SHORTFALL_K`, or `dhw_shortfall_k=` attribute; only `_dhw_shortfall_k` remains (used at `optimizer.py:5149` for `dhw_floor_breach_c`).
- `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py` — 7 rows, identical to `5d7d53fc11` (`0763a690658d4721`, `beb751d49cd02308`, `e8edd7e42a2915f8`, `4ae921892796ed6b`, `e13dd8bb9ddfc446`, `013b0401adf8c291`, `72a0b14be67ea725`).
- `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py --unpriced` — 7 rows, identical to `5d7d53fc11` (`1ba749323e987fed`, `a451b5a1fbac6f86`, `e8edd7e42a2915f8`, `4ae921892796ed6b`, `e13dd8bb9ddfc446`, `013b0401adf8c291`, `72a0b14be67ea725`).
- `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section` — `ALL 29 BREACH PRICE SECTION CHECKS PASSED`.
- `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py section` — `ALL 14 ALL-OFF ARM SECTION CHECKS PASSED`.
- `PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_nightly_cold_rank_p2.py combi` — `predicted_cost 9.42 room_min 20.732 space_kwh 16.337` (identical to `5d7d53fc11`).
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/structure.py` — `STRUCTURE RATCHET PASSED` (`module_excess_loc 21583 <= 21583`, down `-10` from `21593`).
- `python3 tools/audit/archscore/score.py --diff 5d7d53fc11` — `Architecture score: dS +0.0000 NULL`.
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/entities.py` — `ALL 473 checks PASSED`.
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/guard_pins.py` — `ALL 602 GUARD PIN CHECKS PASSED`.
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/golden.py` — `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main`, `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
