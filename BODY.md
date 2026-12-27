Batch I-2 (`r12-batch-i2-simplify`): pre-staged stack of the four reviewed Round 12 simplification handoffs (`R12-SIMPLIFY-P10`, `P11`, `P12`, `P14`) on top of Batch I-1a (`refs/heads/handoff/r12-batch-i1a-solver`, `84939239831e79fce90343e76f9066c53cfc41d6`).

All four handoffs carry `Fix review: merge` verdicts with no blocking findings:
- `R12-SIMPLIFY-P10`: merged `3e6c2b6c9ff36f67912289961e6e7bf463390bc2` (verdict `probe/pre-simplify-p10-3e6c2b6c-local`; clean merge; `ciproxy/job-tariff-rows-p10-p14` reports 12 equal / 0 worse).
- `R12-SIMPLIFY-P11`: merged `6dab17757ca6c7319dd732a2d0f36baa07d5731e` (verdict `probe/pre-simplify-p11-1d69846f-local`, naming `6dab17757c`; resolved 6 conflicts preserving I-1a's `since=`/`opened`, `charge_reads(...)`, `not store.combi`, `lru_cache`, unindented pending block, `admitted(...)` tokens, and `_thermostat_demand` 8-arg call, alongside P11's `learning_freeze.space_evidence`, `pending_unplanned_charge(split)`, `outlet_bounded_kw` cleanup, `tank_law` removal, `cast`, and `single_valve_rates(..., pump_kw=_sd)`).
- `R12-SIMPLIFY-P12`: merged `6a2c63ed62eea4664f915e3662053706851cb949` (verdict `probe/pre-simplify-p12-6a2c63ed-local`; clean merge; base `c19f3a29a94d` and `fa4cebecc8` are both ancestors of I-1a).
- `R12-SIMPLIFY-P14`: cherry-picked `9ecadb1852c25da6b06ab7c5cf6a746e781c3259` (verdict `probe/pre-simplify-p14-9ecadb18-local`; cherry-picked rather than merged so its unrequested base `d802c2075e` containing `R12-MOVE-M4-OPTIONS-SCHEMA` and the zone-group editor is excluded; resolved 3 conflicts preserving I-1a's `stored[key]` lookup in `assistant.py`, omitting `value == ""` in `config_flow.py`, and keeping `dict[str, Any]` on `entity.device_naming`; updated stale `_br_cf._same_setting` call in `tests/features_surface.py:1674` to `_br_cf.same_setting`).

Batch hygiene commits:
- `49484d216d`: dropped 8 stale mutation ledger pins whose source lines changed across the P11/P14 merge (`wood_fuel.py` x3, `assistant.py` x3, `config_flow.py` x2).
- `69beaab291`: recorded `tests/structure_budgets.json` reductions (`class_excess_loc` 15283 -> 15275, `max_class_loc` 6620 -> 6619, `module_excess_loc` 19548 -> 19528).
- `f84eb1e956`: updated `tests/features_surface.py:1674` from `_br_cf._same_setting` to `_br_cf.same_setting`.

Note: `VERSION`, `manifest.json` version, and `RELEASE_NOTES.md` are untouched vs `84939239831e`. Total added unpinned mutation sites over `84939239831e` is 39 (821 vs 791, net +30), within the <= 60 batch threshold — no split required.

## Head

`f84eb1e956a6aaa160cb5fff9ff288b461b79b5b`

## Mutation proof

Per-group mutation proofs were executed and approved in each group's fix review before batching:
- P10 (`probe/pre-simplify-p10-3e6c2b6c-local`): `tariff.py:422 LINE_REVERT` killed by `tests/guard_pins.py`.
- P11 (`probe/pre-simplify-p11-1d69846f-local`): 9 of 9 reviewer mutants killed across `features.py`, `features_surface.py`, `features_inputs.py`, `features_model.py`, `features_actuation.py`, and golden plans.
- P12 (`probe/pre-simplify-p12-6a2c63ed-local`): 7 of 7 reviewer mutants killed by `tests/features_actuation.py`.
- P14 (`probe/pre-simplify-p14-9ecadb18-local`): 18 of 20 reviewer mutants killed (2 pre-existing test gaps noted as non-blocking).

New unpinned mutation inventory on this batch against `84939239831e`:
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base 84939239831e`: 821 unpinned sites vs 791 at `84939239831e` (39 added by this diff, net +30; 0 stale pins).

## Null control

- P10 (`PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/r12_simplify_p10_exact_bill.py --day-peak`): `cases 4000, on a day without a peak 2724, differences 0; planted 8 kW differs in 2154`.
- P14 (`PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/r12_simplify_p14_ab.py --base HEAD`): 0 differing rows across all 12 rules (`repairs` 2142, `commanded` 16, `price` 144, `scenario` 512, `live` 64, `same_flow` 441, `same_assistant` 441, `drift` 100, `floor` 10, `number` 30, `whatif` 399, `notrun` 399).
- P14 A/B vs `84939239831e` (`PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/r12_simplify_p14_ab.py --base 84939239831e`): 0 differ on `repairs`/`commanded`/`price`/`scenario`/`live`/`number`/`whatif`/`notrun`; expected differences on `same_flow` (12/441), `same_assistant` (37/441), `drift` (13/100), and `floor` (1/10) — float tolerance 1e-9 / number-vs-text and `OverflowError` -> unset/False.
- `R12-OUTSIDE-REPORT-LEARN-WHY` check in `tests/features_surface.py:13310` reproduced identically on untouched `84939239831e` and on `HEAD` (`idle_coasting` -> `KeyError: 'drivers'`).

## Figures

- `python3 -m py_compile` on all 48 added/modified Python files: exit 0 (`PY_COMPILE OK`).
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: exit 0 after recording `class_excess_loc=15275` (`max_class_loc=6619`, `module_excess_loc=19528`, all other 22 metrics flat vs `84939239831e`).
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tools/audit/seat/ref_privacy.py --check`: 38 file(s) with a push site, 14 guarded, 8900 line(s) added since `df1b732a1bc4` judged, 0 refused.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref handoff/r12-batch-i2-simplify --commits f84eb1e956a6aaa160cb5fff9ff288b461b79b5b --over 84939239831e`: exit 0 (0 findings).
- `PYTHONPATH=tests/hastub python3 tests/assistant.py`: `ALL 187 assistant checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: `ALL 1292 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/debug_collect.py`: `ALL 237 DEBUG COLLECT CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`: `RESULT classes=27 controls_run=25 void=1 failed=0`.
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 380 FEATURE CHECKS (inputs) PASSED`.
- `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: `ALL 94 FEATURE CHECKS (CYCLE SEAM) PASSED`.
- `PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/r12_simplify_p10_exact_bill.py --day-peak`: `cases 4000, on a day without a peak 2724, differences 0; planted 8 kW differs in 2154`.
- `PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/r12_simplify_p14_ab.py --base 84939239831e`: matches P14 verdict counts (12/441 `same_flow`, 37/441 `same_assistant`, 13/100 `drift`, 1/10 `floor`, 0 on other 8 rules).
- `tests/mutation_table.py --scope changed --base 84939239831e`: 821 unpinned vs 791 at `84939239831e` (39 added, 0 stale pins).

## Red checks

Pre-existing failures on Batch I-1a (`84939239831e`), verified unmodified in this diff:
- `tests/guard_pins.py` (3 of 663 failed: `56de38e4`, `df066a5f`, `bbcded8a`) and `tests/features_model.py:7888`: `custom_components/heatpump_optimizer/optimizer.py:5209` (`_tighten_buffer_caps` / `_refused_heat` line 1991) raises `IndexError: index 0 is out of bounds for axis 0 with size 0` when `result.dhw_power_schedule` is `[]` (its dataclass default). Identical lines in `84939239831e`. Zero failures before line 7888 in `tests/features_model.py`. Owned by Batch I-1a; not edited here to keep I-2 scoped to P10/P11/P12/P14.
- `tests/features_actuation.py:7098`: `AttributeError: module 'heatpump_optimizer.zone_groups' has no attribute 'ZoneActuationSlot'`. Identical line in `84939239831e` (`zone_groups.py` has no `ZoneActuationSlot` or `actuation_slot`). Zero failures before line 7098. Owned by Batch I-1a.
- `tests/features_surface.py:13310` (`R12-OUTSIDE-REPORT-LEARN-WHY`): `idle_coasting` -> `KeyError: 'drivers'`. Verified identical on archived `84939239831e` and `HEAD`. Zero failures before line 13310 (after `f84eb1e956`). Owned by Batch I-1a.
- `tools/audit/archscore/gate.py --base 84939239831e --head f84eb1e956a6aaa160cb5fff9ff288b461b79b5b`: timed out (`rc=124` at 240s), consistent with P10/P11/P12 fix reviews reporting `hub_solve_writes` hangs/OOMs on D2/F trees.
- `mutation`: 39 new unpinned sites over `84939239831e` (821 vs 791; cap/pinning handled by `mutation-autofix` once base merges). Note: `tests/mutation_survivors.json` still holds 3 `_wood_share_vec` keys renamed to `wood_share` by P11 (reported in P11 verdict N4 for post-merge re-keying).

- `R12-SIMPLIFY-P13` note from P12 verdict note 1: `_PLAIN_NAMES` and `_warn_waiting` remain owned by `R12-SIMPLIFY-P13`.
- Not completed within timeout on shared 4-vCPU host (zero `FAIL` lines printed before timeout):
  - `tests/harness_headers.py` (600s default command timeout inside `sysid_estimator_frontier.py`).
  - `tests/features_dhw.py` (240s timeout, 13 lines logged, 0 `FAIL`).
  - `tests/features_plan.py` (240s timeout, 33 lines logged, 0 `FAIL`).
  - `tests/dst_checks.py` (cut off by outer task timeout).
  - `tests/features_actuation.py` P12 section (bypassed line 7098 in a scratch copy only; reached `off_restore` stop/unload paths with 0 `FAIL` lines before 420s timeout).
- `body_push.sh` refused against `origin/main` (`5058e9d1086f`) solely on `governance / wave-script AGREEMENT UNMERGED` because Batch I-2 is intentionally stacked on `84939239831e` rather than merged with `5058e9d1086f` (which has not yet merged Batch I-1a).

## Forward-carry

none

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
