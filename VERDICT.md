Fix review: blocked d333d1b98d37725bd24b548546eafca609054714 test-red: tests/doc_claims.py comment ratchet refuses the 40-plus-word sentence this diff adds to tests/case_select.py _global_reads, red in tests / fast (3.14) 3/4

bus-nonce: b26a9f95f22e33c89c281ef7400a43ad

Round 1 (no reviewed head). Reviewed from a detached worktree at d333d1b98d37725bd24b548546eafca609054714, merge base 1059c04a8b693920217315c9ca6d52fd6fc25990. `git diff <mb>...origin/main -- dev/governance/roles/` is empty, so the contract is current.

## Block

- test-red: the owed red `tests / fast (3.14)` (job 141198830421, shard 3/4) is `FAILED python3 tests/doc_claims.py`, `1 of 445 checks FAILED`: `FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet) [REFUSE tests/case_select.py: long units 0 -> 1; new: "At the span's top level, a read after an earlier statement of ..."; REFUSE scope total: long units 2294 -> 2295]` (ev/fast3-red-excerpt.txt). The sentence is in `_global_reads`'s docstring, which this diff adds. `python3 tests/comment_ratchet.py` at the head reproduces it in seconds (`comment_ratchet: FAIL`, same two REFUSE lines). The head is red on a required check because of its own text, so `merge` is refused (C8). Repair: split that docstring sentence. The body's `## Red checks` names a different red: it predicts the entities.py features.py freeze check, but shards 1, 2 and 4 are green and that check did not fail. Note: root-cause-detectable: tests / fast (3.14): `python3 tests/comment_ratchet.py`, seconds, local, which `tools/pr/ci_predict.py` did not predict.
- mutation-vacuous: G1 G3 S3. The fixer's 27 mutants are killed (I re-ran them: `RESULT survivors=0`, ev/mutants.txt). My own mutants on lines this PR adds, driven by the same self-test (ev/reviewer-mutants-driver.py, ev/reviewer-mutants.txt), survive:
  - G1: `gate`'s `return run(script, ids, key=line)` changed to `return 0`. A scoped case script then runs no span and exits 0. SURVIVED.
  - G3: `gate`'s `event=os.environ.get("HPO_CI_EVENT", "")` changed to `event="pull_request"`, which removes the event fail-safe from the runner. SURVIVED.
  - S3: `_free_reads` no longer reads function or lambda defaults and decorators. SURVIVED. This is not equivalent: in ev/reviewer-static-needs-demo.py, `f = lambda v=K: v` loses its static need on the span that binds K (`'lam': ['a']` becomes `'lam': []`).
  - Also SURVIVED, recorded but not blocking: G2 (gate runs the whole script, which over-runs), S1 (`global` inside a def treated as local, masked by `_function_effects` in every shape I built), S2 (comprehension first iter, near-equivalent) and S4 (with-target own-binding off, which over-reads).
  No check anywhere drives `gate()` (grep over tests/, tools/ and .github/ finds only run.sh's call and the self-test's stubbed `run_always`). This PR's own CI ran `MODE: FULL` because the diff touches run.sh and closure.py (ev/fast3-log.txt line 14041). At this head the table's blobs match neither script's text, so every plan is FULL (ev/deleted-span-plan.txt). The scoped runner path has therefore never run in CI. G1's shape, a scoped run that silently passes, would stay invisible until P3 re-records the table. Repair: a self-test check that runs `gate` end to end on a fixture script with a stub table, checking that the selected spans ran and nothing else, that a failing span's non-zero exit propagates, and that a non-pull_request event reaches the FULL exec. Also add one static-scoping check per read the narrowing keeps: defaults, decorators and a `global` in a nested def. Carry: dismissed: a block this pull request's own repair settles
- harness: design-trace-missing evidence 5. Design 25fa1f76's Evidence 5 (P2's, per its Parts) requires three things, and the PR delivers less on each:
  - a dynamic replay of at least 200 drawn pins, each run with its plan and its per-pin null; the PR runs 6 dynamically;
  - "replay the 3 diffs below and 5 more from `git log --first-parent`: every span whose outcome differs between the parent's and the head's full runs must be selected"; the body neither runs nor mentions it, and the `prs` rows are a static seconds table;
  - the per-pin null's 90% threshold, run over the drawn population; the PR runs it over 6 pins.
  The body raises the first departure, but the PR has no owner review or comment accepting it (get_reviews and get_comments are both empty). The second is not raised at all.

## Findings

- Deleting a span is covered by no plan rule. In the fixture, deleting `gamma rebinds M.f` (which `delta reads M` depends on) plans `0 of 12 spans` with the script in the diff (ev/deleted-span-plan.txt). On the real table this is masked only because every recorded span lists its own script in `files` (252 of 252 and 66 of 66). Any edit to a case script therefore plans every span: `252 of 252 (252 diff)`, `66 of 66 (66 diff)`. Rules (ii) and (iii) only ever bite in the fixture, and soundness under deletion rests on a recorder side effect, not on a rule. Control: the same plan call with the script removed from each span's files. Carry: R11-CI-CASE-SELECT-P3
- The static binder rule does not count a `def` nested in a module-level compound statement (`for`/`if`) as a binder, so a later span calling it has no static need on it (`'calls ifdef': []` at both the merge base and the head, ev/nested-def-needs.txt). This is pre-existing from P1, but P2 now makes it select. A missing producer usually fails loudly (NameError), so the cost is a false red, not a silent pass, unless a recorded edge covers it. Control: the same snippet with the def at top level gives the need. Carry: R11-CI-CASE-SELECT-P3

## Evidence

- Head: the body names d333d1b98d37725bd24b548546eafca609054714, the head reviewed (ev/HEAD.txt).
- `git merge-tree --write-tree origin/main d333d1b9...` exits 0: no conflict.
- VERSION, the manifest and the RELEASE_NOTES.md heading are untouched; the diff has no golden fixture or claim file, so step 4 is vacuous.
- `PYTHONPATH=tests/hastub python3 tests/case_select.py --self-test`: `CASE-SELECT SELF-TEST: PASSED (55 checks)` (ev/selftest.txt), re-derived.
- `python3 dev/audit/harnesses/case_select_p2_mutants.py`: `RESULT survivors=0` over M0 to M26 (ev/mutants.txt), re-derived. This harness is the fixer's. There is no finder harness: the design names the owner's report and its own evidence plan.
- Static replay `case_select_p2_replay.py plans --seed r11-case-select-p2 --n 200`: I started it at the head and stopped it after 14 PIN rows (ev/replay-plans.txt). The body's 178/22 pins, 152 full plans and smallest plan of 240 of 252 are not re-derived.
- Owed reds (`merge_train.py owed-reds`) include `tests / fast (3.14)`; `tests / nightly-status` (red) is not in the set and is not answered.
- The `classify` line is in ev/classify.txt; its last reading is quoted below.
- Last classify reading, 2026-11-29T03:06:13Z: `WAIT d333d1b98d37725bd24b548546eafca609054714 pending: gate red: none` (rc=3). The block does not depend on it: shard 3/4 had already concluded failed, and the other two block items are code and harness.
