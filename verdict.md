Fix review: blocked f8c4c917019b59ba9ae372ef07d4f52b76a9f3bf merge-conflict: r4 delta clean (0 stale pins, 198 sites disposed), but origin/main 8eb4a0f4f760 still conflicts in tests/features.py and tests/features_frozen_budgets.json
bus-nonce: 7dd3fe40

Round: 4 (delta adversarial fix-review of `origin/handoff/r12-pr4951-r4-on-4970r9` at `f8c4c917019b59ba9ae372ef07d4f52b76a9f3bf`, delta `34912ffebbe6f72f180a0c756a88a5ed23b74fe6..f8c4c917019b59ba9ae372ef07d4f52b76a9f3bf`, against prior block `origin/probe/rev-4951-596a0e76` at `34912ffebbe6f72f180a0c756a88a5ed23b74fe6`). From round 4 onward, a re-cut is owed per `dev/governance/roles/fix-review.md`.

## Scope & delta

- Remote heads read live:
  - `refs/heads/handoff/r12-pr4951-r4-on-4970r9`: `f8c4c917019b59ba9ae372ef07d4f52b76a9f3bf`
  - `refs/heads/main`: `8eb4a0f4f7608feb81ee015a876dcdebb7dad08f` (moved from `5316ce35843dce194572cc44c6ccf5796ab4b40a` during review)
  - Merge base: `4b559714ef6ed1d2aa1876036241ed89a947bfb3`
- Governance role diff (`dev/governance/roles/` vs `origin/main`): `fix-review.md` added step 18 (`Simplicity/matrix`), no production edits in this delta to trigger it.
- Delta (`34912ffebb..f8c4c91701`):
  - `12a185b36064`: merges `origin/handoff/r12-pr4970-r9` (`e760bbdd5d85`). All 197 ledger files from `e760bbdd5d` match `12a185b360` identically; `tests/features_dhw.py` diff matches `bd8a6dacd5..e760bbdd5d` (line offsets only); `tank_memory.py` is byte-identical between `e760bbdd5d` and `f8c4c91701`.
  - `f8c4c917019b`: adds `limited=False`/`limited=True` to `_r12_own`/`_r12_shared` in `tests/features_dhw.py:2147-2148`, and replaces stale `ThermalParameters.dhw_cycle_temp.{CLAMP_DROP,RETURN_DEL}.695a2dd2.json` with `86bcaeda.json` (`tests/guard_pins.py`, `rc=1 failed=18`).
- Zero `custom_components/` changes in `34912ffebb..f8c4c91701`; no review widening owed (`fix-review.md` step 12).
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md`: untouched against `4b559714ef6e`.
- `tests/golden/`, `tests/*budgets*.json`, `tests/closures.json`: untouched in the r4 delta.
- `ref_privacy.py guard --ref refs/heads/handoff/r12-pr4951-r4-on-4970r9 --commits f8c4c917019b59ba9ae372ef07d4f52b76a9f3bf --over 34912ffebbe6f72f180a0c756a88a5ed23b74fe6`: `rc=0`.
- Evidence: `ev/delta_audit.txt`, `ev/mutation_preflight.txt`, `ev/targeted_probes.txt`, `ev/pr4951_live_checks.txt`.

## Delta verification (clean)

1. Mutation ledger preflight (`ev/mutation_preflight.txt`):
   - `cap_problems=0`, `triage_routing_problems=0`, `ledger_form_layout_problems=0`, `completeness_problems=0`, `stale_pins_closure=0`.
   - `total_sites=12456`, `dispositions=11263` (`11067 + 196` added ledger files; `legionella.py:LegionellaGuard._adopt CMP_BOUND d3218cdd` and `tank_memory.py:TankMemory.async_note CMP_BOUND 2c902512` each cover 2 live sites, so `198` sites disposed), `unpinned=805` (down from `1003` in r3), `added_unpinned_sites=564`, `added_unpinned_keys=531` (down from `727` in r3).
   - `695a2dd2` and `417f1ed9`: `live=0`, `ledger=0`.
   - `86bcaeda` (`thermal_model.py:1003`, 3-arg `max(...)`): `live=2`, both pinned.
   - `8a69276e` (`dhw_charges.py:661`, `shows_a_cycle`): `live=2`, both pinned (`CMP_BOUND` re-recorded from `tests/features_inputs.py` `rc=-9` to `tests/features_dhw.py` `rc=1 failed=6`).
   - `7431f72e` (`mixing_valve.py:79`): `live=2`, both pinned.
   - `10e8abd9` (`dhw_charges.py:206`, `hold_steps RETURN_DEL`, `store.limited`): `live=1`, still unpinned.
   - All 195 added/modified `killed_by` pins in `34912ffebb..f8c4c91701` record `rc=1` behavioral kills (`tests/features_dhw.py`: 187, `tests/guard_pins.py`: 6, `tests/features_inputs.py`: 1, `tests/features_actuation.py`: 1), 0 SIGKILL (`rc=-*`), 0 `tests/structure.py`.
   - Both added `tank_memory.py` `survivor_triage` entries (`@module.GUARD_OFF.e1433e05`, `open_loop_plan_value.CMP_BOUND.78b040fc`) carry verbatim from `e760bbdd5d` on unchanged `tank_memory.py`.
   - `tools/pr/ci_predict.py --base origin/main --only mutation`: `531` added unpinned keys (warning), `no closures, fast, governance or instrument red predicted against 4b559714ef6e`.
2. Direct targeted probes (`ev/targeted_probes.txt`):
   - `py_compile tests/features_dhw.py`: OK.
   - `tests/closure.py no-copies`: `rc=0`.
   - `tests/env_drift.py --claims-only`: `rc=0` (`claims hygiene: origin/main ok`).
   - `shows_a_cycle`: 6/6 `_r12_table` cases pass with `limited=False`/`limited=True`; `SimpleNamespace(combi=True, limited=False)` yields `hold_steps=0` and `shows_a_cycle=True`; `run > wanted` mutant fails 2/6 rows on `_r12_table`.
   - `dhw_cycle_temp`: baseline `(58.0, 62.0, None)`; `CLAMP_DROP` drops `58.0 -> 55.0`; `RETURN_DEL` returns `None`.

## Blocking finding (carried open from r2 and r3)

1. Content merge conflict against `origin/main` (`8eb4a0f4f7608feb81ee015a876dcdebb7dad08f`, `fix-review.md` steps 12 and 13):
   - `git merge-tree --write-tree origin/main HEAD` exits `1` (tree `dd67d86583bf3f3fe480b374d668b2f12d797c99`) with content conflicts outside the two claim files:
     - `tests/features.py` (lines 93096-93102 in `git merge-file -p`: `_ds_uses` allowlist; `origin/main` added `"forget_closed"`, `"heating_level_kw"`, `"run_open"` from `#4972`).
     - `tests/features_frozen_budgets.json` (`"lines": 105459` on `HEAD` vs `105357` on `origin/main`; merge-base `105525`).
   - `tests/structure_budgets.json` (`module_excess_loc: 19661 + both deltas = 19482`) and `tests/closures.json` auto-resolved via `LEDGER-MERGE`.
   - No `MERGE-CLAIM` conflict marker on `tests/golden/claimed_drift.txt` or `tests/golden/card_claimed_drift.txt`.
   - Fix: merge `origin/main`, resolve both conflicts (keep both sides' `_ds_uses` allowlist symbols in `tests/features.py`, re-measure `tests/features_frozen_budgets.json`), and re-run `tests/structure.py` after `LEDGER-MERGE`.
   - Evidence: `ev/merge_tree_origin_main.txt`.

## RESULT lines

RESULT mutation_completeness problems=0 stale_pins_closure=0 cap_problems=0 triage_routing_problems=0 ledger_form_layout_problems=0
RESULT mutation_counts total_sites=12456 dispositions=11263 unpinned=805 base_unpinned=247 added_unpinned_sites=564 added_unpinned_keys=531 max_unpinned_sites=779
RESULT ci_predict_mutation added_unpinned_lines=531
RESULT closure_no_copies rc=0
RESULT env_drift_claims rc=0
RESULT ref_privacy_delta rc=0
RESULT merge_tree_origin_main rc=1 conflicts=tests/features.py,tests/features_frozen_budgets.json

## Notes

Note: round-recut: Round 4 reaches the re-cut threshold in `dev/governance/roles/fix-review.md`; re-cut is owed once the `origin/main` conflict is resolved. Carry: r12-pr4951-r5
Note: mutation-ratchet: unchanged class from r3 (`ratchet_refusal=1`, `total_cap_refusal`: `805 unpinned site(s) against max_unpinned_sites=779: pin or triage the excess`; `ratchet_base=4b559714ef6ed1d2aa1876036241ed89a947bfb3`). `dhw_charges.py:hold_steps RETURN_DEL 10e8abd9` (line 206, `store.limited`) remains unpinned, and `ci_predict --only mutation` reports `531` added unpinned keys (down from `727`). Carry: r12-pr4951-r5
Note: live-pr-state: PR #4951 remains at `ee96147bce31b056db207a4873fe42bd49046d72` (`CONFLICTING`/`DIRTY`, `gate` `FAILURE`/`CANCELLED`, other non-success checks `CANCELLED`); live CI must run and pass at the resolved head under C8. Carry: r12-pr4951-r5
Note: prior-notes: `coordinator.py:4490-4491` comment reflow, `dhw_charges.py:204` docstring drift (`"a combi store's"` vs `store.limited` at line 206), `emitter_evidence.py:293` unbounded load, and `mixing_valve.py:77` docstring drift were untouched in the r4 delta. Carry: dismissed: prior non-blocking notes carried from r2/r3
Note: scope-limits: full `tests/features_dhw.py`, `tests/guard_pins.py`, `tests/structure.py`, and `mutant_run.py --copy-tree` timed out/cancelled under concurrent host load (`replay.py`/`stress.py` saturating all 4 cores); `tests/typing_ruler.py --mypy` refused because pinned `mypy 2.4.1`, `homeassistant-stubs 2026.9.3`, and `scipy-stubs` are absent in this environment. Fast direct probes (`ev/targeted_probes.txt`) and full source-only mutation preflight (`ev/mutation_preflight.txt`) ran instead; `tests/features_dhw.py` full run and `GATE_SCOPE=auto tests/run.sh` remain to be verified by CI at the resolved head. Carry: r12-pr4951-r5
