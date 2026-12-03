Fix review: blocked 65aade9c109e0a306913861dad0a84328f82f746 tests-red: closure.py selftest refuses the new rename-detecting diff at tools/audit/seat/mutant_run.py:762

bus-nonce: rev4034-1796254653

Round 1 (first review of this PR).

## Block

- `diff_files` (tools/audit/seat/mutant_run.py:762) runs `git diff --name-only --no-color --diff-filter=AM <rng>` without `--no-renames`. `tests/closure.py selftest`'s census pin "no rename-detecting --name-only diff under RENAME_SITES" refuses it: `1 of 118 closure shrink pins FAILED`, rc 1, here at the head (ev/closure_selftest_head.log) and in CI on the required `tests / fast (3.14, 4/4)` job 143827554862 (ev/ci_fast_4of4_excerpt.txt). The refusal is a real defect, not lint. A killing check that was renamed and edited in the diff is status R, so `--diff-filter=AM` drops it. `ours` is then empty and `--probe` prints a false `VACUOUS ... rule A` for a check the diff did change. Reproduced in a two-commit throwaway repo (`git mv check_a.py check_b.py` plus one line): `diff_files` returns `set()`, and `git diff --no-renames --name-only --diff-filter=AM` returns `check_b.py` (ev/rename_probe.txt). Fix: pass `--no-renames`, and add a self-test arm in which a renamed-and-edited killing check is a PROOF.

## Findings

- Note: root-cause-detectable: tests / fast (3.14): the body's `## Red checks` answers only the inherited `machinery_ratchet` target and does not answer this red. A cheaper detector already exists: `python3 tests/closure.py selftest` finishes in seconds locally (4 s in CI's own timing line), and it is in the scoped gate that the body's `MODE: FULL` would have run. The body ran only entities.py and the mutant_run self-test. Carry: dismissed: answered by the fixer in the re-cut body's `## Red checks`; the block above already returns the branch to the fixer

## Evidence

- RESULT: `python3 -I tools/audit/seat/mutant_run.py --self-test` at the head: `123 checks, 0 failed`, rc 0. This matches the body's figure (ev/mutant_run_selftest_head.log).
- RESULT: `python3 tests/closure.py selftest` at the head: rc 1, one FAIL, the RENAME_SITES census pin naming mutant_run.py:762 (ev/closure_selftest_head.log).
- RESULT: `git merge-tree --write-tree origin/main 65aade9c10...`: rc 0, so the head merges cleanly with main (ev/merge_tree.txt).
- RESULT: VERSION, the manifest and RELEASE_NOTES.md are not in the three-dot diff (ev/version_untouched.txt).
- CI: `merge_train.py classify 65aade9c109e0a306913861dad0a84328f82f746 --pr 4034` printed `WAIT 65aade9c109e0a306913861dad0a84328f82f746 pending: gate red: none` (rc 3) on both runs. The live check-runs show `tests / fast (3.14, 4/4)` failed, and it is in `owed-reds` as `tests / fast (3.14)`. `gate` reads failure, and `tests / nightly-status` reads failure, which is not in `owed-reds`, so it is not answered here. The block stands on the reproduced code defect, not on the CI state.
- Not re-derived: the figures under `## Figures` (`mutation_block_share.py` 665/228/60, the `tests / mutation` durations) and the 376/305/71 diff-shard pass. These are paperwork against a blocked head and are left for the next round.
- The finder's harness: none named (review packet). This is an instrument PR whose control is the self-test's probe arms, which pass at the head.
- Not completed: I planted a hand mutant of `head_moved` (the body becomes `return None`) in an archive copy and ran it under `PYTHONPATH=tests/hastub python3 tests/entities.py`. I stopped the run after more than 12 minutes without output. The `mutation_table.py` kills claimed in the body are therefore not re-verified by me. The next round owes them.
