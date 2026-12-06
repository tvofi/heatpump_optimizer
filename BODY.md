Mutation-test debt for `custom_components/heatpump_optimizer/store.py` (R11-MUTPIN-store). Lands the mutpin drain's two measured kills (`seats/store` at 6744c52bcf569040c1a4679616ea7ca6eee4df13, measured at 004f30d3f5) and kills its two survivors with new checks in `tests/finite_boundary.py`, the driver owning the store boundary's scrub (unit-level arm) and instant bound (Arm 5). Kill rate: 4 killed / 4 sites in scope; 0 equivalent, 0 gap. No production line changes.

Re-measured at the merge base 0718b3c629e8df7da8167fb20d604ccd7ca593e5: `store.py` is byte-identical between 004f30d3f5 and the base (`git diff 004f30d3f5 0718b3c629e8df7da8167fb20d604ccd7ca593e5 -- custom_components/heatpump_optimizer/store.py` prints nothing), so no site moved and none was pinned by another PR; all four are in scope.

Sites:
- `store.py:_fields GUARD_OFF 710abac2` -- killed by `tests/debug_collect.py` (drain pin, applied by `apply_drained`).
- `store.py:_parses CMP_BOUND 4f4d6a58` -- killed by `tests/finite_boundary.py` (drain pin, applied by `apply_drained`).
- `store.py:_poisoned CMP_BOUND 9d779121` (`abs(value) >= ABSURD` on the int arm) -- killed by the new check "an int of magnitude exactly ABSURD is quarantined and one below is kept": the docstring states the bound as "magnitude `ABSURD` or more"; the existing check reached the float arm's edge (`-1e15`) and no int at the edge.
- `store.py:_bound_instants CMP_BOUND 743ce4d7` (`len(value) >= 16`) -- killed by the new check "a minute-precision stamp (16 characters) beyond the clock is bounded; inside it, and a date-only key, are kept": `YYYY-MM-DDTHH:MM` is the shortest string that is a date and a time, which `datetime.fromisoformat` parses.

## Head

0534580f815e5c7b3d980c832c06f6691791ef67 (merge base 0718b3c629e8df7da8167fb20d604ccd7ca593e5, origin/main tip 0718b3c629e8df7da8167fb20d604ccd7ca593e5, 2026-12-06T14:10Z).

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --spec <spec> --cmd 'python3 tests/finite_boundary.py'`, spec = { poisoned_int_bound: store.py `return abs(value) >= ABSURD` -> `> ABSURD`; bound_instants_len: store.py `len(value) >= 16` -> `len(value) > 16` }:
- at the head's test file: `SURVIVED NULL`, `KILLED poisoned_int_bound`, `KILLED bound_instants_len`.
- at the base's test file (worktree at 0718b3c629e8df7da8167fb20d604ccd7ca593e5, same spec and command): `SURVIVED NULL`, `SURVIVED poisoned_int_bound`, `SURVIVED bound_instants_len` -- each kill is this diff's checks, not an existing one.

The two drained pins carry the drain's own measurement (`reason` in each row: GUARD_OFF took debug_collect.py to failed=14; CMP_BOUND took finite_boundary.py to failed=6) and were re-keyed against this tree by `mutation_table.apply_drained`, which returned `changed`.

## Null control

Unmutated store.py: `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` at the head prints `ALL 129 FINITE BOUNDARY CHECKS PASSED` (rc 0), and mutant_run's NULL mutant (a comment-only edit) survived at both ends. Each new check carries its own in-range control: `10**15 - 1` is kept, a 16-character stamp inside the bound and a date-only key are returned unchanged.

## Figures

- store.py unpinned sites, before: 4; after: 0 -- `mutation_table.unpinned_sites(load_budgets(), inventory())` filtered to `store.py` (run from `tests/`), at 0718b3c629e8df7da8167fb20d604ccd7ca593e5 and at the head. Null control: the same command lists the four anchors at the base, so a filter matching nothing would have printed 0 at both ends.
- Kill rate 4/4 sites in scope (2 drained kills + 2 new kills); equivalent 0; gap 0 -- the four anchors above, each with a `tests/mutation_ledger/killed_by/store.py/` row.
- Scoped gate: `python3 tests/closure.py select --diff 0718b3c629e8df7da8167fb20d604ccd7ca593e5` -> `MODE: SCOPED -- 3 script(s) run`: `tests/doc_claims.py` (ALL 449 checks PASSED), `tests/entities.py` (ALL 2896 ENTITY CHECKS PASSED), `tests/finite_boundary.py` (ALL 129 PASSED).
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.

D12: the diff touches no `custom_components/` or `www/` file, so no combination matrix is owed; goldens are untouched.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
