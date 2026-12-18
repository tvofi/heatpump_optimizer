Fix review: merge 3a69c3e105c6337b1c3f354aad7591992b1877b6

bus-nonce: feb7d4cf35bf3647f04914a163794d9a

Round: 2 (delta review of `git diff fbc3452a6167e928f2cf585b6e996ff7c31d3320 3a69c3e105c6337b1c3f354aad7591992b1877b6`, owner 2026-11-09). The merge commit 3a69c3e1 merges fb7d5ab7, five branch commits on fbc3452a. It brings in nothing from main.

## Findings

- Value mutant `M_guard_empty` (`if partload_at is None: return []` in `heat_price.space_heat_cops`) survives `tests/features_model.py` (`ev/mut_M_guard_empty.txt`). The branch has no production caller that reaches it: both callers pass `partload_factor` (`hybrid_source.py:501`, `coordinator.py:4935`), and only the `_plan_metrics` tests pass `None`. `GUARD_OFF` on that guard is killed and pinned honestly, and it fails with a TypeError. Carry: dismissed: the branch is unreachable from production, and the pinned GUARD_OFF kill is honest

## Evidence

- Prior block resolved. The `D12 P5 DHW axis` check (tests/features_model.py) runs derate 0 and 0.2 against hot water off, and against 3 kW of hot water on a space-on step and on a space-off step. It pins the chart and the sensor by value. The fix derates space heat at `power_schedule` alone. I checked that this matches the simulation: `simulate_trajectory_with_dhw` passes `electrical_power=space_power_schedule[i]` to `simulate_step`, whose pump heat is `cop * heat_per_cop_kw(params, electrical_power)` (thermal_model.py ~4766, ~3702).
- Prior finding M4 resolved. I squared the factor and the DHW axis check fails: step 0 reads 0.204 where 0.173 is pinned (`ev/mut_M4_square.txt`).
- My mutants at the head (`ev/mut_driver.py`, `tests/features_model.py`):
  - `M_revert_total_draw`, the fbc3452a `plan_partload` version: `1 of 233 FAILED`, rows 0.563/0.131 against 0.477/0.118.
  - `M4_square`: FAILED.
  - `M_bare`: `3 of 233 FAILED`.
  - `M_dhw_added`: FAILED.
  - `M_guard_empty`: survives (see Findings).
- Null control: the derate-0 rows read the bare price `[0.147, 0.468, 0.118, 0.653]`, with and without hot water, and both rows are inside the check.
- Head: `features_model.py` reads `ALL 233 ... PASSED` (`ev/features_model_head.txt`). `plan_view.py` reads OK, and it kills the re-anchored RETURN_DEL pin.
- Kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` reports `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_features_model.txt`).
- Round-note probe: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- `merge_train.py classify 3a69c3e1… --pr 4330` printed `GREEN 3a69c3e105c6337b1c3f354aad7591992b1877b6 pending: none red: none` (`ev/classify.txt`). Cloud CI `ciproxy/4330-3a69c3e1` RESULT.md reads `VERDICT: PASS` at this head (`ev/ciproxy_RESULT.md`). The body names the `tests / briefs` red at 7f2fb81f, which is not in owed-reds, and answers it anyway.
- `git merge-tree --write-tree origin/main <head>` exits 0 with no conflict. VERSION, the manifest, RELEASE_NOTES.md and both claim files are untouched three-dot (`ev/version-untouched.txt` is empty). The delta touches no golden.
- Ledger moves (step 14): the RETURN_DEL rename re-anchors to the replaced line, and the GUARD_OFF pin covers the new guard. Both moves are earned by the code change.
- Carry: carry-4001.json's corrected second entry states its control and grep re-establishment as a precondition. `brief_lint.mjs` reads `TOTAL: 0 error(s)`. `carry_audit.py check --body` reads `4 routed, 0 unrouted, 0 bad destination(s)`.
- The body's sensor behaviour change (from the total draw to the space draw, at derate > 0 with hot water) is disclosed, and it is consistent with the simulation.
- Live head re-read before posting: equal to the verdicted head.
