Fix review: blocked c8a1628830c2c28df3cc8ffdd92db43a9795744a test-broken: tests/features_surface.py crashes at the head (store.admitted has moved), and its remaining checks never run
pending-ci: gate

Round 1 of this handoff. Base: bee65f63dc89236c981610813abc9e9b350405c3. All measurements are this reviewer's own, on one 4-core box.

## Blocking

1. `tests/features_surface.py:10312` imports `store as _ak_store`; lines 10322 and 10338 call `_ak_store.admitted`. The move took `admitted` out of `store.py`, which does not import it back. Run: `PYTHONPATH=tests/hastub python3 tests/features_surface.py`.
   - Head: exit 1, `AttributeError: module 'heatpump_optimizer.store' has no attribute 'admitted'`.
   - Base (null control): exit 0, `ALL 1322 FEATURE CHECKS (surface) PASSED`.
   - Head with line 10312 importing `store_schema as _ak_store`: exit 0, all 1322 pass. That one line is the whole repair.
   - The body does not list this script among the first gate run's reds, and says the scripts it does not name were not rerun after the second commit. The next handoff needs a run of it at its own head.
   - Class opened: an AST scan of every tracked `.py` for a name that left `store.py`, `defrost.py` or `accuracy.py`, read as a module attribute or imported by name. Under `tests/`, `tools/` and `custom_components/` it returns these two lines and nothing else. It does not see `getattr` with a string.
   Carry: R12-MOVE-M7-STORE-SCHEMA

## Notes (none blocks; take 2 and 3 in the same re-cut)

2. Note: comment-orphaned: `defrost.py` keeps the reasons for `DERATE_MIN`, `DERATE_MAX` and the record's version as comments above nothing, and `const.py` points back at them ("defrost.py says why the first three"). The reason belongs beside the value.
   Carry: R12-MOVE-M7-STORE-SCHEMA
3. Note: stale-reference: `dev/governance/dimensions/D15.md` step 4 tells a finder to replay against `store.DOMAINS`, which raises AttributeError after this move; it is `store_schema.DOMAINS`. That file is policy, so its change needs tvofi's approving review.
   Carry: R12-MOVE-M7-STORE-SCHEMA
4. Note: round-evidence: scripts under `dev/audit/rounds/round10` and `round11` read moved names (`future_clamp_seams.py`, `future_clamp.py`, `domains_drift.py`, `intake.py`, `mine.py`, `drivers_misc.py`, `parsers_fuzz.py`, `snapshot_bound.py`, `v_s2_bound_own.py`) and fail on this tree.
   Carry: dismissed: closed-round evidence, measured against its own pinned baseline
5. Note: base-red: `tests/stress.py` is red at both ends, as the seat reports: 1 of 136, the same check, the same two rows. winter/tariff+cycle 252.5x base, 248.4x head (budget 207.3x); winter/tariff+pv+cycle 256.4x base, 253.0x head (budget 212.0x). Re-solve medians: 252.1x and 251.5x base, 250.9x and 249.4x head. This move does not cause it. The two runs shared the box with other tests; the check divides by a reference solve taken in the same run.
   Carry: R12-SIMPLIFY-P05
6. Note: figure: `module_excess_loc` 20070 -> 20069 is not a simplification. The branch also deletes unrelated history comments in `const.py` and puts three imports on one line in `coordinator.py`. It is one line, and the architecture score does not rest on it.
   Carry: dismissed: one line, no claim rests on it

## What holds

- The move is a move. Comparing the ASTs of all top-level definitions of the base `store.py` with the head's two files, after the four declared renames, only `DOMAINS` differs, and only by `STORE_VERSION` -> `DEFROST_STORE_VERSION`. The four constants keep their values.
- Null control re-derived: 23 stores, 354121 characters, sha256 ceaa6676abc8c23b2f2f8fc507001df63e663f9fca88f1126974bedb7bcee517 at both ends (the repr of `DOMAINS` followed by that of the trie).
- Mutation proof re-run: `from .store import off_domain` appended to `snapshots.py` fails `tests/doc_claims.py` on the D7-s1-06 check, naming `snapshots`; the score against the head reads `layer_violations 1 -> 2`, WORSENS.
- Architecture score base to head: `layer_violations 2 -> 1`, dS +0.5850. The mutant returns it to NULL, so the import direction earns it.
- Pass at the head: `structure.py`, `finite_boundary.py` (164), `debug_collect.py`, `boost_duration.py`, `features_inputs.py`, `features_model.py`, `features_dhw.py`, `features_actuation.py`, `features_plan.py`. `doc_claims.py` run to its end: exit 0, no failed check.
- `enumerate.py d1-stores` exits 0 at both ends.
- `VERSION`, the manifest, the release notes, the golden fixtures and both claim files are unchanged from the base. The head merges into main without conflict.

Combination matrix: accepted as "every row stays as today". No runtime path, stored key, declared domain or constant value differs, so no install row, D12 matrix included, can be served differently; the null control above is the evidence. The independent-plant comparison was not run for that reason. No gate, threshold or special case is added.

## Not checked here

- `env_drift.py --all` was not run; no fixture or claim file moves and the AST comparison leaves no path for drift.
- `features.py`, `entities.py`, `rolling.py`, `typing_ruler` and `harness_headers` were not re-run; the body reports them green at the second commit.
- The mutation table and the full gate are CI's. No pull request exists, so no check run was read and the red history is unread.
