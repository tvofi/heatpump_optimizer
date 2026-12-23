Fix review: merge bc300ffae0c8e399e64c20774898a86a2f6d74d0
pending-ci: gate

Round 2, a delta review: only the merge of main `a25b8599e5` into the reviewed head `94646949ab`. The reviewed content's verdict is at `probe/pre-4887-94646949-local`.

## What was checked and holds

- **The hand resolution** (ev/resolution.diff): I recomputed the merge with `git merge-tree`. `tools/policy/agreement.mjs` is its only conflict, and the head's tree differs from the recomputed one by exactly three deleted lines, the conflict markers. Every #4575 entry and main's stamp-subject entry are kept, and nothing else changed.
- **The branch's changed lines are otherwise identical**: the zero-context diffs of merge base to reviewed head and of main to this head hold the same 1206 lines over the same files. `selftest_closures.json`, merged by git, matches a three-way merge of its keys (948 keys, 0 mismatches).
- **agreement's own check** (ev/agreement.txt): `agreement_py.py --run` is ok (54 shared grammars, 0 unregistered, 0 dead, 0 divergent) and `agreement.mjs --self-test` holds 253 of 253 probes.
- **Both sides are needed**: deleting main's entry, or one #4575 entry, makes discovery refuse with that grammar unregistered.
- **Also at this head**: `shell_hazard.py --check --all` and its self-test pass; `selftest_scope.py static` reads 135 gated steps, 0 problems.
- **Main has moved** to `b91f022aa3`: this head merges with it without a conflict, and agreement and `shell_hazard.py --check --all` pass on that tree.

No findings.

## State and limits

- The pull request's head was still `94646949ab` when I last read it (22:06 UTC). I took this commit from `handoff-wip/r12-4887-merge`, and it had no check runs. The verdict holds for this SHA only.
- Not run: `tests/entities.py`, the gate, and the other instruments' self-tests. pending-ci: gate

RESULT resolution_lines_beyond_markers=0
RESULT branch_changed_lines_moved=0
RESULT agreement_unregistered=0
RESULT entry_drop_mutants_killed=2 of 2
