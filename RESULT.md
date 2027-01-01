Fix review: merge 4a46bc9b7c29496f5265834c49b9b8882b1ab7f8
Seat: cc330a53da2c

Group R13-GATE-writer-reviewer, step 1b, first pull request. Third review round: the delta `ece06625818..4a46bc9b7c2` (one commit, three files), read whole. The body's head equals the measured head.

**In short.** T1, T2 and N7 are met. The two new groups of self-tests are red on the old lines and green here. The changed step of `governance.yml` behaves as before in bash. Nothing blocks.

## The prior findings

| item | state | what settles it |
|---|---|---|
| T1 | met | At the head the hook's self-test reads 69 passed, 0 failed. With `tee /dev/stderr` put back: 67 passed, 2 failed, and the two are the new checks (`stderr appended to a file ...`, `a closed stderr ...`). The whole hook, run outside its self-test: table below |
| T2 | met | With the shape rule replaced by `elif true`: 61 passed, 8 failed, four for `empty` and four for `rubbish` |
| N7 | met | 400 MB on one line: plain name in under 1 s (12 s with the old line). Endless line: plain name after 7 s. 200 MB of NUL bytes: 4 s. A right name with no line break is still taken. rc 0 each time, under `set -euo pipefail` |

The hook itself, with a `seats.py` that is absent:

| stderr | this head | with the old line |
|---|---|---|
| appended to a file that holds a line | line kept, name's line added | line lost |
| closed | rc 0, hook unchanged (25632 bytes), line on stdout | rc 0, hook cut to 96 bytes |
| a socket | line on stdout and on stderr | `tee: /dev/stderr: No such device or address`, line on stdout only |

## The record step of `governance.yml`

The step's own text, old and new, was run in bash as Actions does by default for a step that names no shell (`bash -e`) and as it does for `shell: bash` (`-eo pipefail`). This step names none and its job sets no default. stderr was a pipe.

- Same summary, same stderr, same rc 0 for: plain text, leading and trailing blanks, backslashes, `%s`, lines `-n` and `-e x`, a record without a newline at its end, an empty record, a carriage return, UTF-8 and invalid UTF-8, 20,000 lines, one line of 5 MB; each with the refusal step's outcome `success` and `failure`.
- A record file that is missing: same summary and rc; only the script's own path in `grep`'s message differs.
- A last line without a newline cannot be lost: the block always ends in an `echo`. What the summary held before the step is kept.
- Differences, none of which matters here: NUL bytes are dropped; 20,000 lines take about 1 s, where it took no measurable time; with stderr closed the step would stop after its first line with rc 1, and Actions does not close it.
- stderr appended to a file: the old step lost the file's line, the new one keeps it.

## Notes, none of which blocks

**N10. The 200-character limit has no test.** With `-n 200` taken out, the hook's self-test stays at 69 passed, 0 failed, and `seat_name_fake` has no case that could show it to another caller. A note and not a block: the limit decides no name, since the shape rule refuses a long line with or without it. Without it the tested 400 MB line still gives the plain name, 11 s later; only an output of a size that exhausts memory stops a caller, and `seats.py` prints one short line. The line's comment says why it is there.
Carry: dismissed: guards only memory use under an output seats.py cannot make

**N11. The message of a failed `seats.py` is still read by whole lines.** 400 MB on one line of stderr with rc 1: plain name, rc 0, after 11 s. The builder's record says so; no stop was seen.
Carry: dismissed: slow only, no stop seen

**N12. Body.** It is true where tested, and `policy_lint.mjs --pr-body` gives 0 errors; the red history was not read here. Two things it could add: that the 200-character limit has no test (N10), and the results below for the steps it lists as not run at this head.
Carry: dismissed: paperwork, for the orchestrator when the pull request opens

## What was run at this head

- Every self-test step of `governance.yml` whose recorded closure holds one of the three files and that the builder did not run here, each by its own `run:` text through `selftest_step.sh`, rc 0: `seat-controls` (`remerge_main` in it), `ci-prelude`, `dev-controls`, `agy-local-ports` (`hpo_exec.sh` in it), `selftest-absorb`, `selftest-scope-mutants`, `verdict-bus`, `ci-shards`, `gate-sweep`, `field-coverage`, `fragment-check`, `selftest-wiring`, `outside-contract`, `policy-lint-mutants`, `cloud-relay`, `orchestrator-tick`, `merge-fast-path`, `dependency-graph-census`, `beat-job-rows`, `self-tests-outside-seat`, `ci-predictor`.
- `prepr.sh --self-test`: 563 of its 637 checks ok, 0 failed. The whole run was stopped by this reviewer after 64 minutes at 309 ok; the rows from step 3e to the end ran beside it as two cut-out parts of the same file, 46 and 208 further checks. Among the 563 are every row that reads a changed file: the hook's self-test under the moving clock and the 27 rows that perturb `governance.yml`. Not reached: 74 rows, those between the `body_push.sh` rows and step 3e; the builder's record has all 637 ok at ece06625818.
- rc 0: `tests/structure.py`, `tests/class_ratchet.py`, `policy_lint.mjs`, and the hook's self-test, also under a git whose clock moves 70 s per call.
- `git merge-tree` against main 080843615d: clean, `tests/closures.json` resolved by its driver. No budget, version, golden, claim or production file is in the branch's diff. No path of a box in its added lines.
- Cited from the builder's record, not run again: `seats.py`, `pr_args.sh`, `open_pr.sh`, `update_pr.sh`, `handoff_push.sh`, `delivery_row.sh`, `selftest_scope.py`.
- Not run: the gate and the mutation table, the record step in Actions, bash 3.2.
- The attack scripts are this reviewer's own and are not committed; the tables say what each did.
