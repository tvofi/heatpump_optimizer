Fix review: blocked 69dce95ccd5a17a235f34540ba74b48666cd1e88 class-open: tools/audit/seat/verify_eight.py

bus-nonce: ae879b2f28939327fb11ea6617d60e90

## Block

- The body's class rule (`fixer.md` step 8) returns 116 files at this head (re-derived, `ev/class_rule.txt`). The body sorts them into four categories, and one seam falls into none of them. `tools/audit/seat/verify_eight.py` is a tracked, reusable seat instrument (landed 1452b4abb9, listed in `tools/ci/selftest_closures.json`), not a round evidence harness under `dev/audit/harnesses/`. It writes a mutant line in place into `early_cutoff.py` inside git worktrees that it creates once and reuses across all sites (lines 58-67 and 85-90), then restores with `git checkout -- EC` (lines 99-101). Its subprocess is `tests/features.py` (lines 92-94), which imports the mutated module rather than running it as `__main__`, so the body's `__main__` exemption does not reach it. It carries no bytecode guard: no `-B`, no `PYTHONDONTWRITEBYTECODE`, no `.pyc` unlink. That is the mechanism this PR fixes, at a site the rule returns, with no disposition in the diff or the body. Close it by routing the mutant writes through the same drop of the module's own `.pyc` (or by stating, with a measurement, why `features.py`'s run time keeps every write outside the cached second), or by giving it a disposition in the body with a `Carry:`. I hunted no further, as step 6 allows. The other `tools/audit/seat/r10_*` drivers and `plant_recall.py` / `loop_ledger.py` run their mutant as a script or in a fresh temp copy, so the body's categories cover them.

## Findings

- Out of scope: `tools/audit/seat/verify_eight.py` imports in-place, same-tree mutants with no bytecode guard (the block above). Its exposure in practice is not measured here: the lazy direction needs `features.py` to finish within the second of the mutant write. Carry: dismissed: this is this PR's own block, settled on its next head

## Evidence

- Head reviewed: 69dce95ccd5a17a235f34540ba74b48666cd1e88 (`ev/HEAD.txt`); live PR head equals it. Merge base 44bcd608243a2333aecde2f6be61460c67f2bc58. `git merge-tree --write-tree origin/main <head>` exits 0 (tree 9f49e0133a), so it merges cleanly. `dev/governance/roles/` on main is unchanged since the merge base. First review round.
- Diff (`ev/diffstat.txt`) touches only `tests/entities.py`, `tests/mutation_table.py` and the delivery row. `VERSION`, the manifest, the notes heading and the claim files are untouched. No `custom_components/**` or `www/**`, so no D12 axis is reached.
- Mutation proof, my own driver (`ev/mutants.txt`): it execs the new entities check's block against the mutated worktree module, dropping its `.pyc` before each run. All 7 of my mutants are killed, each for the reason the fix states:
  - M1: unlink to `pass`.
  - M2: swap-in as a bare write reads eager (0,0,0), a false survivor.
  - M3: restore as a bare write reads lazy (1,1), the red baseline.
  - M4: glob of `stem.pyc` only.
  - M5: `null_edit` as a bare write without restore.
  - M6: drive through `nullcontext` (the wiring check reads False).
  - M7: the whole file reverted to base raises `AttributeError`, so no pinned test passes with the fix reverted.
  - The null control (unmutated) is CHECK ok. The bare-write control reads the stale tuples, so the check cannot pass on a host that never caches.
- Vacuous probe (`proto/vacuous-probe`): PASS, 0 changed production files, rules A/B/C 0 (`ev/vacuous_probe.txt`).
- The finder's harness (`mutation_table.py --pin-killed` on #4108's tree) was not re-run. It is a heavy run, and the body reports that it did not reproduce at 85c3aba161 (intermittent by mechanism). So the committed entities check is the fixer's instrument, not the finder's, as the body discloses.
- CI: `gate` is red at this head. Its log reads `FAIL run(s) [48450399704] at this head are still being judged; their gate decides`, an early gate run, not a code failure. `tests / nightly-status` is red and is not in the `owed-reds` set. `merge_train.py classify --pr 4218` printed WAIT, with `tests / closures`, `tests / coverage`, `tests / fast (3.14, 1/4)` and `governance / instrument-self-tests` in progress (`ev/classify.log`). The block does not rest on CI.
- Forward-carry: the packet's carry_audit reads R11-MUTATION-SURVIVOR-ROUTING as resolved on origin/handoff/audit-r11-roster.
