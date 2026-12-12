R11-TRAIN-THROUGHPUT-P2, owner order (tvofi 2026-12-12, "start that half"): the blast-rank train order in `tools/audit/seat/merge_train.py`. It implements carry items 8ffdacdb and 8f089ac0 (from r11-ci-mergemain-verdict-safe, #4257), which carried the order and the off-tree prototype. The rule is ported, not vendored. The group's other carries stay unbuilt and open.

What changed:
- `Train.drain_order` keeps its tier tuple as the outer key (priority, front or roster hotfix first, then outside or critical path). Inside a tier it now orders by `blast_key` before arrival. The key counts hard blast over ready and near-ready PRs, then hard blast over all open PRs, then soft overlap, then roster dependents unblocked.
- `blast_sets` computes HARD as the open PRs that merge clean onto main but conflict on main+A. It uses `git merge-tree --write-tree` with this clone's claimnotes and ledgermerge drivers, through `BlastOracle`.
- `Train.blast_world` builds the world from one `gh pr list`, one `ls-remote` and one fetch by sha.
  - Readers reused: `churn_guard.parse_verdict`, `review_carry.classify`, `record_pr` and `churn_guard.standing` (which applies `roster_lib.dispatch_rank`).
  - A record PR is never ranked, and neither is a PR that already conflicts with main.
- `Train.drain_batches` (called from `queue_take`) walks the order onto main+A1+A2... (`blast_batch`). An entry that conflicts with the accumulated tip is logged `BLAST LEFT` and becomes the next batch.
- A failed read is logged `BLAST unread` and falls back to today's arrival order in one batch.
- `blast-replay` (read-only) is the control below.

## Head

`deeb0cdde28b5bbe2ff1f65873451db29c10b965` on base `67722f94e4` (origin/main at the time of the run), measured 2026-12-12.

## Mutation proof

Four source mutants live in the self-test (`_blast_self_test`). Each loads `merge_train.py` with one marked line replaced, then runs the cases through that module. Each one turns the case named for it red:
- `blast-fence` (fence): the blast key moved outside the tier tuple. The fence case goes red: a priority or critical-path #1 no longer drains first.
- `blast-fence` (drop): the blast term dropped. The order case goes red: arrival order comes back.
- `blast-hard`: the hard predicate is never true. The blast case goes red.
- `blast-tip`: an entry that conflicts with the tip is never left out. The batch case goes red.

Fix revert through the tracked driver: `mutant_run.py --probe --diff 67722f94e4...HEAD --mutant 'tools/audit/seat/merge_train.py:5656 LINE_REVERT' --cmd 'python3 tools/audit/seat/merge_train.py --self-test'`. Result: `PROOF tools/audit/seat/merge_train.py:5656 LINE_REVERT: killed by tools/audit/seat/merge_train.py, which the diff changed; green on the head and on an inert edit`.

## Null control

- Blast fixture (`_blast_cases` "null"): heads that share no file drain in the same order, and as the same single batch, as a Train with no blast read. Tried on three arrival orders.
- Replay fixture (`_blast_replay_cases` "replay-null"): no PR shares a file, so the blast sequence equals the realized one ([#1, #2]) and the counts are equal (0 and 0).
- The dependents term is the only one that can reorder heads which share no file. The fixture sets it equal.
- Driver null in the BLAST case: `conflicts` (GitHub's driver-free merge) leaves `v.json` conflicted for the #5 x #6 pair, which the ledgermerge driver resolves.
- An unread world gives `BLAST unread` and arrival order.
- The 944 existing and new self-test checks pass at the head with no blast read injected (`_self_test` pins `Train._blast_live` to None for every older fixture).

## Figures

- `python3 tools/audit/seat/merge_train.py --self-test`: 944 checks, 0 failed.
- `python3 tools/audit/seat/merge_train.py blast-replay --since 2026-12-12T00:00:00Z --until 2026-12-12T20:18:03Z --watch 4154,4179,4224,4222` at origin/main 67722f94e4 found 18 main moves. Per PR, re-merges and lost merge verdicts, old order then blast order:
  - #4154 (head 45579077): 1 re-merge and 1 lost verdict under the old order; 1 and 1 under the blast order.
  - #4179 (head d5f41cff): 1 and 1, then 1 and 1.
  - #4224 (head 383de318): 2 and 2, then 1 and 1.
  - #4222 (head ea271c3c): 2 and 2, then 1 and 1.
  - Totals: 6 re-merges and 6 lost verdicts under the old order; 4 and 4 under the blast order.
  - Rules (`blast_replay`'s docstring): a re-merge is a move that adds a path to the set GitHub's merge of the PR's head leaves conflicted. It is lost when a merge verdict was committed by then and a path is not a claim file (`dirty_repair`).
  - Readiness is relaxed to "a merge verdict was committed by the slot". A merged PR keeps its merged head as its content. The blast set covers the window's merged PRs plus the watched ones, not every open PR.
- Calibration: on 2026-12-12 up to 20:18:03Z the PRs' heads absorbed main 3 times (#4154), 6 (#4179), 3 (#4224) and 4 (#4222). Rule: first-parent commits of `refs/pull/<n>/head` whose second parent is on origin/main, committer time in the window (the loop over `git log --first-parent --format='%H %ct %P' -n 60 refs/pull/<n>/head`). The model counts only the forced, order-attributable absorbs, 6 of those 16. The rest are seat absorbs of clean heads and repeated CI-autofix absorbs, which no order removes.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED, no budget changed.
- `python3 tests/closure.py select --diff 67722f94e4`: `MODE: SCOPED -- 2 script(s) run`; `tests/doc_claims.py` passed (ALL 473 checks PASSED); `tests/entities.py` (ALL 3073 ENTITY CHECKS PASSED), `tests/closure.py selftest` (ALL 118 closure shrink pins PASSED), `tests/layout.py` and `tests/harness_headers.py` ok. `tests/env_drift.py --claims-only origin/main` is red locally only because origin/main moved to cd983524fb after the base (#4159 changed `tests/golden/config_flow.json` and a claim file). The branch touches neither claim file, and `python3 tests/env_drift.py --claims-only 67722f94e4` prints `claims hygiene: 67722f94e4f809e1cd3de5413ab5781a52310de7 ok`.
- Vacuous probe (`proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

## Red checks

none

## Forward-carry

none

## Friction

- brief-closure-check: unclear: the brief asks for `python3 tests/closure.py check`, but that subcommand requires `--in-dir` (a recording directory) and exits 2 with a usage line without one. No tracked file was added and `tests/closures.json` is unchanged; `closure.py select` gave the scope above. Carry: dismissed: the brief text, not a tree defect; the scope check ran.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
