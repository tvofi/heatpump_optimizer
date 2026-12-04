Fix review: blocked 6676ba1849a87585226457673b59af22bcda45cf mutation-vacuous: record_beat.py post-refusal thread_holds branch; thread_holds sha conjunct; thread_holds pr-number prefix

bus-nonce: ac7b24ec0de831bd8d91c42b7c2a63ff
pending-ci: gate, tests / fast (3.14, 1/3), tests / fast (3.14, 2/3), tests / fast (3.14, 3/3), tests / mutation, tests / typing, tests / closures, tests / coverage, tests / browser, tests / arch-instrument, governance / instrument-self-tests, arch-score / arch-score, budget-raise-gate / budget-raise-gate

## Block

Round 1 (first review of this PR). Three mutants of the PR's own production lines in `tools/audit/seat/record_beat.py` survive `python3 -I tools/audit/seat/record_beat.py --self-test` (22 checks, 0 failed under each); evidence `ev/mutants.txt`:

- M2: replacing the post-refusal `if thread_holds(repo, pr, f["sha"], run):` in `record()` with `if False:` survives. This is the branch the docstring cites the 2026-11-11 incident for (the post landed, the shim exited non-zero). The arm named "a post that exits 1 while the thread holds the record: recorded, not owed" never reaches it: its fake returns the same thread on both reads, so the pre-post check returns early and that arm expects "nothing posted" and 0 posts. No arm drives a thread that is empty before the post and holds the record after it.
- M3: dropping `and sha in (c.get("body") or "")` from `thread_holds` survives. The only negative thread is `["Merged #8 x"]`, which already fails the prefix check.
- M4: replacing `.startswith(head)` with `.startswith("Merged #")` survives. The same negative thread has no sha, so the sha conjunct rejects it either way.

To close it, add arms that each pin one line: the thread lacks the record before the post and holds it after a post that exits 1 (expect 1 post, "recorded", not Owed); `Merged #7 <other sha>` (expect a post); `Merged #8 <this sha>` (expect a post).

## Findings

None beyond the block.

## Evidence

- RESULT: head reviewed 6676ba1849a87585226457673b59af22bcda45cf (`ev/HEAD.txt`); the PR body names this head.
- RESULT: governance current: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- RESULT: `git merge-tree --write-tree origin/main 6676ba18…` exits 0 (tree ec1e3cfa3b), so it merges cleanly.
- RESULT: at head, `record_beat.py --self-test` prints 22 checks, 0 failed; `beat_jobs.py --self-test --no-mutants` prints 172 checks, 0 failed; `jq '[.jobs[]|select(.class)|.timeout_s]|max'` prints 900, matching the body (`ev/selftests-head.txt`).
- RESULT: killed mutants: M1 (pre-post check disabled) and M5 (unreadable thread read as True) each fail 2 arms; M6 (`class_wait_s` 900 back to 60) fails the new beat pin, 172 checks, 1 failed, matching the body's Carry 1 figure.
- RESULT: VERSION, the manifest, RELEASE_NOTES.md and tests/golden are untouched in the three-dot diff.
- Note: harness: the `class_wait_s` null-control arm evaluates a literal (`not (60 >= 900)` through the same lambda) and pins only the lambda, not the shipped table.
- Note: figure: the body's "fail on the base" claim for the two thread arms was not re-run; the block does not depend on it.
- RESULT: CI: `merge_train.py classify` still printed `WAIT 6676ba1849a87585226457673b59af22bcda45cf pending: gate red: none` (rc=3) at 05:14Z after about 28 minutes of polling (`ev/classify.txt`). The block rests on code and tests, not CI.
