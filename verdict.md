Fix review: blocked d036fe5100e05b4aa099b8363e0c4679839b8335 budget-raise: merge 6d537d9aaa dropped frozen span "R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on" from tests/features_frozen_budgets.json (present in both parents e0222dce6b and 0a62438dcd, and merge-base 8eb4a0f4f760), triggering budget_raise_gate.py raises_between=1

bus-nonce: 29a9d2d2
Round: 9g (over 4; re-cut is owed per fix-review.md)
PR: #4952
Base: 8eb4a0f4f7608feb81ee015a876dcdebb7dad08f
Reviewed-Head: d036fe5100e05b4aa099b8363e0c4679839b8335
Prior-Verdict-Ref: probe/rev-4952-ad04af28 (f4c07fb250762703b5b09394260e68f88b897045)
GitHub-PR-Head: e9ca040d11c0584f64a8ab40ba4daf24e1828943

## Blocking finding

1. **budget-raise — `tests/features_frozen_budgets.json` dropped a frozen span id in merge `6d537d9aaa`.**
   - Line 243 `"R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on",` is present in:
     - `e0222dce6b` (`6d537d9aaa^1`, branch pre-merge),
     - `0a62438dcd` (`6d537d9aaa^2`, `origin/main` merged in),
     - `8eb4a0f4f760` (merge base), and
     - `5420958c86` (current `origin/main`).
   - It is **missing** in `6d537d9aaa` and `d036fe5100e05b4aa099b8363e0c4679839b8335`.
   - Commit `7c53716945` explicitly explains why it must stay: the section moved to `tests/features_surface.py:3276`, and removing the name from `tests/features_frozen_budgets.json` counts as a budget raise.
   - `tools/policy/budget_raise_gate.py` `raises_between("8eb4a0f4f7608feb81ee015a876dcdebb7dad08f", "d036fe5100e05b4aa099b8363e0c4679839b8335", ...)` returns `PATHS_CHECKED: 11 RAISES: 1` (`tests/features_frozen_budgets.json: spans: ... (a pinned value the gate cannot sign as routine)`), so required check `budget-raise-gate` refuses `d036fe5100` (`ev/budget_raise_check.txt`).
   - `dev/audit/harnesses/features_freeze.py --check` reports `HOLDS (0 refusal(s))` only because it verifies live span ids are a subset of `spans`.
   - Fix: restore `"R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on",` in `tests/features_frozen_budgets.json` while keeping `"lines": 105292` (matches `wc -l tests/features.py` = `105292`).

## Prior r9f blockers verified in delta `70ea1cfeb4` -> `d036fe5100`

1. **`custom_components/heatpump_optimizer/dhw_charges.py` `combi_shortfall_steps` — RESOLVED on all 3 runnable kernels (`Haswell`, `Sandybridge`, `Nehalem`).**
   - `e0222dce6b` changes the recenter loop from `range(2)` to `range(rounds * 3)` (12 for `_COMBI_EXCHANGE_ROUNDS=4`) with early exit when `np.allclose(nxt, space, atol=1e-4)` (`ev/cbs_kernels.txt`):
     - `Haswell`: `BIG sign=+1` `ok=True late=0.000000 obj=41.144972152583 cost=27.578206268592 breach=0.0` (2 recenter steps); `sign=-1` `ok=True obj=41.249675086038 cost=27.683140882724 breach=0.0` (8 recenter steps, down from `163.321391`).
     - `Sandybridge`: `BIG sign=+1` `ok=True late=0.000000 obj=41.063310631727 cost=27.494956872634 breach=0.0` (2 recenter steps); `sign=-1` `ok=True obj=41.249680681788 cost=27.683184284941 breach=0.0` (8 recenter steps, down from `163.300880`).
     - `Nehalem`: `BIG sign=+1` `ok=True late=0.000000 obj=41.169152412109 cost=27.609301850251 breach=0.0` (5 recenter steps, down from `130.150477`); `sign=-1` `ok=True obj=41.249712850875 cost=27.683182367499 breach=0.0` (8 recenter steps, down from `163.235928`).
     - All 8 `_cbs_tail` cells (`c` in `(21.2, 21.3, 21.5, 23.0)`, `sign` in `(1, -1)`) pass (`ok=True`, `late=0.000000`, `breach=0.0`) on `Haswell`, `Sandybridge`, and `Nehalem`.
     - `SkylakeX` exited `132` (`Illegal instruction`) on this non-AVX-512 host (`avx avx2 fma sse sse2 sse4_1 sse4_2 ssse3`); see `Note: skylakex-unrun`.
   - Mutation proof on `tests/features_plan.py:11389-11397` (`ev/checks_summary.txt`): baseline `[(8, 0.8), (3, 0.0)]` passes; mutating `range(rounds * 3)` -> `range(2)` yields `[(4, 0.4), (3, 0.0)]` (killed); mutating `if np.allclose(nxt, space, atol=1e-4):` -> `if False:` yields `[(8, 0.8), (8, 0.0)]` (killed).

2. **`tests/golden/claimed_drift.txt` — aligned to `SkylakeX`; `Haswell` differs on 2 fixtures.**
   - `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only 8eb4a0f4f7608feb81ee015a876dcdebb7dad08f`: `claims hygiene: 8eb4a0f4f7608feb81ee015a876dcdebb7dad08f ok` (`ev/env_drift_haswell_7.txt`).
   - All 7 scenarios (`away_setback`, `capacity_tariff`, `cool_rainy_summer`, `dhw_cold_tank`, `horizon_48h`, `mild_windy_rain`, `start_below_band`) are non-combi, so `e0222dce6b` does not affect them; the 6 listed names match `r9f`'s `SkylakeX` capture and CI `70ea1cfeb4` `fast (3.14, 4/4)` leaf counts.
   - Measured `Haswell` differential (`8eb4a0f4f760 -> d036fe5100`, `ev/env_drift_haswell_7.txt`): `away_setback` (215), `capacity_tariff` (37), `cool_rainy_summer` (2), `dhw_cold_tank` (2, unclaimed on `Haswell`), `horizon_48h` (127), `mild_windy_rain` (10), `start_below_band` (0, byte-identical, stale on `Haswell`).

3. **`dev/audit/rounds/round4/D9/h9_batch_cost_loop.py` — RESOLVED.**
   - `e0222dce6b` hooks `LS._evaluate_chunk` instead of `LS._evaluate` and gates `S["shared"] += len(lanes) - 1` on `S["in_min"] > 0` (`ev/h9_batch_cost_loop.txt`):
     - `H9_HORIZON=24`: `cost_terms_batch_calls_per_gradient=1`, `batch_rows_per_gradient=97`, `null_control_batched_calls_per_gradient_delta=0`.
     - `H9_HORIZON=12`: `cost_terms_batch_calls_per_gradient=1` (down from `1.61448`), `batch_rows_per_gradient=49`, `null_control_batched_calls_per_gradient_delta=0` (down from `0.010732`).

## Additional verification at `d036fe5100e05b4aa099b8363e0c4679839b8335`

- `origin/main` `8eb4a0f4f760` merge & `09343ad8b8`: `tests/features_actuation.py:8966` (`_af_coord`) adds `dhw_everyday_max_c=55.0`; no other `SimpleNamespace` stub under `tests/` sets `dhw_max_temp` without `dhw_everyday_max_c`. Merge with current `origin/main` (`5420958c86`) is clean (`git merge-tree --write-tree origin/main d036fe5100` -> `ad41427fb3c6e4bd75b0be7a16621d87d151302b`, exit 0). `dev/governance/roles/` diff since merge base is empty.
- `python3 -I tools/audit/archscore/gate.py --base 8eb4a0f4f7608feb81ee015a876dcdebb7dad08f --head d036fe5100e05b4aa099b8363e0c4679839b8335 --body /dev/null`: `PASS: dS +3.7071 IMPROVES, no gate metric rose` (`duplication_copies 3 -> 2 +3.7054`, `coord_footprint 2485 -> 2482 +0.0017`, `ARCH_RC=0`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (every metric `<=` budget).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (`tests/features.py` = `105292` lines == `frozen_budgets.lines`).
- `python3 tests/closure.py no-copies`: `CLOSURE_RC=0`.
- `node tools/policy/brief_lint.mjs`: `BRIEF_LINT_RC=0`.
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`: untouched vs `8eb4a0f4f760`.
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `0 refused`; `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries`.
- `git diff --stat 3653c2f0dffebb93927e023b38a163e68aea5d20 d036fe5100`: empty (merge commit `d036fe5100` matches `git merge-tree --write-tree 09343ad8b8 8eb4a0f4f760` byte-for-byte after `LEDGER-MERGE` resolved `tests/closures.json`).

## Notes

Note: skylakex-unrun: OpenBLAS SkylakeX exited 132 (Illegal instruction; host CPU flags avx avx2 fma sse sse2 sse4_1 sse4_2 ssse3, no avx512), so _cbs_big, _cbs_tail, and 7-scenario capture could not run on SkylakeX locally; confirm on AVX-512 CI fast. Carry: #4952 CI fast
Note: kernel-claims: claimed_drift.txt fixed name list matches SkylakeX (6 fixtures, omitting dhw_cold_tank) while on Haswell dhw_cold_tank moves 2 leaves (unclaimed) and start_below_band moves 0 leaves (stale); consider shape: claims for host-dependent fixture sets (#996). Carry: #4952 fixer
Note: head-drift: GitHub PR #4952 headRefOid is e9ca040d11c0584f64a8ab40ba4daf24e1828943 (tests / mutation red; budget-raise-gate green prior to 6d537d9aaa), behind reviewed handoff tip d036fe5100e05b4aa099b8363e0c4679839b8335. Carry: #4952 pusher
Note: mutation-pins: 4 parallel killed_by/ pin shards s1..s4 ran concurrently during this review, so mutation_table was not re-run locally. Carry: #4952 pin shards
Note: recenter-worst-case: combi_shortfall_steps has no cycle detector, so an oscillating 2-cycle short combi store executes all rounds + rounds * 3 = 16 solves per arm (unit edge-case verified; _cbs_big converged in 2-8 recenter steps across Haswell/Sandybridge/Nehalem). Carry: dev/programme/rosters/wave-r12-groups.json
Note: carry-audit: no review packet accompanied this cloud dispatch, so carry_audit.py check was not run. Carry: orchestrator
Note: queue-status: dispatch/agy-cloud-queue status JSON left for the dispatcher; only refs/heads/probe/rev-4952-r9g-29a9d2d2 is pushed. Carry: dispatcher

RESULT pr=4952
RESULT head=d036fe5100e05b4aa099b8363e0c4679839b8335
RESULT base=8eb4a0f4f7608feb81ee015a876dcdebb7dad08f
RESULT verdict=blocked
RESULT block_class=budget-raise
RESULT budget_raise_count=1
RESULT frozen_span_dropped=R11-OWNER-FROST-HOLD
RESULT cbs_big_haswell_pos_breach=0.0
RESULT cbs_big_haswell_neg_breach=0.0
RESULT cbs_big_sandybridge_pos_breach=0.0
RESULT cbs_big_sandybridge_neg_breach=0.0
RESULT cbs_big_nehalem_pos_breach=0.0
RESULT cbs_big_nehalem_neg_breach=0.0
RESULT cbs_skylakex_exit=132
RESULT h9_horizon24_calls_per_grad=1
RESULT h9_horizon24_rows_per_grad=97
RESULT h9_horizon12_calls_per_grad=1
RESULT h9_horizon12_rows_per_grad=49
RESULT h9_horizon12_null_delta=0
RESULT env_drift_claims_only_rc=0
RESULT archscore_ds=3.7071
RESULT archscore_gate_rc=0
RESULT structure_rc=0
RESULT features_freeze_rc=0
RESULT closure_no_copies_rc=0
RESULT brief_lint_rc=0
RESULT ref_privacy_rc=0
RESULT tmp_paths_rc=0
