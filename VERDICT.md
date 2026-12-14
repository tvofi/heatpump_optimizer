Fix review: merge 9f293502ed75d4c09d4b9964d87aeecb1c64ff13

bus-nonce: df8953960e9a70f39b471a09e740411b
Round: 1

## Summary

Independent adversarial review of PR #4289 (`fix/r11-cold-rank-bound-remeasure-2`, `R11-COLD-RANK-BOUND-REMEASURE`) at head `9f293502ed75d4c09d4b9964d87aeecb1c64ff13` against the three-dot merge base `41015b806c54db1669df30722ff1dbfefd7dd947` (`origin/main` at `518e7d94ee78dc36bb6c9ffd598f2755d38f4cac`).

The production change deletes the dead `_OFF_DHW_SHORTFALL_K = 0.05` constant, `_off_breaches_hot_water`, and the unused `dhw_shortfall_k` attribute on `arm_through`'s `SimpleNamespace` in `custom_components/heatpump_optimizer/optimizer.py` (-10 net lines), keeping `_dhw_shortfall_k` (`optimizer.py:2175`, used at `:5163` for `dhw_floor_breach_c`). With `#4254` merged (`dhw_breach_cost = hot_water_breach_cost(...) * self.config.price_weight` ranked on both sides of `_better_objective`), `_lowest_arm` ranks `off` directly via `_better_objective(shipped, off)` without the unpriced 0.05 K withdrawal gate. All finder harnesses, section checks, D12/adversarial probes, structural/pin/drift checks, and mutation proofs pass against `41015b806c54db1669df30722ff1dbfefd7dd947`.

Note: root-cause-detectable: on earlier PR commit `6087a5cf2c`, `tests / fast (3.14, 2/4)` (job `151408218048`) and rollup `gate` (`151417082955`, `151417963657`) failed `tests/features_model.py` (`2 of 185`: `the wood temps the DHW planner prices the coil at are the published plan's` and `and the draws it credits are the draws the published plan's coil applies, step by step`, `1.1728 K / 0.009930 kW`, `P=_co_optimize`), while `## Red checks` says `none`. This is main's pre-existing non-AVX512 EPYC flake (detectable locally via `NPY_DISABLE_CPU_FEATURES`) and cleared on later heads including `9f293502ed`. Carry: R11-ZERO-POWER-BUILDS-T3

Note: stale-body: `## Head` names `6087a5cf2c` (authored code head `ce7c41f1d8`) before four `ci: merge main` commits to `9f293502ed`, and `## Figures` cites authored-base `5d7d53fc11` figures (`0763a690658d4721`, `9.4229`, `module_excess_loc 21593 -> 21583`, `optimizer.py:2157`, `473` entity checks, `318/316` plan checks) instead of the re-merged `41015b806c` baseline (`d7186b8fa1fd2341`, `9.2850`, `module_excess_loc 21579 -> 21569`, `optimizer.py:2149`, `3091` entity checks, `328` plan checks); `review_carry.py` prints `CARRY` and re-derivation at `9f293502ed` against `41015b806c` passes (paperwork only under C5). Carry: dismissed: stale body figures superseded by ci: merge main under review_carry CARRY

## Findings

none

## Evidence

- `HEAD` (`9f293502ed75d4c09d4b9964d87aeecb1c64ff13`) vs merge base `41015b806c54db1669df30722ff1dbfefd7dd947` (`origin/main` `518e7d94ee78dc36bb6c9ffd598f2755d38f4cac`): `git merge-tree --write-tree origin/main 9f293502ed75d4c09d4b9964d87aeecb1c64ff13` exits `0` (`dd3c092865e7a2b23906f5f03d0306bd75cf5875`, clean merge).
- Live PR `#4289` (`OPEN`, `MERGEABLE`, `isDraft=true` pending merge order behind `R11-ZERO-POWER-BUILDS-T3`): `gate` (`151874985527`) `success`, `pr-contract / pr-contract` (`151873136316`) `success`, `tests / fast (3.14, 1/4..4/4)` (`151848074464`, `151848074373`, `151848075025`, `151848075163`) all `success`, `tests / mutation` (`151848197938`) `success` (`475 unpinned site(s) of 9469 candidate sites, 475 at the ratchet base 41015b806c54db1669df30722ff1dbfefd7dd947`, `no mutant is both generatable and drivable`, `MUTATION TABLE PASSED (empty pool)`). Non-gating reds `tests / replay` (`151848071497`, `synthetic-dhw-only.json: cycle_cost cpu_ratio 2.204 over budget 2.084`) and `tests / nightly-status` (`151848067301`, scheduled `mutation-nightly` on `94b29e2`) are outside `owed-reds`.
- `python3 -I tools/audit/seat/merge_train.py classify 9f293502ed75d4c09d4b9964d87aeecb1c64ff13 --repo tvofi/heatpump_optimizer --pr 4289 --stage verdict`: `GREEN 9f293502ed75d4c09d4b9964d87aeecb1c64ff13 pending: none red: none stage: verdict ready cause: none reds: tests / nightly-status=introduced tests / replay=introduced` (`rc=0`).
- `VERSION` (`10.4.8`), `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` heading untouched (`git diff 41015b806c54db1669df30722ff1dbfefd7dd947...9f293502ed75d4c09d4b9964d87aeecb1c64ff13 -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md` empty).
- Harnesses at both merge base `41015b806c` and head `9f293502ed`:
  - `r11_d0_combi_dhw_breach_price.py`: all 7 rows byte-identical (`d7186b8fa1fd2341`, `2d3853ec83ec0c35`, `340dd8f499eee989`, `1b12c6a5ad11bc61`, `ad1c974f9024c832`, `1a5bed2eea449af0`, `147332406cab984b`; `combi store, 504 l buffer at 0 degC` ships solve 0 descended `short_k 14.988`, `predicted_cost 9.2850`).
  - `r11_d0_combi_dhw_breach_price.py --unpriced` (null control): all 7 rows byte-identical (`9b2513974778f527`, `03fa1bfe99d7895d`, `340dd8f499eee989`, `1b12c6a5ad11bc61`, `ad1c974f9024c832`, `1a5bed2eea449af0`, `147332406cab984b`; `combi store, 504 l buffer at 0 degC` flips to all-off `short_k 25.944`, `predicted_cost 6.0013`).
  - `r11_d0_combi_dhw_breach_price.py section`: `ALL 29 BREACH PRICE SECTION CHECKS PASSED` at both `41015b806c` and `9f293502ed`.
  - `r11_nightly_cold_rank_p2.py section`: `ALL 14 ALL-OFF ARM SECTION CHECKS PASSED` at both `41015b806c` and `9f293502ed`.
  - `r11_nightly_cold_rank_p2.py combi`: identical at both ends (`predicted_cost 9.29 room_min 20.732 space_kwh 15.675`).
  - `r11_nightly_cold_rank_p2.py digest`: all 4 cells identical at both ends (`cf3f89f728c97327`, `cf3f89f728c97327`, `446c78fd1b791553`, `c7636c611244b0d1`).
- Mutation proof (`mutant_run.py --list --diff 41015b806c...HEAD` draws 4 diff mutants, all killed against `r11_nightly_cold_rank_p2.py section`):
  - `optimizer.py:2149 LINE_REVERT`: `rc=1` (`NameError: name '_off_breaches_hot_water' is not defined`).
  - `optimizer.py:6036 STMT_DEL`: `rc=1` (`AttributeError: 'NoneType' object has no attribute 'kept'`).
  - `optimizer.py:2149 STMT_DEL`: `rc=1` (`5 of 14 ALL-OFF ARM SECTION CHECKS FAILED`: `T1`, `T1 with no buffer volume`, `T2`, `T5`, `T7`).
  - `optimizer.py:6038 LINE_REVERT`: `rc=1` (`1 of 14 ALL-OFF ARM SECTION CHECKS FAILED`: `T1 unforced`).
  - Full-revert semantic mutant (`optimizer.py` at `41015b806c` against `9f293502ed` tests): `rc=1` (`3 of 14 ALL-OFF ARM SECTION CHECKS FAILED`: `T1`, `T1 unforced`, `T2`).
  - Deleted mutation-ledger pins (`@module.CONST.c4491d3e.json`, `_off_breaches_hot_water.CMP_BOUND.86c09f3b.json`, `_off_breaches_hot_water.RETURN_DEL.86c09f3b.json`): verified all 3 belong exclusively to the deleted symbols; repo grep finds 0 remaining callers/attributes of `_off_breaches_hot_water` or `_OFF_DHW_SHORTFALL_K` (`r11_nightly_cold_rank_p2.py:123` guards with `getattr`).
- Suite & static checks:
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED` (`module_excess_loc 21569 <= 21569`, down 10 from `41015b806c`'s `21579`, matching the `-10` LOC diff in `optimizer.py`).
  - `tools/audit/archscore/score.py --diff 41015b806c`: `Architecture score: dS +0.0000 NULL`.
  - `tests/guard_pins.py`: `ALL 602 GUARD PIN CHECKS PASSED`.
  - `tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
  - `tests/env_drift.py 41015b806c` (5 sensitive fixtures including `wood_coil`): `NO UNCLAIMED DRIFT: 5 scenario(s) checked`, `NO STALE FIXTURE: 5 committed fixture(s) still match`.
  - Full `tests/features_plan.py` (`ALL 328 FEATURE CHECKS (PLAN SEAM) PASSED` in `tests / fast (3.14, 2/4)` `151848074373`), full `tests/entities.py` (`ALL 3091 ENTITY CHECKS PASSED` in `tests / fast (3.14, 1/4)` `151848074464`), and full `tests/golden.py` / `env_drift.py --all` (`NO UNCLAIMED DRIFT: 56 scenario(s) checked against 41015b806c` in `tests / fast (3.14, 4/4)` `151848075163`) cited from green CI on `9f293502ed`; locally modified `_sco_lo` unit block (`tests/features_plan.py:3637`) passed (`SCO_LO CHECKS PASSED`).
  - `carry_audit.py pr 4289`: `CARRY-AUDIT #4289: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)`.
- Adversarial probes (`wood_coil` across `price_weight` `0.0 / 0.1 / 1.0`, `comfort_weight` `5.0 / 50.0`, zero/negative prices, and `8 / 12 / 16 kW` external heat): `both` wins every tested regime cleanly, consistent with `#4254` currency scaling.
