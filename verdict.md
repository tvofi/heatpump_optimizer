Fix review: blocked a53a2deb015dc4505d2c59e454207a56ec1d6e5d introduced-red: governance / instrument-self-tests crashes in ci_predict.pinned_runs on three wrapped pr-contract run lines

bus-nonce: rev4021-1796239684

## Block

- `merge_train.py classify a53a2deb015dc4505d2c59e454207a56ec1d6e5d --pr 4021` exits 1: `RED ... introduced: 1`, `INTRODUCED Show the CI predictor (tools/pr/ci_predict.py) predicting pr-contract's carry refusal` (ev/classify.log). This is a required job's step, and classify scores it as introduced at this head, so it is the pull request's own finding (defect-root-cause.md, fix-review.md step 11).
- Cause, reproduced: `python3 -I tools/pr/ci_predict.py --self-test` → `graders_self_test` → `pinned_runs(pr-contract.yml)` raises `ValueError: No closing quotation` (ci_predict.py:1041, ev/instrument-self-tests-tail.log). `pinned_runs` captures each `python3 -I <prog>.py` run's argv with `([^;&|\n]*)`, which cuts at the first `|` or `;` even inside quotes, then hands the result to `shlex.split`. Three of the diff's new runner lines leave a quote open once cut there (ev/pinned_runs-crashing-lines.txt):
  - pr-contract.yml:169 `test "$(python3 -I tools/audit/seat/gh_read_run.py gh api ... --jq '.head.sha')" = "$HEAD"` (the `"$(` opened before the program is closed after it)
  - pr-contract.yml:238 `--jq '.[] | [.sha, ...] | @tsv'`
  - pr-contract.yml:330 `--jq '.check_runs[] | select(...) | .name'`
- Both-ends check: `pinned_runs` on the merge-base 5b5d86ff38 pr-contract.yml returns 10 runs; on the head's it raises (ev/pinned_runs-base-vs-head.txt, probe ev/pinned_runs_probe.py). Before this diff those lines were bare `gh api` and matched no program, so the diff introduced the crash.
- The fix has to make the head's `ci_predict.py --self-test` pass. Two ways would do it: make `pinned_runs` quote-aware, with a self-test row for a quoted `|` and for a program inside `"$( ... )"`, or reshape the three lines so the predictor's capture parses them. Which one is the fixer's choice under step 17. A one-second detector already exists: the probe in ev/. `ci_predict.py --self-test` also costs minutes, not a CI round.

## Findings

- Residual: the new comment at pr-contract.yml:211 says "Every GitHub read in this job goes through gh_read_run.py". Programs this job spawns still read GitHub outside gh_read's rule. Located by a read-only scout, not executed: `tools/ci/codescan_wait.py` reads through `tools/ci/ghapi.py`, whose own retry covers 5xx and transport errors but not #2579's non-JSON answer. `policy_lint.mjs` `ghGet` (curl, one attempt), `tools/pr/outside.py` `api()` and `carry_audit.py` `gh_json` also make single-attempt reads. Whether each of the last three reaches the pr-contract path is not traced. The census (`_grr_census`) counts only `gh` command words in the YAML, so it cannot see these reads. Either narrow the comment to "every `gh` command in this job's run lines", or put the spawned readers in the class and disposition them. Carry: #2731

## Evidence

- Head reviewed: a53a2deb015dc4505d2c59e454207a56ec1d6e5d, re-read off the API before writing. This is round 1. Roles diff `git diff $(merge-base)...origin/main -- dev/governance/roles/` was empty, so the contract is current.
- `git merge-tree --write-tree origin/main a53a2deb...` exits 0 (tree 7261ffc798): it merges cleanly.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at head: `ALL 2854 ENTITY CHECKS PASSED`, including the census, its null control and the 18-line domain check (ev/entities-head.txt). This matches the body's 2854.
- Mutation proof, mutant A (pr-contract.yml reverted to origin/main in a detached worktree of the head):
  - `entities.py` gives `3 of 2854 ENTITY CHECKS FAILED`: the census FAIL names all 8 bare sites, the null control fails, and `_PT_EXEMPT` reads stale (ev/entities-mutantA.txt).
  - `field_coverage.mjs` gives `dead=2`, `FIELD COVERAGE REFUSED`, rc 1 (ev/field_coverage-mutantA.log).
  - Both match the body's mutation-proof section. The census is not vacuous.
- Live harness: each of the 8 wrapped reads ran against this PR through `python3 -I tools/audit/seat/gh_read_run.py`. The head sha, base sha, body (5290 bytes), author, title, pull JSON, 4 commits (--paginate) and red check-runs (--paginate) all answered rc 0, so `gh_read.is_read` accepts every argv the workflow hands it. `gh_read_run.py --self-test`: 13 checks, 0 failed. The runner is on origin/main, so the base restore at pr-contract.yml:122 has a file to restore. The restore step (line 101) runs before the first wrapped read (line 169).
- Site count re-derived by grep over pr-contract.yml: 8 `gh` words, all under the runner. This matches the body's 8.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `tests/closure.py select`: `MODE: SCOPED -- 3 script(s) run, 34 scoped out`.
- VERSION, RELEASE_NOTES.md, custom_components/ and both claim files are untouched in the three-dot diff. No claim is owed.
- Red checks at head: `governance / instrument-self-tests` (blocked above); `governance / policy-docs` (owed); `tests / nightly-status` (not in `owed-reds`, so no answer is owed); `gate` (summarises the above). The body answers policy-docs as inherited from main and cleared by #4012, and the dispatch says the same. I did not re-derive it.
- Not re-derived: field_coverage's head `RESULT read=62 ... declared_none=40` (mutant A printed `declared_none=38 dead=2`, which is consistent), doc_claims' 449 and harness_headers' 112.
