# Audit Round 13 — D3-s4-twin (partial-2027-01-02T16:15Z)

- Baseline SHA: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Scope: `D3-s4` (45 production modules, steps `D3.M2`, `D3.M3`, `D3.M4`)
- Universe: **2951** sites; **examined: 2693**; remaining: **258**
- Breakdown: `{'killed': 2657, 'needs_subprocess': 33, 'slow_only': 1, 'survived': 20, 'partial_survived': 74, 'kb_survived': 7, 'timeout_only': 68, 'p2_script_survived': 69, 'not_hit': 2, 'bytecode_identical': 13, 'timeout_forward': 2, 'null_failed': 2, 'prior_survivor': 3}`
- `tests/typing_ruler.py` (without `HPO_TYPING_PYTHON`, default PR gate mode): **85/85** sites survived (`rc=0`, `fails=0`).
- `env_drift.py --all` baseline cache warmed for `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` (`1,908,446` bytes, `460.35s`).

## Preserved Findings (`D3-s4-71`..`D3-s4-74`)

- **D3-s4-71** (`medium`, `D3.M4`, `I1`): setup_check.py:172 CLAMP_DROP (x[(0):i]) is non-equivalent, falsely triaged equivalent, and survives 3 fast scripts
- **D3-s4-72** (`medium`, `D3.M4`, `I1`): valve_store.py:789 CLAMP_DROP () / (dt)) in two-tank wood _stores_backing survives tests/guard_pins.py
- **D3-s4-73** (`medium`, `D3.M4`, `I1`): runs.py:282 CLAMP_DROP (zero-price OUT_OF_BAND floor) survives tests/guard_pins.py and all 57 golden fixtures
- **D3-s4-74** (`medium`, `D3.M2`, `I1`): Two valve_store.py CLAMP_DROP entries triaged 'equivalent' are non-equivalent and actively killed by the suite

## New Candidate Survivors Under Investigation

- `s4_2843` (`custom_components/heatpump_optimizer/wood_fuel.py:57` `CLAMP_DROP`, `return min(1.0, (0.0) / span)`): survived `tests/wood_advisor.py` (27/28 killed) due to multi-anchor collision with `s4_2842` (`return (1.0)`). Needs closure check against `tests/features_dhw.py:863` / `tests/features.py` + `env_drift.py --all`.

## Harnesses

- `dev/audit/rounds/round13/D3/s4-twin/d3_s4_ledger_audit.py`
- `dev/audit/rounds/round13/D3/s4-twin/d3_s4_setup_check_moves.py`
- `dev/audit/rounds/round13/D3/s4-twin/d3_s4_valve_store_wood_dt.py`
- `dev/audit/rounds/round13/D3/s4-twin/d3_s4_runs_zero_price.py`
- `dev/audit/rounds/round13/D3/s4-twin/d3_s4_false_equiv_triage.py`
- `dev/audit/rounds/round13/D3/s4-twin/d3_s4_fork_verify.py`
- `dev/audit/rounds/round13/D3/s4-twin/d3_s4_fork_custom.py`
- `dev/audit/rounds/round13/D3/s4-twin/d3_s4_subprocess_verify.py`
- `dev/audit/rounds/round13/D3/s4-twin/d3_s4_fork_const.py`
