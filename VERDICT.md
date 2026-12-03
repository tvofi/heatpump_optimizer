Fix review: blocked 7dfb514ec0deaeb1b2b960409c385406fa02856f tests-gap: the four Train.readiness mutants the previous review blocked on still survive the merge_train self-test at this head

bus-nonce: 1179c42b65af69b3f46ff8d1dabd56f1

## Block

This is a re-fire. The scope is the delta from the previously reviewed head 7d77c43a0f71255975218eddec2312ba7fcb8887 (verdict.md on probe/rev-4027-rev4027-, tip 0ad26e1ce4c2) to this head, plus whether that review's findings are resolved. They are not resolved. The delta is one merge of origin/main (e7bae70279) and one commit, 7dfb514ec0, which touches only `tests/closure.py` (INERT_EXCEPT gains `tools/audit/seat/head_ready.py`) and `tests/closures.json` (+1 line). `git diff 7d77c43a0f71 7dfb514ec0 -- tools/ .github/ dev/programme/delivery/4027.md` is empty (ev/delta-tools.txt), so `tools/audit/seat/merge_train.py` and its self-test did not change.

I applied the same four mutants again in a worktree at this head and ran `python3 -I tools/audit/seat/merge_train.py --self-test` on each. Each one still prints `merge_train self-test: 858 checks, 0 failed` (ev/mutants-merge_train.txt, ev/mut-*.log):
- `selftests-intro-dropped`: :2479 `required_reds[SELFTESTS] = hr.INTRODUCED` -> `pass`.
- `intro-pending-dropped`: :2494 `((SELFTESTS,) if intro is None else ())` -> `()`.
- `approval-word-dropped`: :751 `if ans.cause == "approval"` -> `if False`.
- `main-incomplete`: :2473 the filter `if c.get("status") == "completed"` -> `if True`.

To clear the block, add one `stage_cli` check per survivor in `_state_self_test`, as the previous verdict specified, and show each mutant killed.

## Findings

- Note: paperwork: the PR title is still `R11-CARRY-TICK-OWED: carries`, but the diff is R11-INSTR-head-readiness part A. The previous review already raised this. Carry: dismissed: paperwork on this PR's own next push, which the block already requires; it is not a stage finding

## Evidence

- RESULT head: reviewed 7dfb514ec0deaeb1b2b960409c385406fa02856f, which is the live PR head (ev/HEAD.txt). The previously reviewed head 7d77c43a0f71 is an ancestor of it. The delta commits are in ev/delta-commits.txt.
- RESULT delta: 7dfb514ec0 makes the closure classification of the new tracked file deliberate (INERT_EXCEPT plus the recorded closure of tests/entities.py), by the same route as topic_grammar.py. No defect found in it.
- RESULT merge: `git merge-tree --write-tree origin/main 7dfb514ec0` rc 0, tree 3443ace34a1a916dfb9250980858fb5e27e3d4e5. No conflict. origin/main is 1951a954a9.
- RESULT baseline: merge_train self-test at the head prints 858 checks, 0 failed (ev/mt-selftest.log).
- RESULT CI: `merge_train.py classify 7dfb514ec0... --pr 4027` read WAIT rc 3 (`pending: gate red: none`) (ev/classify.log). This verdict blocks on tests, so I did not wait for CI to finish. No owed red was readable at this reading (ev/owed-reds.txt).
