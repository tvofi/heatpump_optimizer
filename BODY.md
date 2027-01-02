`beatd.py --self-test` started the shipped program from the checkout holding it. A beat that finds its own checkout behind origin/main on a seat path checks out origin/main, so the self-test could move the tree it was run from and then fail its own SIGTERM row. Every case now drives a temporary copy, and case 10 holds that: it runs a self-test from a fixture checkout that is behind and reads its HEAD afterwards, with a null control where a beat run from the same fixture does move it. Case 10 grades HEAD after a completed nested run, not the nested run's case 2 rows, which (2) already grades.

`train.sh --self-test` launched its missing-argument and unknown-argument arms with `/dev/null` as the queue and read only a non-zero exit, so a later refusal answered for a deleted one. Each arm now names an existing queue file and matches its own refusal's text. The live-pidfile guard is already held by arm 15, which #5038 added; the mutant below shows it.

Closes #5358
Closes #5422

## Head

9252fb31973bae4b628aa8c8b675b095be241f3d, measured against merge base 33fe6194ce6a07596ec3d4f69a6a3cf71daa6a65. origin/main was 054dccdb97f when measured (2027-01-02) and merges without conflict.

## Mutation proof

Revert proof on the line that hands each case its subject:

`PROOF tools/audit/seat/beatd.py:1647 LINE_REVERT: killed by tools/audit/seat/beatd.py, which the diff changed; green on the head and on an inert edit`

Command: `python3 tools/audit/seat/mutant_run.py --probe --diff 33fe6194ce...HEAD --mutant 'tools/audit/seat/beatd.py:1647 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/beatd.py --self-test 10 --no-mutants'`

Hand mutants, one at a time, each removing one refusal, run with `bash tools/audit/seat/train.sh --self-test` at the head and on the merge base:

| removed | head | merge base |
|---|---|---|
| the `a live train holds` die line, replaced by `:` | rc 2, `a leased train: second start: rc=0` | rc 2 |
| `[ -n "$queue" ] \|\| usage`, `usage` replaced by `:` | rc 2, `did not refuse with 'one invocation shape'` | rc 0 |
| the same for `$repo` (launch path) | rc 2, same text | rc 0 |
| the same for `$state` (launch path) | rc 2, same text | rc 0 |
| the `unknown argument` die, replaced by `shift` | rc 2, `did not refuse with 'unknown argument '--frobnicate''` | rc 0 |

For `beatd.py`, with `*_subject(Path(td))` in `self_test`'s case loop replaced by `SELF, SHIM`, `python3 -I tools/audit/seat/beatd.py --self-test 10 --no-mutants` reads rc 1 and `FAIL (10) a self-test leaves a behind checkout where it was`. The tracked mutant `m10_self_test_in_place` plants the same defect inside `_subject` and is red in the full run.

## Null control

- `train.sh --self-test`: output byte-identical at the merge base and at the head (`diff`), both rc 0.
- `beatd.py --self-test`: 166 checks, 0 failed at the merge base; 170 checks, 0 failed at the head. Sorted `ok`/`FAIL` rows differ by the four case 10 rows (two results, one anchor, one mutant) and by the anchor rows' label, reworded from `occurs once in production` to `occurs once where it plants`.
- Two earlier merge base runs on the same loaded host each read one timing row red and were run again: `m6_no_shim_prepend` surviving in `beatd.py`, and `end-time: alive=1` in `train.sh`.
- With `TMPDIR` inside a clone that is behind origin/main on a seat path, `beatd.py --self-test 2 --no-mutants` leaves that clone's HEAD unmoved.

## Unpinned sites

`mutant_run.py` draws 54 mutants on the diff, all in `beatd.py`'s self-test section. 47 are killed: by `--self-test 6b 10 --no-mutants` (the first 40), or, for the sites that only a planted mutant reaches and the 14 past the first 40, by `--probe` against `--self-test 10` or `--self-test 6`. This includes the `LINE_REVERT` sites at 1183, 1190, 1485, 1647, 1654 and 1661. The seven left, all in `tools/audit/seat/beatd.py`:

- `:1655` `LINE_REVERT` and `STMT_DEL`: the anchor row's label, and that row itself. No row grades the row that reports.
- `:1447` `STMT_DEL`: removes case 10's null row itself.
- `:1460`, `:1462`, `:1463`, `:1481` `CONST_SWAP`: a split or replace count of 1 raised to 2, where the marker or anchor occurs once, which the anchor rows check for the anchors.

## Figures

The finder harnesses are round-13 evidence and are not in this tree; `$EXPORT` is their export.

- Checkout harness, `beatd.self_test(["2"], False)` from a behind checkout, `moved_behind`: 1 at the merge base, 0 at the head; `moved_null` and `moved_dirty` 0 at both. `$EXPORT/dev/audit/rounds/round13/D11/s4/beat_checkout.py` (sha1 271cc3d528896a5b057ff00f937d627254c206ed) with `control.py` (sha1 5400d82d523ad0079a7cc7ebbdc4004bd4daae06), its `SHA` constant set to the measured commit and git auto maintenance off.
- Guard harness, `self_test_rc_guard_deleted`: 0 at 9b111749abb5, 2 at the merge base, 2 at the head; `starts_under_live_pid_guard_deleted` 1 at all three. `$EXPORT/dev/audit/rounds/round13/D11/s5/train_guard.py` (sha1 82a372c20aa5334a8501294be66123f0d43cdeaa) asserts an arm #5038 removed, so the figures come from a port that drops that arm and supplies the lease and the lease hook #5038 requires (sha1 7e5ce03383687c1cd435cee8562645ad3bcb6e6c).
- Static self-test scope, 146 gated steps, 0 problems: `python3 -I tools/ci/selftest_scope.py static`
- Self-test wiring, 0 unwired: `python3 -I tools/audit/seat/selftest_wiring.py --check`
- Shell hazard check rc 0: `python3 -I tools/audit/seat/shell_hazard.py --check`
- Layout rc 0: `python3 tests/layout.py`
- Entity checks, 3533 passed, rc 0: `python3 tests/entities.py`

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
