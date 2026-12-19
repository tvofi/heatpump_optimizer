Fix review: blocked f2e38b24cf141c936895f2255447563d045a6866 class-open: dev/audit/harnesses/r10_rca_ci_critpath_3/replay.py:165 reads the work tree's recorded table, is dispositioned as a ref read, and raises KeyError at the head

bus-nonce: 3990eceb293bf48f5517f8d4babef134

Round 1 (first review of this PR; review scope full).

## Block

- The body's reader census (Figures, the `git grep` over `"recorded"|...`) puts `dev/audit/harnesses/r10_rca_ci_critpath_3/replay.py:165,268` under "historical records that read the table at refs before this change". Line 268 does read a ref (`git show`). Line 165 does not: `candidate()` runs `json.loads((ROOT / "tests/closures.json").read_text())["recorded"]` against the work tree. So it is a live reader of the table this diff empties. No stated residue category holds it, and the diff does not switch it.
- Measured with `python3 -I dev/audit/harnesses/r10_rca_ci_critpath_3/replay.py`. At the merge base 82fd691f it runs all six steps and prints `RESULT: does NOT hold [True, True, False, True, True, True]` (ev/replay_base.txt). At the head it stops in step 3 with `KeyError: 'recorded'` and prints no RESULT (ev/replay_head.txt). The perturbation is this diff's removal of the key. Null control: the same command at the base completes.
- Repair: switch `candidate()` to `closure.recorded_table()`, the one reader the body names. Then re-disposition the site in the census.

## Findings

- Surviving mutant, `tests/closure.py` `apply_under_scoped_recordings`. Revert `if new == prev and recorded_table(CLOSURES) == prev_recorded:` to `if new == prev:`. A recordings-only re-timing then reports `unchanged`, so closures-autofix would not push it. It survives `tests/closure.py selftest` (`ALL 133`) and `tests/entities.py` (`ALL 3228 ENTITY CHECKS PASSED`, ev/entities_mutants_IJ_tail.txt). The body's M6 pins the restore, not this new change test. Carry: dismissed: owed by this PR's re-cut under the block above, which returns the branch to its fixer.
- Surviving mutant, `tests/closure.py` `_lane_plan_cmd`. Replace `recorded = recorded_table()` with `recorded = {}`. Lane planning then balances on no seconds and nothing fails: both scripts above stay green under it (same run). It is a reader the body says it switched, and no check pins it. Carry: dismissed: owed by this PR's re-cut under the block above, which returns the branch to its fixer.

## Evidence

- Head reviewed: f2e38b24cf141c936895f2255447563d045a6866 (ev/HEAD.txt). It equals the PR's live head (REST `pulls/4336`) and the body's `## Head`.
- CI: `merge_train.py classify f2e38b24cf14... --pr 4336` printed `GREEN f2e38b24cf141c936895f2255447563d045a6866 pending: none red: none`, rc 0 (ev/classify.txt). `tests / nightly-status` is a failure in the packet digest. It is not in the set `merge_train.py owed-reds` prints, so it is owed no answer.
- Merge: `git merge-tree --write-tree origin/main f2e38b24` exited 0 against main c0f00174 (ev/merge_tree.txt), so there is no conflict.
- Role files: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- No diff under `custom_components/` or `www/`, so `--kernels` and the D12 matrix do not apply. `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched (empty diff from 82fd691f).
- Mutation proof, my hand mutants at the head, each restored afterwards (ev/mutants.txt, driver ev/mutants_driver.py):
  - Killed: A (`write_recorded` retire loop dropped), B (`migrate_recorded` overwrites an existing file; the body's M3), C (`layout_errors` accepts a legacy key; M4), D (partial merge drops `write_recorded(out, rewritten)`), E (an unchanged file is rewritten), F (`numbers_rule` ignores `LEDGER_DIRS`), G (`gitattributes_error` ignores the directory) and H (`recorded_table_at` reads nothing).
  - Survived: I and J (Findings), after `tests/entities.py` with both applied in a second worktree (ev/entities_mutants_IJ.diff).
- Cheap checks at the head (ev/head_checks.txt), all rc 0:
  - `closure.py selftest`: `ALL 133 closure shrink pins PASSED`.
  - `ledger_merge.py --self-test`: `all passed`.
  - `shards.py --self-test`: `28 checks, 0 failed`.
  - `ci_predict.py --self-test`: `0 failed`.
  - `mutant_run.py --self-test`: `127 checks, 0 failed`.
  - `closure.py canonical`: `is in the layout`.
  - `structure.py`: `STRUCTURE RATCHET PASSED`.
- Migration is lossless. `closure.recorded_table()` at the head equals the `recorded` table of `tests/closures.json` at both 82fd691f and current origin/main: `44 44 differ: []`. Null control: perturbing `tests/stress.py` prints `differ: ['tests/stress.py']` (ev/migration_lossless.txt). This re-derives the body's `True 44 44`.
- The merge driver, through a real `git merge` in a scratch repository with `ledgermerge` configured:
  - modify/modify of one recording: `kept 450.0; a re-timing inside 2x of 200.0 is noise`, the max rule as stated.
  - add/add of a new recording: `took the larger of 5.0 and 9.0`.
  - modify/delete (a full fold retiring a recording that another branch re-timed): a plain git `CONFLICT (modify/delete)`, which no driver sees. This is the per-file layout's property, the same as `tests/mutation_ledger/`, and it is reached only when a script leaves the tree.
- Figures re-derived:
  - `63 files changed, 611 insertions(+), 294 deletions(-)` for both `origin/main...HEAD` and `82fd691f HEAD`.
  - 44 recording files at the head.
  - The census `git grep` re-run over the merged tree returns the sites the body lists. Only `replay.py:165` is misfiled (Block).
- Not re-derived: the body's audit-hook count of `43` files opened per reader, at 6a6df7e0. I did not rebuild it. The 44th recording arrived in a later merge.
- Finder's harness: the packet names none. This is a machinery part (K1), and no finder harness applies.
