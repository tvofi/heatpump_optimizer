Round 12 tools, records, and schema-move batch 2 onto `origin/main` (`aa618b5ad146`), repairing PR `#4945` (`fix/r12-batch-tools-2` @ `052c4f73a836`) after `#4944` (`60032bc8ebd4`) and `#4946` (`aa618b5ad146`):
- Merged `origin/main` (`60032bc8ebd4` then `aa618b5ad146`), retaining `tools/replay/release_speed.py` in `tests/closures.json` (`tests/class_ratchet.py`, `tests/entities.py`) alongside `origin/main` entries (`tools/ci/selftest_closures.json`).
- Fixed `tests/features_model.py:12176`: changed `from heatpump_optimizer.accuracy import LEAD_BUCKETS as _LB_LEADS` to `from heatpump_optimizer.const import LEAD_BUCKETS as _LB_LEADS` (zero remaining `accuracy` imports of `LEAD_BUCKETS` across `custom_components/`, `tests/`, `tools/`).
- Fixed `tools/audit/classes/n_silent_zero.py` (`str(path)` -> `_rel(path)` at lines 109, 159, 163) so worktree paths containing `tools` or `custom_components` do not misclassify `coordinator.py` and raise `StopIteration` on `N-silent-zero`.

Included members (originally joined onto `d8f38327b872`):

| item | reviewed sha | merged by | its body | its verdict |
|---|---|---|---|---|
| r12-owner-bug-cause | `202f187b323526914196ce4e3b62a8c036929e1b` | `ca87b058d0b2` | handoff-body/r12-owner-bug-cause at 8f65962e3a3d | `probe/pre-owner-bug-cause-202f187b-local` at `f2529f4632e3` |
| r12-owner-release-speed | `30d0087e96687ff166195f9469247dd4269b5ce1` | `f2c3276b30c3` | handoff-body/r12-owner-release-speed at dff5c708f42b | `probe/pre-owner-release-speed-30d0087e-local` at `75cd24f72165` |
| rca-r12-combi-plan-faults | `c9110dfb3e4e57b07e761cea6abf70a6e0c7d8e2` | `c56d30d3f09a` | not found | `probe/pre-rca-combi-plan-faults-c9110dfb-local` at `b98cef7510df` |
| r12-move-m7-store-schema | `c8b3cb4a9fdd0a003dc1cb71701b70428279814a` | `21c6d55bef9a` | handoff-body/r12-move-m7-store-schema at 00ee71f0e69e | `probe/pre-move-m7-store-schema-c8b3cb4a-local` at `46d8493ca8c1` |

`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, and `tests/golden/card_claimed_drift.txt` are byte-identical to `origin/main`.

## Head

`c928183fd6f4dd10d4ea20c2aa93834aa4acda33`

## Mutation proof

Each merged code/instrument member carries its own reviewed mutation proof at the verdicted SHA listed above; repair checks at `c928183fd6f4dd10d4ea20c2aa93834aa4acda33` (and `3cd64ccc53ff` prior to the `n_silent_zero.py` path-filter fix):
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 740 FEATURE CHECKS (MODEL SEAM) PASSED` (replaces failing `from heatpump_optimizer.accuracy import LEAD_BUCKETS`, which raised `ImportError` on `052c4f73a836` after M7 moved `LEAD_BUCKETS` to `const.py`).
- `PYTHONPATH=tests/hastub python3 tools/audit/classes/n_silent_zero.py` and `--controls`: `RESULT seams=52 A=1 B=1 C1=2 C2=22 D2=25 D3=1` and `RESULT controls_classes=1 failed=0` (with `str(path)` reverted to `str(path)` in a checkout whose path contains `tools`, `n_silent_zero.py` crashes with `StopIteration` at line 167).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (115 counting rules hold; `module_excess_loc 19719 <= 19719`, no metric raised vs `origin/main`).
- `python3 tests/mutation_table.py --base origin/main --max 0`: `MUTATION TABLE PASSED (empty pool)` (262 unpinned sites at base `aa618b5ad146`).
- `python3 tests/closure.py selftest`: passed (exit 0); `python3 tests/entities.py`: passed (exit 0).
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` (`FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes`).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against aa618b5ad146`.
- `python3 -I tools/audit/seat/ref_privacy.py --check`: exit 0 (`38 file(s) with a push site, 14 guarded, 3134 line(s) added since aa618b5ad146 judged, 0 refused`).

## Null control

`052c4f73a836` (`origin/fix/r12-batch-tools-2`) conflicts with `origin/main` (`aa618b5ad146`) and fails `tests/features_model.py` with `ImportError: cannot import name 'LEAD_BUCKETS' from 'heatpump_optimizer.accuracy'`. `origin/main` (`aa618b5ad146`) lacks `bug-causes.json`, `release_speed.py`, the 2026-12-26 D2 ruling, `R12-combi-plan-faults.md`, and `store_schema.py`.

## Figures

`none`

## Red checks

`tests / closures`: failed on `cdaeb4177763` because `tools/replay/release_speed.py` was not yet in `tests/closures.json`; repaired by `052c4f73a836` (`closures-autofix`) and retained across the `origin/main` merge. The cheaper detector is `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` (or `python3 tests/entities.py`), offline; the standing cost is one static read over the diff and `tests/closures.json`.

`tests / fast (3.14, 4/4)`: failed on `cdaeb4177763` and `052c4f73a836` because `tests/features_model.py:11967` imported `LEAD_BUCKETS` from `heatpump_optimizer.accuracy` after M7 moved `LEAD_BUCKETS` to `heatpump_optimizer.const`; repaired in `d6d791e3506`. The cheaper detector is `PYTHONPATH=tests/hastub python3 tests/features_model.py`; the standing cost is one single-script model-seam run (~1 min in CI).

`tests / replay`: failed on `cdaeb4177763` and `052c4f73a836` on `install-away.json` (`cpu_ratio 1096 > 1065`, `loop_cpu_ratio 0.3347 > 0.2503`) and `synthetic-dhw-only.json` (`loop_cpu_ratio 0.2439 > 0.1838`) `cycle_cost` budgets under runner variance. No cheaper offline detector predicts Linux runner `cycle_cost` timing accurately across host CPUs (standing cost: ~30 s per fixture for `PYTHONPATH=tests/hastub python3 tests/replay.py --fixture <path>`).

`tests / nightly-status`: failed on an ancestry commit of `fix/r12-batch-tools-2`; no cheaper local detector exists because the status gate inspects GitHub Actions workflow runs over the API (standing cost: one GitHub API query).

## Forward-carry

`none`

## Friction

`none`

## Approval

`@tvofi` approved the policy edit in `dev/governance/dimensions/D15.md` (`store.DOMAINS` -> `store_schema.DOMAINS`) on 2026-12-26 under standing mandate `7995383668` (scope `all`, valid to `2027-01-15T06:14Z`).

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
