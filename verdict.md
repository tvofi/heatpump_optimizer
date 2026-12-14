Fix review: merge ef53418383e2cb5fa276bb39bf89c919a0dc11ab

bus-nonce: a1be623ba8280d97905d96ea0d4cba2f

Round 4: delta fix-review of PR #4273 (`fix/r11-outside-hybrid-source-p3b`, `R11-OUTSIDE-HYBRID-SOURCE-P3B`) at `ef53418383e2cb5fa276bb39bf89c919a0dc11ab` over previously approved merge head `ba3bdb83d9a54e3dfc1ac367a6bfe29fc89d0b5b`.

## Scope & Delta Verification

The delta since `ba3bdb83d9a54e3dfc1ac367a6bfe29fc89d0b5b` consists solely of four `origin/main` merges:
- `86c269ea57`: merges `origin/main` `448d4ad113`; `LEDGER-MERGE` auto-resolved `tests/structure_budgets.json`.
- `8ceb00e4db`: `ci: merge main` (`4ab5055252`); `LEDGER-MERGE` auto-resolved `tests/structure_budgets.json`.
- `365a3cbdab`: `ci: merge main` (`cd24b20638`); `LEDGER-MERGE` auto-resolved `tests/structure_budgets.json`.
- `ef53418383`: merges `origin/main` `94b29e2557` (`v10.4.6` stamp); conflicted only in `tests/golden/claimed_drift.txt` (`MERGE-CLAIM: refused`), resolved by keeping this branch's `config_flow` claim verbatim under `# v10.4.6` (`# claims-for: 10.4.6`) and dropping main's stamped `#4183` `start_below_band` claim.

Comparing the three-dot diff against `origin/main` at `ba3bdb83d9a54e3dfc1ac367a6bfe29fc89d0b5b` vs `ef53418383e2cb5fa276bb39bf89c919a0dc11ab` (`ev/diff_delta_summary.txt`) shows zero PR-owned production (`custom_components/`), test (`tests/*.py`, `tests/golden/config_flow.json`), or documentation (`docs/`) changes — only context/line-offset shifts from `origin/main`, the `tests/golden/claimed_drift.txt` stamp sync, and the `tests/structure_budgets.json` base/`recorded_at` sync with unchanged deltas (`class_excess_loc` +10, `module_excess_loc` +56, `max_class_loc` -9). Because there is no production delta, the review does not widen (`fix-review.md` step 12). `review_carry.py` reports `FRESH-REVIEW` solely because `ef53418383` hand-resolved `tests/golden/claimed_drift.txt`.

## Findings

- None new. Carry: dismissed: delta contains only `origin/main` merges (`v10.4.6` / `94b29e2557`), `tests/golden/claimed_drift.txt` stamp sync, and `tests/structure_budgets.json` ledger sync with zero PR-owned production/test code regressions; prior Round 3 note on `tests / fast (3.14, 3/4)` (`T3`) and `tests / replay` resolved green at `ef53418383e2cb5fa276bb39bf89c919a0dc11ab`.

## Evidence

- Head measured: `ef53418383e2cb5fa276bb39bf89c919a0dc11ab` (`ev/HEAD.txt`), matching live PR #4273 head by `gh pr view`. Merge base is `94b29e25578a916950e934e108498efac0b157bb`.
- Clean merge with current `origin/main` (`f1c05f911444d9e4cd5a466d23ede937b2b6baa2`): `git merge-tree --write-tree origin/main HEAD` exits 0 (`ev/merge_tree.txt`).
- Role contract current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- `VERSION` (`10.4.6`), `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched in the three-dot diff.
- Claims & goldens: `claims-for: 10.4.6` matches `VERSION`; `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only` prints `claims hygiene: origin/main ok` (`ev/env_drift_claims.txt`); `PYTHONPATH=tests/hastub python3 tests/golden.py --only config_flow` prints `ALL 1 GOLDEN SCENARIOS UNCHANGED` (`ev/golden_cf.txt`). Re-derived `tests/golden/config_flow.json` `find_setting` option counts vs `94b29e2557`: plain `216 -> 217` (added `building/hybrid_source_enabled`), seeded `245 -> 253` (added all eight `building/hybrid_source_*` fields), removed `[]`.
- Structure ratchet: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED` (`class_excess_loc 16765 <= 16765`, +10 vs base `16755`; `module_excess_loc 21648 <= 21648`, +56 vs base `21592`; `max_class_loc 7512 <= 7512`, -9 vs base `7521`; `recorded_at e5dc86418049`; `ev/structure.txt`).
- Carry audit: `python3 -I tools/audit/carry_audit.py check` exits 0 with `CARRY-AUDIT: 9 finding item(s): 9 routed, 0 unrouted, 0 bad destination(s)` (`ev/carry_audit.txt`).
- Reviews & CI at `ef53418383e2cb5fa276bb39bf89c919a0dc11ab`:
  - `@tvofi` approving review `6324546275` (`PRR_kwDOT-9fds8AAAABePjq4w`, `2026-12-14T04:04:23Z`) under mandate `#6893738184` is posted at `ef53418383e2cb5fa276bb39bf89c919a0dc11ab`.
  - `python3 tools/audit/seat/merge_train.py classify ef53418383e2cb5fa276bb39bf89c919a0dc11ab --pr 4273 --stage review` prints `GREEN ef53418383e2cb5fa276bb39bf89c919a0dc11ab pending: none red: none stage: review ready cause: none reds: none` (`ev/classify.txt`, rc 0).
  - `gate`, `pr-contract / pr-contract`, `budget-raise-gate / budget-raise-gate` (`151416929121`, `151413961732`), `arch-score / arch-score`, `codeql`, `hassfest`, `validate`, `governance/*`, and all `tests/*` checks (`fast (3.14, 1/4..4/4)`, `mutation`, `briefs`, `closure-scope`, `closures`, `coverage`, `coverage-ratchet`, `arch-instrument`, `browser`, `typing`, `replay`, `graders-head-copy`, `lane-proofs`, `nightly-ha`, `nightly-status`) are `SUCCESS` (`ev/check_runs_summary.txt`). The earlier pre-review `pull_request` `budget-raise-gate` run `151416954027` (`03:55:07Z`) was superseded after review `6324546275` (`04:04:23Z`).
