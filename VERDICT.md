Fix review: merge fbebb2f23b9ffdeac903bdf8ff94e64230599cc0

bus-nonce: a992e1c5f7f2530932a65c2f09600ef0
pending-ci: gate

Delta review, confirming the draft at `probe/pre-4851-fbebb2f2`. This reviewer read that draft and checked it; what was re-measured and what was only read is stated below. The chain: full review at c541b389 (`probe/rev-4851-59b65eee`, merge), delta at d1924d8e (`probe/pre-4851-d1924d8e`, merge), this head.

## Checked by this reviewer

- `git diff d1924d8eb4b6d814e2155c8e47f4bb890c9b9993 fbebb2f23b9ffdeac903bdf8ff94e64230599cc0` is one added file: the `killed_by` row for `PredictiveInsightSensor.native_value` RETURN_DEL. It holds no merge of main and no delivery row, and no production, test or harness code.
- That row's line, `return None`, is the last statement of a method annotated `str | None`, so `pass` leaves a missing return. The draft's logs show `tests/typing_ruler.py` red on exactly that (`by_code[return]` 0 to 1) and green unmutated. Read, not re-run: mypy is not installed here.
- The two merges between c541b389 and d1924d8e, 948f6907f8c0 and d1924d8eb4b6, each equal git's automatic merge of their parents. The conflict resolution inside the merged batch head is what the d1924d8e delta reviewed; not repeated here.
- `git merge-tree`: no conflict with main 9f0a815d3cfc, nor with #4852's new head ba97b02c870c.

## CI and the combined cloud test, as read

- The combined test of the tree holding this head (`ciproxy/4851-fbebb2f2-w1b`) reads **FAIL**, not pass: `tests/stress.py`, one check, the whole-sweep ratio 70.89x and 71.10x against a budget of 68.54x. Its other parts pass; part i is red on the base too and passes when re-run as i2. The result file reports the same tree at 68.25x against main's 68.23x on a second box. `ciproxy/work-count-w1b` reads the same solver work on both trees in 54 of 54 scenarios; its timing resolves only about 15 %. As relayed by the coordinator: wave 1's product group may land before the speed results, minor regressions go to a follow-up pull request (tvofi, 2026-12-23). The budget check itself stays red. That tree held #4852 at fa69ae2f; ba97b02c adds only tests and mutation rows.
- On the pull request, `tests / fast` 1 to 4, `replay`, `typing`, `coverage` and `browser` pass.
- `tests / mutation` is red on 23 unpinned sites, all #4852's, on which this branch is stacked. #4852 at ba97b02c pins all 23. So #4852 has to land first.
- `tests / closures` and `tests / graders-head-copy` were cancelled at their time limits, 100 and 10 minutes, so they measured nothing at this head. Closures were measured on the combined tree da7d20be5edd, which contains this head: `ciproxy/batch-r12-w1b-da7d20be-f` (5d1c27deb631) reads PASS, a full derive of 45 scripts, `closure.py check` rc 0, `no-copies` rc 0.
- `gate` is red on those three; one mutation-pins shard was still running.

Not run here: any test script, the drift run, the finder harnesses.

## Findings

- Note: merge-order: merge after #4852 at ba97b02c or later, or the mutation lane stays red. Carry: #4852
- Note: closures-timeout: GitHub's own closures job at this head timed out; the result is recorded on da7d20be5edd instead, where it passes. Main has since raised the job limit (#4840). Carry: dismissed: measured on the combined tree
- Note: docs-stale: `docs/configuration.md` lines 1119, 1124 and 1180 still name the duty verdict *unknown*. Taken from the earlier verdicts, not blocking there. Carry: R12-TEXT-docs-mechanics
- Note: body-stale: Head says d1924d8e "is this PR's head, unchanged" after naming fbebb2f2. Carry: dismissed: paperwork the next body update corrects
