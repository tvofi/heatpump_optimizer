Fix review: blocked fdda72676be1f8a56dc9f734ecd69a76da926877 merge-conflict: tests/mutation_survivors.json conflicts with origin/main 8a9c9a5e54 (nightly kills)

bus-nonce: f835879f8a02bc56c8bcad50e87a4ea6

## Block

- `git merge-tree --write-tree origin/main fdda72676be1f8a56dc9f734ecd69a76da926877` exits 1: `CONFLICT (content): Merge conflict in tests/mutation_survivors.json` (ev/merge-tree.txt). No `MERGE-CLAIM` marker: the file is not a claim file, so the conflict is the author's (fix-review step 13).
- Cause: main's 8a9c9a5e54 (`ci: record nightly kills`, run 47590023953) inserted `name_match.py:_device_words CLAMP_DROP 4979b537` as a survivor row directly before the `score_name GUARD_OFF 9f3c78a6` row this PR deletes.
- Resolution owed, and it is semantic as well as textual: keep main's other new rows, drop `score_name GUARD_OFF 9f3c78a6` as this PR does, **and also drop main's new `_device_words CLAMP_DROP 4979b537` survivor row**. This PR pins that same mutant killed (`tests/mutation_ledger/killed_by/name_match.py/_device_words.CLAMP_DROP.4979b537.json`), so the ledger must not hold it as a survivor too. Then re-run steps 2-8 at the new head (fixer.md).

## Evidence

- classify: `GREEN fdda72676be1f8a56dc9f734ecd69a76da926877 pending: none red: none` (rc 0) at this head; review_packet gate digest green. review_packet refusals: `head-ready` (GraphQL 403 from this seat, an instrument read, not the head) and `structure` (the same merge conflict).
- Mutation re-run by hand in a detached worktree at fdda72676be1f8a56dc9f734ecd69a76da926877, `PYTHONPATH=tests/hastub python3 tests/features_surface.py`: baseline `ALL 511 FEATURE CHECKS (surface) PASSED`; each pinned features_surface.py mutant fails the check its ledger reason names, for the stated reason:
  - _device_words CLAMP_DROP 4979b537: FAIL "an entity id that is another's leading words bounds the device prefix" (long-first raised IndexError).
  - _device_words CMP_BOUND c558a347 (`<= 2`): FAIL "two records' shared leading words..." (pair=()).
  - _names GUARD_OFF d3d6f9cc: FAIL "the device's own words are stripped...".
  - _passes GUARD_OFF 9e954a9e: FAIL "a role's device class refuses a candidate that lacks it..." (classless matched).
  - matches CMP_BOUND 1a9c0b53, threshold `>`: FAIL "a best score exactly on the threshold suggests"; margin `>`: FAIL "a lead over the runner-up exactly the margin suggests".
  - score_name GUARD_OFF 9f3c78a6: FAIL "a phrase with no words scores nothing..." (raised ZeroDivisionError).
  - Null: the base 3f27f27d60 has no R11-MUTPIN-name-match span, so no pinned check exists with the fix reverted.
- Vacuous probe (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- D12 owner order: the diff touches no `custom_components/**` or `www/**` path (tests, ledger pins, a delivery row), so no combination matrix is reached. The `--kernels` check does not apply for the same reason.
- The pins not checked by hand (`_device_words GUARD_OFF` → tests/features.py, `_device_words RETURN_DEL` and `family RETURN_DEL` → tests/typing_ruler.py) are `mutation_table.py --drain` records; CI `tests / mutation` is green at this head.
