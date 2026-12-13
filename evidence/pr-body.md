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

`8ba549d547e23cf2f9fb2f69db964e1b94dc1f05` merges the authored code head `f58f6025df93042cf9e22f0c97d542bb43c52314`.

`3651bf71b4e88186c49ae8618646370b6954eec0` merges the authored code head `f58f6025df93042cf9e22f0c97d542bb43c52314`.

`f58f6025df93042cf9e22f0c97d542bb43c52314` (repair seat, measured 2026-12-13T01:19Z at origin/main `884ac91c80`) adds one commit to `6faf95b81c`, which merges origin/main `884ac91c80` into the previous head `0e1a0f0e09` (no conflict). Evidence for both items: `refs/heads/handoff-wip/r11-hotfix-ci-predict-agreement-selftest` at `fea46bcf`, BLOCKED.md.
- Item A: `.github/workflows/governance.yml`, the wave-script job's "Restore the check source from the base commit" pathspec list gains `tools/audit/seat/churn_guard.py`, `tools/audit/seat/churn_guard_selftest.py` and `tools/audit/seat/review_carry.py`, beside `merge_train.py`.
- Item B: the merge-subject grammar has one definition, `topic_grammar.MERGE_SUBJECT` (`tools/audit/seat/topic_grammar.py`, the module already owning how a PR head's topic joins records, and already in both readers' closures through `roster_lib`). `merge_train.blast_replay` and `round_metrics.merge_rows` read it at call time; each one's own copy is deleted. No `agreement.mjs` registration was added.

`0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4261.md`. The authored code head is `deeb0cdde28b5bbe2ff1f65873451db29c10b965`.

`30a99ab13b28212ef3303daf430f314b001820e5` merges origin/main `cd983524fb` into the authored code head `deeb0cdde28b5bbe2ff1f65873451db29c10b965` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`deeb0cdde28b5bbe2ff1f65873451db29c10b965` on base `67722f94e4` (origin/main at the time of the run), measured 2026-12-12.

## Mutation proof

Four source mutants live in the self-test (`_blast_self_test`). Each loads `merge_train.py` with one marked line replaced, then runs the cases through that module. Each one turns the case named for it red:
- `blast-fence` (fence): the blast key moved outside the tier tuple. The fence case goes red: a priority or critical-path #1 no longer drains first.
- `blast-fence` (drop): the blast term dropped. The order case goes red: arrival order comes back.
- `blast-hard`: the hard predicate is never true. The blast case goes red.
- `blast-tip`: an entry that conflicts with the tip is never left out. The batch case goes red.

Fix revert through the tracked driver: `mutant_run.py --probe --diff 67722f94e4...HEAD --mutant 'tools/audit/seat/merge_train.py:5656 LINE_REVERT' --cmd 'python3 tools/audit/seat/merge_train.py --self-test'`. Result: `PROOF tools/audit/seat/merge_train.py:5656 LINE_REVERT: killed by tools/audit/seat/merge_train.py, which the diff changed; green on the head and on an inert edit`.

Repair (item B), both through the tracked driver with a spec mutant that puts each reader's own copy of the pattern back in place of the owner's (the two-copy state the agreement lane refused):
- `mutant_run.py --probe --diff 6faf95b81c...HEAD --spec rm.json --cmd 'python3 -I tools/audit/seat/round_metrics.py --self-test --no-mutants'` (`round_metrics.py` `m = topic_grammar.MERGE_SUBJECT.match(subj)` -> `m = re.compile(<the pattern>).match(subj)`): `PROOF rm-own-copy: killed by tools/audit/seat/round_metrics.py, which the diff changed; green on the head and on an inert edit`. By hand, the one red is `merges: the subject grammar is topic_grammar's, shared with merge_train: ...`.
- `mutant_run.py --probe --diff 6faf95b81c...HEAD --spec mt.json --cmd 'python3 tools/audit/seat/merge_train.py --self-test'` (the same edit on `blast_replay`'s `mm = ...` line): `PROOF mt-own-copy: killed by tools/audit/seat/merge_train.py, which the diff changed; green on the head and on an inert edit`. By hand: `945 checks, 1 failed`, the one red `BLAST replay subject: ...`.
- Item A has no mutable line of its own; its check is `agreement_py.py --restore` under Null control.

## Null control

- Blast fixture (`_blast_cases` "null"): heads that share no file drain in the same order, and as the same single batch, as a Train with no blast read. Tried on three arrival orders.
- Replay fixture (`_blast_replay_cases` "replay-null"): no PR shares a file, so the blast sequence equals the realized one ([#1, #2]) and the counts are equal (0 and 0).
- The dependents term is the only one that can reorder heads which share no file. The fixture sets it equal.
- Driver null in the BLAST case: `conflicts` (GitHub's driver-free merge) leaves `v.json` conflicted for the #5 x #6 pair, which the ledgermerge driver resolves.
- An unread world gives `BLAST unread` and arrival order.
- The 944 existing and new self-test checks pass at the head with no blast read injected (`_self_test` pins `Train._blast_live` to None for every older fixture).

- Item A: `python3 -I tools/policy/agreement_py.py --restore` at `6faf95b81c`: `28 closure file(s), 25 covered by the wave-script restore list, 3 missing` (the three files above); at the head: `28 closure file(s), 28 covered ..., 0 missing`.
- Item B: `python3 -I tools/policy/agreement_py.py --run` at `6faf95b81c` with item A's hunk applied alone: `RESULT divergent=0 unregistered=1 dead=0 refused=0`, `AGREEMENT REFUSED`; at the head: `RESULT divergent=0 unregistered=0 dead=0 refused=0`, `AGREEMENT ok`.
- `python3 tools/pr/ci_predict.py --self-test` at `6faf95b81c`: `5 failed`; at the head: `0 failed` This is the `governance / instrument-self-tests` red at `0e1a0f0e`, outside `merge_train.py owed-reds`, so `## Red checks` names none.
- Each reader's new check also asserts its unpatched read: the owner's own pattern gives `round_metrics` the heads `fix/g-b-p2`, `fix/other`, and `blast_replay` PR moves `[1, 2]` (the existing `replay-null` case).

## Figures

- `python3 tools/audit/seat/merge_train.py --self-test` at the repair head: 945 checks, 0 failed (944 before plus `BLAST replay subject`).
- `python3 -I tools/audit/seat/round_metrics.py --self-test` at the repair head: `round_metrics self-test: ok (with mutants)`; `python3 tools/audit/seat/topic_grammar.py --self-test`: `ok`, with the new `MERGE_SUBJECT` case (six subjects: two match, four do not).
- `python3 tests/mutation_table.py --pin-killed --base origin/main` at the repair head: `PIN KILLED: nothing to pin` (the diff touches no production file).
- `python3 tools/audit/seat/merge_train.py blast-replay --since 2026-12-12T00:00:00Z --until 2026-12-12T20:18:03Z --watch 4154,4179,4224,4222` at origin/main 67722f94e4 found 18 main moves. Per PR, re-merges and lost merge verdicts, old order then blast order:
  - #4154 (head 45579077): 1 re-merge and 1 lost verdict under the old order; 1 and 1 under the blast order.
  - #4179 (head d5f41cff): 1 and 1, then 1 and 1.
  - #4224 (head 383de318): 2 and 2, then 1 and 1.
  - #4222 (head ea271c3c): 2 and 2, then 1 and 1.
  - Totals: 6 re-merges and 6 lost verdicts under the old order; 4 and 4 under the blast order.
  - Rules (`blast_replay`'s docstring): a re-merge is a move that adds a path to the set GitHub's merge of the PR's head leaves conflicted. It is lost when a merge verdict was committed by then and a path is not a claim file (`dirty_repair`).
  - Readiness is relaxed to "a merge verdict was committed by the slot". A merged PR keeps its merged head as its content. The blast set covers the window's merged PRs plus the watched ones, not every open PR.
- Calibration: on 2026-12-12 up to 20:18:03Z the PRs' heads absorbed main 3 times (#4154), 6 (#4179), 3 (#4224) and 4 (#4222). Rule: first-parent commits of `refs/pull/<n>/head` whose second parent is on origin/main, committer time in the window (the loop over `git log --first-parent --format='%H %ct %P' -n 60 refs/pull/<n>/head`). The model counts only the forced, order-attributable absorbs, 6 of those 16. The rest are seat absorbs of clean heads and repeated CI-autofix absorbs, which no order removes.
- `python3 tests/structure.py` at the repair head: STRUCTURE RATCHET PASSED, no budget changed.
- `python3 tests/closure.py select --diff 884ac91c80` at the repair head: `MODE: SCOPED -- 3 script(s) run, 38 scoped out` (`tests/doc_claims.py`, `tests/entities.py`, `tests/harness_headers.py`). `GATE_SCOPE=auto ./tests/run.sh`: `6 TEST SCRIPT(S) PASSED; 37 SCOPED OUT AND NOT RUN`; `tests/entities.py` ALL 3074 ENTITY CHECKS PASSED, `tests/doc_claims.py` ALL 473 checks PASSED, `tests/harness_headers.py` ALL 112 HARNESS HEADER CHECKS PASSED, `tests/closure.py selftest` ALL 118 closure shrink pins PASSED, `tests/layout.py` and `tests/env_drift.py --claims-only origin/main` ok. `tests/closures.json` is unchanged: no file joins either reader's closure (`topic_grammar.py` was in both through `roster_lib`).
- The blast-replay and calibration figures above were measured at `deeb0cdd`; the repair changes `blast_replay`'s subject read to the same pattern from its owner, not its rules, and they were not re-taken.
- Vacuous probe (`proto/vacuous-probe`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

## Red checks

- `code-scanning alert 74 (py/redos)`: main's own, open on main (9352f485) and on every open pull request's merge ref. It flags `_SP_ONLY_SLOTS` at tests/features_surface.py:3213, introduced by #4222 (d1ba9b9e, 2026-12-10); this pull request does not touch that file. Its fix is group R11-HOTFIX-CODEQL-REDOS-74 (owner order 2026-12-12). Cheaper detector: CodeQL on the pull request that introduced the pattern (#4222); that cause is the hotfix group's to record, and nothing in this diff can detect or clear it.

## Forward-carry

none

## Friction

- seat-identity: unclear: the repair seat's fire text pins `git config user.name hpo-fixer`, its PROMPT.md standing terms name `tvofi`; the commit is authored `hpo-fixer` per the fire text, pending owner confirmation. Carry: dismissed: dispatch text disagreement, no tree defect; the author is the PR's App at push.
- brief-closure-check: unclear: the brief (and the 4261 repair brief, again) asks for `python3 tests/closure.py check`, but that subcommand requires `--in-dir` (a recording directory) and exits 2 with a usage line without one. No tracked file was added and `tests/closures.json` is unchanged; `closure.py select` gave the scope above. Carry: dismissed: the brief text, not a tree defect; the scope check ran.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none


