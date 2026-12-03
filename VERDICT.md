Fix review: blocked cf049173787a34aad169484d43d7c9bc76e6b062 class-open: features_freeze.canonical misses an alias copy whose def also binds the import-bound name in an inner scope

bus-nonce: 106663e2f34ed3a26ea8ee31947acec3

## Block

This is the earlier block, carried forward. It was published as verdict.md on `probe/rev-4030-rev4030-` (tip `8d8f30c12dce`), which reviewed head `fda332325547`, and it is still unresolved. The only commit since that head is `cf04917378 ci: re-record closures`, from github-actions[bot]. It touches only `tests/closures.json`. `git diff fda332325547 cf049173787a -- dev/audit/harnesses/features_freeze.py` is empty. The PR body does not address the shadow case. Its input-domain paragraph still lists only the 32-pair grid and its four edge rows.

The defect: `_global_reads` treats a name bound anywhere in the top-level statement as local to the whole statement. Take a copied def that also binds the import-bound name in an inner scope, as an inner parameter or a comprehension variable. `canonical` then leaves the outer read `X` as written, while the seam's alias `Y` is spelled `a.X`. The two dumps differ, so the copy passes as the script's own.

Reproduction at this head (`ev/shadow.py`, `ev/shadow_head.log`, run against a detached worktree at cf04917378):
- RESULT inner-param shadow, seam `from a import X as Y`, frozen `from a import X`: `[]`. A copy is expected.
- RESULT the same with no alias (control): `['f']`.
- RESULT comprehension shadow, aliased: `[]`. A copy is expected.
- RESULT comprehension shadow, no alias (control): `['f']`.

To lift it: spell only the reads that resolve to module scope. Either make the read set scope-aware, or leave a name that the statement also binds locally unspelled on both sides. Then add a null-control row that drives an import-bound name read at the outer level and shadowed in an inner scope, both aliased and not.

## Round

Re-fire, delta review. Scope is `git diff fda332325547 cf049173787a` (`ev/delta_from_reviewed_head.diff`) plus whether the earlier verdict's findings are resolved. They are not.

## Evidence

- RESULT delta: `tests/closures.json` only. features_surface's closure gains `tests/golden.py` and `tests/profiles.py`, and two timing values change: doc_claims 59.9 to 22.9 s and stress 1579.2 to 764.4 s. This is the closure-repair bot's commit (ci-autofix.md), with no production or harness change.
- RESULT merge-tree: `git merge-tree --write-tree origin/main cf04917378` exits 0, so there is no conflict (`ev/merge_tree.txt`). The merge base is 7c9ffb609d and origin/main is 1951a954a9.
- CI: the first classify read was `WAIT cf049173787a34aad169484d43d7c9bc76e6b062 pending: gate red: none` at 01:57:28 UTC (`ev/classify_poll.log`). Polling stopped because the verdict is a code block that does not depend on CI.
- The earlier verdict's other evidence was not re-run here, because the delta does not touch it: mutants m1 to m5 (no survivor), the harness rows, and the attacks.

## Findings

- Note: record-label: dev/programme/delivery/4030.md labels this PR `R11-CARRY-TICK-OWED: carries`, though it is group R11-ARBITER-PLANT phase 2. This was carried from the earlier verdict and is unchanged at this head. Carry: dismissed: the delivery record row is the orchestrator's to write at merge (delivery-status-tracking.md)
