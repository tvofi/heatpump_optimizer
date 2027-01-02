## Summary

Four standalone commits atop `8f3e2766fc2307bee9cf8b0bd7a1b2dcde7e3348` for `R13-RECORDS-ONE-READER` (addition of 2 January), returning at `d5187ce13fdac9e5298fd7ee0fb5ba6a6e3e113f`:

1. **E13-ROLE-CLAUSES** (`bb04ec79dfc0e7b5a1e8db775a3ce300fc46c1bf`): maps round-12 unmapped `VERDICT_CLAUSES` mechanical classes to `machinery`, `conflict` to `fix-review.md step 13`, `carry` to `step 10`, `red-unanswered` to `step 11`, and `contract` to `step 19` (leaving `code-defect` `null` because `fix-review.md` has no numbered step for it, preserving all existing `fix-review.md` step counts). Adds `ROLE_VERDICT_CLAUSES` for `design-review.md`, `plan-review.md`, and `verifier.md` with `review_strength.py --role-clauses`, and folds the four round-12 untaught words (`correctness`, `double-fix`, `stress-unmeasured`, `record-content`) into `VERDICT_ALIASES`.
2. **E13-MERGE-GROUP-LINK** (`a959ed9cb4e3b4dfddd7faf7de2375045dbcaa58`): emits `Group: <group>` in `batch_build.py` merge messages, adds a `group` column to `member_table`, and refuses `check --body` omitting any member roster group (word-bounded). Updates `round_metrics.py` to link every roster group via shared `resume.pr` or `Group:` trailers in the merge commit and `<p1>..<p2>`, credit each group with the batch merge time in `lead_lines`, print batches and groups/batch beside `n`, and handle multi-group rows in `unexamined_line`.
3. **E13-ROUND-METRICS-CLOSED** (`7814c6e1efad7606b34641ffd908d5db3f0a2dcb`): adds `round_closed_at_tip` and `--round N` handling to `round_metrics.py produce`, refuses no-flag `produce` when `origin/main` sits at the newest `v*.0.0` stamp tag rather than writing empty files, and bounds closed-round `_list_runs` queries to tag `N-1`..tag `N` while keeping open-round queries and job-listing resume behavior intact.
4. **E13-GATE-RED-CAUSE** (`d5187ce13fdac9e5298fd7ee0fb5ba6a6e3e113f`): adds `reason_line()`, `parse_reason()`, and `_write_output()` in `tools/ci/gate.py` emitting `GATE-REASON:` (`pass`, `waiting`, `check`, `condition`) to stdout, annotations (`notice` for `waiting`, `error` otherwise), `GITHUB_OUTPUT`, and `GITHUB_STEP_SUMMARY` while keeping exit codes fail-closed (`0` PASS, `3` RATE-LIMITED with lines 0-1 unchanged, `1` FAIL). Exposes `outputs.reason` on `gate` in `.github/workflows/ci.yml` with `last.run` unchanged. Updates `tools/audit/seat/loop_ledger.py` to parse recorded `GATE-REASON` lines via `gate.parse_reason`, report `waiting` states as `pending` (excluded from `gate_reds`), and label check/condition and gate-only reds without changing push `product_red` counts or existing row suffixes.

`tools/pr/app_comment.sh` was not touched. No `custom_components/` files were touched.

## Figures

- `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 tools/audit/seat/review_strength.py --self-test` -> rc=0, `review_strength self-test: 161 checks, 0 failed`
- `node tools/policy/check-wave-script.mjs` -> rc=0, `385 passed, 0 failed`
- `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 tools/audit/seat/batch_build.py --self-test` -> rc=0, `batch_build self-test: 160 checks, 0 failed`
- `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 tools/audit/seat/round_metrics.py --self-test` (pass 1) -> rc=1, 101 mutants killed, 4 failed needles/guards
- 4 fixed `round_metrics` mutants + `round_metrics.py --self-test --no-mutants` -> rc=0, 4/4 killed, `round_metrics self-test: ok (without mutants)`
- `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 tools/ci/gate.py --self-test` -> rc=0, `gate self-test: 183 checks, 0 failed`
- `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 tools/audit/seat/loop_ledger.py --self-test` -> rc=0, 80 mutants killed, `loop_ledger self-test: 0 failed`
- `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 tests/structure.py` -> rc=0, `STRUCTURE RATCHET PASSED`
- `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 tools/audit/seat/selftest_wiring.py --check` -> rc=0, `selftest_wiring: 0 index gap(s)`
- `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 tools/audit/seat/tmp_paths.py --check` -> rc=0, `tmp_paths: 0 refused, 0 stale allow entries at HEAD, ledger lines added since 4a56951fdb79`
- Inline `_ow_two_owners` check -> rc=0, `_ow_two_owners: []`
- Inline `.github/workflows/ci.yml` gate pin check -> rc=0, `last run ok: True`

## Not run / incomplete

- `tests/doc_claims.py` -> rc=-1 (hit 600s command limit under VM load 7-9 on 4 cores; 120s unbuffered sample reached line 578 with 0 FAIL)
- `tests/entities.py` -> rc=-1 (hit 600s command limit under VM load 7-9 on 4 cores; 1909 lines emitted with 0 FAIL)
- Whole `round_metrics.py --self-test` (with mutants) after fixing 4 selftest needles/guards (those 4 were re-run directly and killed, plus `--no-mutants`)
- `tests/run.sh`, full `tests/replay.py`, `tests/stress.py` (forbidden by job)
