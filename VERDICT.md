Fix review: blocked d2d0118e15ef5c7444a5db799582ce8d8aa8fe6f class-open: price_model._is_day admits a non-padded date the days_seen _DAY domain refuses, and it still evicts a real seen day

bus-nonce: bb68df47405f6e4b3d04880b4394fd77

## Block

- The price-model part states its class as "a seen-day entry that is no ISO date is dropped ... an unreadable one would sort among the newest and evict a real day". Its predicate, `price_model._is_day` (`datetime.strptime(raw, "%Y-%m-%d")`), accepts non-padded dates such as `2026-1-5`. The store's own `days_seen/#` domain refuses them: `_DAY` is `Domain("day")`, `len(str(v)) == 10 and date.fromisoformat`, store.py:255. So the loader keeps a value the declared domain refuses. Through the real loader (`PriceShapeLearner.restore`), 90 real days 2026-01-01..2026-03-31 plus `2026-1-5` load with `2026-1-5` kept and real day `2026-01-01` evicted. `x` and `2026-13-01` are dropped correctly (`ev/days_seen_nonpadded.txt`). This is the predicate's unguarded domain, fix-review.md step 6: the exact failure the fix states, left open on part of its domain.
- No test pins the gap. Tightening `_is_day` to the domain's rule (`len(raw) == 10 and ...`) leaves `tests/finite_boundary.py` at `ALL 133 FINITE BOUNDARY CHECKS PASSED` (`ev/mutant_is_day_strict.log`). The sweep's probe set never plants a parseable but non-10-character day.
- Remedy: have `_is_day` use the store's day rule (or `len == 10 and date.fromisoformat`), and add a `_a6_kept_arm` row planting `2026-1-5` in both seen-sets, killed by the loose predicate.

## Findings

none

## Evidence

- Head reviewed: d2d0118e15ef5c7444a5db799582ce8d8aa8fe6f (`ev/HEAD.txt`); the PR's live head matched it at review (REST `pulls/4221`). First round of review.
- `git merge-tree --write-tree origin/main <head>`: rc 0, no conflict (`ev/merge-tree.txt`).
- VERSION, manifest, RELEASE_NOTES.md and both claim files are untouched three-dot from the merge base (`ev/untouched.txt`, empty).
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` at the head: `ALL 133 FINITE BOUNDARY CHECKS PASSED`. It re-derives the body's figures: `RESULT domain_cell_spent=0`, `domain_whole_fields=161`, `domain_cell_fields=134`, `domain_fields=1460`, `domain_probes=1124`, `domain_order_free_flat=15`, and 0 each for cell_refused, whole_unused, refused, unreached and order_free_refused (`ev/finite_boundary_head.log`). The base-side figures were not re-taken.
- Round-note vacuous probe: `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (16 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.log`).
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED. The three re-recorded budgets moved down, by the day-book parse and receipt loader leaving the coordinator (`ev/structure.log`).
- Reviewer's hand mutant `tile-overrides-whole` (`_overrides` admits the overrides mapping whole): killed for the stated reason, 2 of 133 failed (the cell-spent sweep, and `tiles: a bad override keeps its sibling`) (`ev/mutant_tile_overrides_whole.log`).
- Comfort history filter `_readable_row`: `record_override` has written all four numeric fields and `t` since df7db82152 (2026-08-22). The stricter filter drops no row an earlier release wrote.
- Kernels, `cloud-setup.sh --kernels` running `tests/finite_boundary.py` in a clean tree: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_finite_boundary_clean.log`). An earlier run, `ev/kernels_finite_boundary.log`, went red on Nehalem only because it overlapped the reviewer's tile mutant in the same worktree; its 2 failures are that mutant's. It is superseded.
- `features.py` with `_is_day` tightened to the domain rule: `ALL 6462 FEATURE CHECKS PASSED` (`ev/mutant_is_day_strict.log`).
- CI: `merge_train.py classify --pr 4221` still printed WAIT at review (`ev/classify.log`). Not waited out: the block is on code and its missing test, which CI cannot settle.
- The review packet's `head-ready` refusal came from its classify read over GraphQL (403 in this session). The live head was re-read over REST instead.
