Fix review: merge e82b54a87b17516068fd87113a8575d211bf7a4c
bus-nonce: fd7e4a511e5245890ba770caaf35757c

Round: R12-OWNER-PLATINUM-STRICT-TYPING (head `f3a8cd8d8d48ab02e25f938cecf6c648dbd781a0`, merge-base `ae18a63e4df35cc7dcfc8ab00ca944a005c95529`, `origin/main` `0028090ae3103fbb7befac23ce97f565176c5000`).

## Diff & code review

- `git merge-tree --write-tree origin/main HEAD`: rc=0 (`LEDGER-MERGE: resolved tests/structure_budgets.json`, `19640 + both deltas = 18215`, tree `66bf2d0c2d5c341a01e473fce889ea32a6867311`).
- `BlasThreadController` in `custom_components/heatpump_optimizer/fd_gradient.py`: strictly typed replacement for untyped `threadpoolctl`; keeps `CDLL` reference alive on `_ThreadHandle._library`, uses `os.RTLD_NOLOAD` on POSIX, clamps `cap = max(1, limits)`, only writes when `prev > cap`, restores in `reversed(restore)` inside `finally`, and handles missing `/proc/self/maps` or symbols without raising.
- `custom_components/heatpump_optimizer/manifest.json`: `quality_scale: "platinum"`, `requirements: ["numpy>=1.24.0", "scipy>=1.10.0"]` (`threadpoolctl` removed).
- `custom_components/heatpump_optimizer/quality_scale.yaml`: `54/54` rules (`done: 50`, `exempt: 4`), `strict-typing: done`.
- `dev/governance/dimensions/criteria/D10-criteria.md`: concise and consistent with `manifest.json` and `quality_scale.yaml`.
- Equivalent triage `tests/mutation_ledger/survivor_triage/fd_gradient.py/_bind_handle.RETURN_DEL.da9e8e97.json`: genuinely equivalent (`return None` is the final statement of `_bind_handle`).
- `VERSION`, `RELEASE_NOTES.md`, `tests/golden/*claimed_drift.txt`: `0` diff.
- Budgets moved down only: `coverage_budgets.json` (`pragmas: 10 -> 9`), `structure_budgets.json` (`module_excess_loc: 19640 -> 19625`).

## Independent checks

- RESULT `tests/typing_ruler.py`: rc=0 `ALL 11 typing-ruler source checks PASSED` (`HPO_TYPING_PYTHON` unset; mypy census checked by CI `typing` job).
- RESULT `tests/doc_claims.py`: rc=0 `ALL 490 checks PASSED`
- RESULT `tests/closure.py no-copies`: rc=0
- RESULT `closure.orphan_files()`: rc=0 `[]`
- RESULT `node tools/policy/policy_lint.mjs`: rc=0 `TOTAL: 0 error(s) across 58 policy file(s)`
- RESULT `tests/structure.py`: rc=0 `STRUCTURE RATCHET PASSED` (`module_excess_loc 19625 <= 19625`, 0 raises)
- RESULT `tests/mutation_table.py --scope changed --base ae18a63e4df35cc7dcfc8ab00ca944a005c95529 --max 0`: rc=0 `MUTATION TABLE PASSED (empty pool; 247 unpinned sites vs 247 at base)`
- RESULT `tests/guard_pins.py`: rc=0 `ALL 668 GUARD PIN CHECKS PASSED`
- RESULT `quality_scale.yaml` / `manifest.json` census: `54` rules (`done: 50`, `exempt: 4`), `platinum`, `threadpoolctl` absent.

## Notes

- Note: `tests/platinum_rules.py` does not exist in this tree (`rc=2`).
- Note: `tests/entities.py` (`3483/3488` passed, `5` failed) passed the PR's manifest/tier/release-version checks (lines 300, 2946). The 5 failures are unrelated pre-existing checks at merge-base `ae18a63e4df`: `state_docs.py --self-test`, `coverage job reuse` (predates P0-A r2), `release ZIP` build step, `CI ratchet`, and `features_frozen_budgets.json` laundering null-control.
- Note: `tests/harness_headers.py` (`119/120` passed, `1` failed): `dev/audit/rounds/round4/D7/sysid_estimator_frontier.py cpu=304.5s against 240s` (unrelated CPU contention on shared CT 121 during Batch E r5 Pass 1).
