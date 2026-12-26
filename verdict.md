Fix review: merge c8b3cb4a9fdd0a003dc1cb71701b70428279814a
pending-ci: gate

Round 2 (delta review) of `refs/heads/handoff/r12-move-m7-store-schema` (body `BODY.md` on `refs/heads/handoff-body/r12-move-m7-store-schema` at `00ee71f0e6`). Prior verdict: `verdict.md` on `refs/heads/probe/pre-move-m7-store-schema-c8a16288-local` (`f20fb43228`), head `c8a1628830c2c28df3cc8ffdd92db43a9795744a`, base `bee65f63dc89236c981610813abc9e9b350405c3`. Merges of `main` (`d5e61384f5`, `c8b3cb4a9f` with v11.3.0 `bb113e71a6`) are not re-reviewed; only their conflict resolutions and the repair commit `a486addafb` are reviewed.

## Prior findings checked

1. Round 1 blocking finding (`tests/features_surface.py:10312` importing `store as _ak_store` and calling `_ak_store.admitted`): **resolved** in `a486addafb` (now line 10480 after the `main` merges; calls at lines 10490 and 10506 are the only uses of `_ak_store` in the file).
   - `tests/features_surface.py` now imports `store_schema as _ak_store`.
   - Isolated `#4480` block (lines 10479-10515, without the `R.check` wrapper): passes unmutated with `store_schema as _ak_store`; mutated back to `store as _ak_store`, exits 1 with `AttributeError: module 'heatpump_optimizer.store' has no attribute 'admitted'`.
   - Class opened across all 2,478 tracked `.py` files (all 102 top-level names that left `store.py`, `STORE_VERSION` leaving `defrost.py`, `LEAD_BUCKETS` leaving `accuracy.py`; `DERATE_MIN` and `DERATE_MAX` remain importable from `defrost.py` via `from .const import ...`): zero live code reads (`from`-import, attribute access, `getattr`/`hasattr`/`setattr`/`delattr`/`patch`, `import_module`, or wildcard import) remain in `custom_components/`, `tests/`, or `tools/`.
2. Round 1 note 2 (orphaned comments in `defrost.py` and back-pointer in `const.py`): **resolved** in `a486addafb`. Both orphaned blocks left `defrost.py`; `DERATE_MIN`, `DERATE_MAX`, `DEFROST_STORE_VERSION`, and `LEAD_BUCKETS` carry their reasons as trailing comments beside their values in `const.py`, with no back-pointer to `defrost.py`.
3. Round 1 note 3 (`dev/governance/dimensions/D15.md` step 4): **resolved** in `a486addafb`. Step 4 changes `store.DOMAINS` to `store_schema.DOMAINS` (`store._sanitize` remains in `store.py` line 125). No other occurrence of `DOMAINS` exists in `dev/governance/`, `.claude/`, `.cursor/`, or `.agents/`.

## Policy change (requires owner approval)

`dev/governance/dimensions/D15.md` is policy. The head changes exactly one token there: step 4 moves from `store.DOMAINS` to `store_schema.DOMAINS`. This branch merges only on tvofi's approving review.

## Notes (none blocks)

1. Note: stale-text: 9 non-executed string literals under `tests/` (8 `R.check` descriptions and 1 docstring) still mention `store.DOMAINS` or `store._ACCURACY`: `tests/entities.py:1749`, `tests/features.py:101536,103276,105890`, `tests/features_actuation.py:965,2098`, `tests/finite_boundary.py:2460,2777,3000`.
   Carry: dismissed: check-name and docstring strings only
2. Note: comment-condensed: the `v5.3.0: 1.0, previously 1.05` historical rationale from `defrost.py` was condensed to `# a loss only: frost cannot make a pump beat its curve` in `const.py` to stay inside `module_excess_loc` without a budget raise.
   Carry: dismissed: reason kept beside value; history preserved
3. Note: round-evidence: 28 lines under `dev/audit/rounds/round10/` and `dev/audit/rounds/round11/` still reference moved names (0 under `dev/audit/harnesses/`).
   Carry: dismissed: closed-round evidence pinned to baseline
4. Note: body-sha: `BODY.md` cites round 1 verdict commit `b412e67c`; `refs/heads/probe/pre-move-m7-store-schema-c8a16288-local` is at `f20fb43228`, differing by one wording line on `doc_claims.py`.
   Carry: dismissed: same blocking item and notes
5. Note: policy-gate: `dev/governance/dimensions/D15.md` step 4 is changed (`store.DOMAINS` -> `store_schema.DOMAINS`); policy merges only on tvofi's approving review.
   Carry: dismissed: awaits owner review before merge

## What holds

- Repair diff `c8a16288..a486addafb` touches only `custom_components/heatpump_optimizer/const.py`, `custom_components/heatpump_optimizer/defrost.py`, `dev/governance/dimensions/D15.md`, and `tests/features_surface.py`.
- Null control (AST): `ast.dump` of `const.py` and of `defrost.py` is equal at `c8a16288` and `a486addafb` while their text differs (`text_equal=False`, `ast_equal=True` for both).
- Null control (schema): `DOMAINS` together with `domain_tries()` at `c8b3cb4a9fdd0a003dc1cb71701b70428279814a` gives 23 stores, 354121 characters, sha256 `ceaa6676abc8c23b2f2f8fc507001df63e663f9fca88f1126974bedb7bcee517`, identical to round 1's measurement at base `bee65f63dc` and `c8a16288`.
- Module invariants at the head: `store_schema.admitted` and `store_schema.DOMAINS` exist and are absent from `store`; `store._sanitize` exists and is absent from `store_schema`; `const.DERATE_MIN == 0.55`, `const.DERATE_MAX == 1.0`, and `const.DEFROST_STORE_VERSION == 2` are re-exported identically by `defrost`; `defrost.STORE_VERSION` is absent; `const.LEAD_BUCKETS == (1.0, 3.0, 6.0, 12.0, 24.0)`; `accuracy.LEAD_BUCKETS` is absent.
- `python3 tools/audit/enumerate.py d1-stores` exits 0 at the head (23 stores; `const.py:DEFROST_STORE_VERSION v1->2`).
- Merge resolutions verified: `d5e61384f5` has no non-JSON conflict resolution; `c8b3cb4a9f` keeps `main`'s `fuse_advisor` and `solve_pipeline` imports in `coordinator.py` while importing `admitted` from `.store_schema`, keeps `import math` and `from collections.abc import Sequence` in `draw_range.py`, and sets `module_excess_loc` to `19790` in `tests/structure_budgets.json` (1 below `main`'s `19791`, matching `20070 -> 20069` at `c8a16288`). The `AccuracyTracker.from_dict(..., int(dt_util.now().timestamp()) // 60)` call in `coordinator.py` comes unchanged from base `bee65f63dc`.
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, and `tests/golden/card_claimed_drift.txt` are unchanged from `bb113e71a6`.
- `git merge-tree --write-tree refs/remotes/origin/main c8b3cb4a9fdd0a003dc1cb71701b70428279814a` exits 0 against `0bba75592750000e6ef6c349aba9be5db8cb853a` (`LEDGER-MERGE` resolved `tests/structure_budgets.json` and `tests/closures.json`).
- `git diff bb113e71a6...0bba755927 -- dev/governance/roles/fix-review.md` is empty (review contract current).

Combination matrix: every row stays as today. No runtime path, stored key, declared domain, constant value, gate, threshold, or special case differs from the base; the AST and `DOMAINS` hash null controls above are the evidence. The independent-plant comparison was not run for that reason.

## Not checked here

- Full `tests/features_surface.py` timed out at 10m (after passing `_sk_first_cycle` at line 6769) and `tests/structure.py` timed out at 120s because this 4-core host was saturated (load ~24 from concurrent `strace` jobs). Neither is claimed passing here; both belong to CI's gate (`pending-ci: gate`).
- `tests/stress.py` (base-red at `bee65f63dc`, carried to `R12-SIMPLIFY-P05` in round 1), `env_drift.py --all`, the mutation table, and the full gate were not re-run in this delta review. No pull request exists, so no check run or red history was read.
