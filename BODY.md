R11-TRAIN-THROUGHPUT-P2, owner order (tvofi 2026-12-12, "start that half"): the blast-rank train order in `tools/audit/seat/merge_train.py`. It implements carry items 8ffdacdb and 8f089ac0 (from r11-ci-mergemain-verdict-safe, #4257), which carried the order and the off-tree prototype. The rule is ported, not vendored. The group's other carries stay unbuilt and open.

What changed:
- `Train.drain_order` keeps its tier tuple as the outer key (priority, front or roster hotfix first, then outside or critical path). Inside a tier it now orders by `blast_key` before arrival. The key counts hard blast over ready and near-ready PRs, then hard blast over all open PRs, then soft overlap, then roster dependents unblocked.
- `blast_sets` computes HARD as the open PRs that merge clean onto main but conflict on main+A. It uses `git merge-tree --write-tree` with this clone's claimnotes and ledgermerge drivers, through `BlastOracle`.
- `Train.blast_world` builds the world from one `gh pr list`, one `ls-remote` and one fetch by sha.
  - Readers reused: `churn_guard.parse_verdict`, `review_carry.classify`, `record_pr` and `churn_guard.standing` (which applies `roster_lib.dispatch_rank`).
  - A record PR is never ranked, and neither is a PR that already conflicts with main.
- `Train.drain_batches` (called from `queue_take`) walks the order onto main+A1+A2... (`blast_batch`). An entry that conflicts with the accumulated tip is logged `BLAST LEFT` and becomes the next batch.
- An entry that conflicts with main itself conflicts with every tip, so `drain_batches` does not walk it. It keeps its tier place in the first batch rather than moving behind lower tiers (the verdict's finding at 8ba549d5).
- A failed read is logged `BLAST unread` and falls back to today's arrival order in one batch.
- `blast-replay` (read-only) is the control below.

## Head

`a942a61ef68b81f1efb9ac9533cf6bd33bc61778` (repair seat for `blocked 63d4de32 introduced-red`, measured 2026-12-13T08:55Z to 09:30Z at origin/main `d6c5338c25`) adds four commits to the PR's live head `94dd0c9f4a70284f5f54b96062be6a237ed7fc52`. The dispatch named `63d4de32`; REST `pulls/4261` gave `94dd0c9f` before work started, `github-actions[bot]`'s `ci: merge main` of origin/main `d6c5338c25` into `63d4de32`. `git merge-tree --write-tree origin/main HEAD` exits 0, so origin/main was not merged again.
- `17ba48cb`: `tools/audit/seat/loop_ledger.py`'s `gate_reds` cause reads `topic_grammar.MERGE_SUBJECT` (the block's third reader), with a self-test check that swaps the owner's pattern for a variant and requires the cause to follow it.
- `81fd8e3a`: `tests/structure_budgets.json` back to origin/main's file (`class_excess_loc` 16804 at `f5c94d30`); see Figures.
- `7c051651`: an in-tree mutant `own subject copy` in `loop_ledger.py`'s `MUTANTS`, killed by that check.
- `a942a61e`: the self-test's variant pattern becomes its own literal, `^Merged #(\d+) into (\S+)`. At `7c051651` it repeated `merge_train`'s `^Merge PR #(\d+) from (\S+)`, and the agreement lane read one grammar in two files: `python3 -I tools/policy/agreement_py.py --run` gave `unregistered=1` at `7c051651` and `unregistered=0`, `AGREEMENT ok` at the head; `python3 tools/pr/ci_predict.py --self-test` (step `ci-predictor`) gave `ci_predict self-test: 5 failed` at `7c051651` and `0 failed` at the head.

`63d4de3282c864a1f18aaa03d788ab1997ceac92` merges the authored code head `f351a6f352d17391fd8335a98ce482430c6de781`.

`8c2bbc25fac17d33b7365e0dfe2859dca3e66431` (the repair seat for verdict/4261, measured 2026-12-13T05:43Z to 07:50Z at origin/main `0670a3b6a6`) adds three commits to the PR's live head `8ba549d547e23cf2f9fb2f69db964e1b94dc1f05`. The live head was confirmed by REST `pulls/4261` before the work started. `git merge-tree --write-tree origin/main HEAD` exits 0, so origin/main was not merged in.
- `0915e33a29`: adds `_blast_cases` fixtures that kill the eight rules the verdict found unpinned, and the `drain_batches` change for the verdict's finding (below).
- `5ec095c3fd`: the instrument page's sentence for that change.
- `8c2bbc25fa`: `tools/audit/seat/churn_guard.py` and `churn_guard_selftest.py` join `tests/entities.py`'s recorded closure (`tests/closure.py`'s INERT exceptions plus `tests/closures.json`). This repairs the `tests / closures` red under Red checks.
The mutant table, the self-test count and the instrument self-tests below were measured at `5ec095c3fd`. `8c2bbc25fa` changes only `tests/closure.py` and `tests/closures.json`, which none of them reads.

`8ba549d547e23cf2f9fb2f69db964e1b94dc1f05` merges the authored code head `f58f6025df93042cf9e22f0c97d542bb43c52314`.

`3651bf71b4e88186c49ae8618646370b6954eec0` merges the authored code head `f58f6025df93042cf9e22f0c97d542bb43c52314`.

`f58f6025df93042cf9e22f0c97d542bb43c52314` (repair seat, measured 2026-12-13T01:19Z at origin/main `884ac91c80`) adds one commit to `6faf95b81c`, which merges origin/main `884ac91c80` into the previous head `0e1a0f0e09` (no conflict). Evidence for both items: `refs/heads/handoff-wip/r11-hotfix-ci-predict-agreement-selftest` at `fea46bcf`, BLOCKED.md.
- Item A: `.github/workflows/governance.yml`, the wave-script job's "Restore the check source from the base commit" pathspec list gains `tools/audit/seat/churn_guard.py`, `tools/audit/seat/churn_guard_selftest.py` and `tools/audit/seat/review_carry.py`, beside `merge_train.py`.
- Item B: the merge-subject grammar has one definition, `topic_grammar.MERGE_SUBJECT` (`tools/audit/seat/topic_grammar.py`, the module already owning how a PR head's topic joins records, and already in both readers' closures through `roster_lib`). `merge_train.blast_replay` and `round_metrics.merge_rows` read it at call time; each one's own copy is deleted. No `agreement.mjs` registration was added.

`0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1` adds one commit to the previous head, containing only this PR's own row, `dev/programme/delivery/4261.md`. The authored code head is `deeb0cdde28b5bbe2ff1f65873451db29c10b965`.

`30a99ab13b28212ef3303daf430f314b001820e5` merges origin/main `cd983524fb` into the authored code head `deeb0cdde28b5bbe2ff1f65873451db29c10b965` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below).

`deeb0cdde28b5bbe2ff1f65873451db29c10b965` on base `67722f94e4` (origin/main at the time of the run), measured 2026-12-12.

## Mutation proof

Answer to `blocked 8ba549d5 mutation-vacuous`. I ran the reviewer's driver at `5ec095c3fd`: `python3 tools/audit/seat/mutant_run.py --spec mutants.json --cmd 'python3 tools/audit/seat/merge_train.py --self-test'`. `mutants.json` is the verdict's `evidence/mutants.json` (all 10 mutants) plus `blast-base`, which reverts this repair's `drain_batches` filter. Per-mutant timeout 258 s.

| mutant | result | the self-test check that goes red |
|---|---|---|
| NULL | SURVIVED | none (the null control) |
| key-ready-term | KILLED | `BLAST states` (#1's first key term is 1 and 2 over the near/ready verdict sets) and `BLAST key` |
| near-at-head | KILLED | `BLAST states`: a `merge` verdict at #2's live head reads near |
| near-not-merge | KILLED | `BLAST states`: a `blocked` verdict at #3's live head stays open |
| hard-no-clean | KILLED | `BLAST base`: #9 conflicts with main2, so it is soft to #7, never hard |
| cands-no-record | KILLED | `BLAST base`: the record PR #10 keeps `(inf,)` |
| cands-no-mainclean | KILLED | `BLAST base`: #9 keeps `(inf,)` and is not in `inter` |
| deps-sign | KILLED | `BLAST key`: with hard and soft equal, more dependents ranks first |
| soft-drop | KILLED | `BLAST key`: with hard equal, less soft overlap ranks first |
| batches-revert | KILLED | `BLAST batch` / `BLAST queue_take` (already killed at 8ba549d5) |
| onto-fail-clean | KILLED | `BLAST onto`: merge-tree exit 128 with a 40-hex first line raises; exit 1 is the conflict |
| blast-base | KILLED | `BLAST base batch`: a priority #9 that conflicts with main stays first in batch 1 (`[[9, 7]]`) |

Result: 11 of 11 killed, and the null survived. `blast-base` is also an in-tree mutant in `_blast_self_test` (`walk_all`, owed `base-batch`), and its self-test line reports red.

The `review_carry.classify` path is driven by `BLAST near carry`. It calls `Train._near` directly with a `merge` verdict at an older head and a stub `review_carry`: CARRY gives near; REVIEW, a raise or no verdict ref gives open. In the world fixture the stub's `ls-remote` answers `refs/heads/verdict/<n>` with real verdict commits in the throwaway repository, so `churn_guard.parse_verdict` runs on their subjects.

Before this repair, at 8ba549d5:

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

- This repair: the reviewer's NULL mutant survives at `5ec095c3fd` (table above). Every pre-existing `BLAST` case still passes, including "null", "order", "fence", "batch" and "take". The new fixtures add #9, #10 and main2 to the throwaway repository only for the new cases (`world(..., base=, verdicts=)`). Earlier cases still read `range(1, 9)` on the original main.
- The finding's change leaves every entry that merges clean onto main walked exactly as before. Only an entry for which `onto(main, head)` is None is affected, and the memoised oracle already asked that pair in `blast_world`.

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

This repair, at `a942a61ef68b81f1efb9ac9533cf6bd33bc61778` (self-test steps at `7c051651`, re-run where `a942a61e` reaches), origin/main `d6c5338c25`, 2026-12-13T09:10Z to 09:30Z:
- Readers of the deleted symbol: `grep -rn "round_metrics\.SUBJECT" --exclude-dir=.git .` at `94dd0c9f` printed one line, `tools/audit/seat/loop_ledger.py:340`; at the head it prints nothing. Readers of the owner, `grep -rn "MERGE_SUBJECT" tools/ tests/ --include=*.py` at the head: `merge_train.py` (`blast_replay`), `round_metrics.py` (`merge_rows`), `loop_ledger.py` (`gate_reds`), `topic_grammar.py` (the definition and its self-test), and `round_metrics_selftest.py`'s swap; each of the three readers' self-tests swaps the owner's pattern. The same grep also returns `tools/release/stamp.py` (`MERGE_SUBJECT_RE`) and `tests/delivery_status.py` (`MERGE_SUBJECT`): both are `^Merge pull request #(\d+)\b`, a number-only grammar that accepts any tail. They read a different shape from the owner/head grammar the deleted symbol held, and their readers never read the head; disposition under Friction.
- `python3 -I tools/audit/seat/loop_ledger.py --self-test`: at `94dd0c9f` exit 1, `AttributeError: module 'round_metrics' has no attribute 'SUBJECT'`; at the head `loop_ledger self-test: 0 failed`, including `mutant killed: own subject copy`. Control: with the cause line hand-edited to its own `re.compile` copy of the same pattern, `loop_ledger self-test: 1 failed` (the new check).
- Mutation proof: `mutant_run.py --probe --diff 94dd0c9f...HEAD --mutant 'tools/audit/seat/loop_ledger.py:341 LINE_REVERT' --cmd 'python3 -I tools/audit/seat/loop_ledger.py --self-test'`: `PROOF tools/audit/seat/loop_ledger.py:341 LINE_REVERT: killed by tools/audit/seat/loop_ledger.py, which the diff changed; green on the head and on an inert edit`. `mutant_run.py --diff 94dd0c9f...HEAD --cmd '<same>'`: `--list` draws 9 mutants, rc 0, no SURVIVED line (before `7c051651`, `SURVIVED loop_ledger.py:592 STMT_DEL`, the new check's deletion; that mutant is what `own subject copy` kills).
- `python3 tools/audit/seat/merge_train.py --self-test`: `merge_train self-test: 952 checks, 0 failed` (the previous figure 951 was one short, as the verdict's note measured).
- `python3 tools/ci/selftest_scope.py select --base origin/main`: `MODE: FULL -- every step runs (a gate file changed: ['.github/workflows/governance.yml'])`, 133 steps. I ran each step's `run:` script from `governance.yml` with `bash -eo pipefail` at `7c051651`: 127 passed. `ci-predictor` failed (`ci_predict self-test: 5 failed`, this repair's own literal, fixed by `a942a61e`: `0 failed` at the head). The five launch waiters (prepr, open-pr, pr-args, beatd, update-pr) read the job's `launch` step's files, so I ran their self-test commands directly at the head: `prepr.sh --self-test` `607 passed, 0 failed`; `beatd.py --self-test` `166 checks, 0 failed`; `open_pr.sh`, `update_pr.sh` and `pr_args.sh --self-test` each exit 0 (`pr_args self-test: 307 checks, 0 failed`). A first `pr_args.sh` run beside the other three gave `2 failed`, both `host_refusal` timing cases; run alone it gave `0 failed`, so that was concurrency on this host. After `a942a61e`, `loop_ledger.py --self-test` `0 failed` and `agreement_py.py --run` `AGREEMENT ok` were re-run; the change is one regex literal inside `loop_ledger.py`'s self-test, which no other step reads.
- `python3 tests/structure.py`: at `94dd0c9f` `FAIL class_excess_loc 16804 > 16801 (+3)`, `1 STRUCTURE BUDGET(S) BREACHED`; at the head `STRUCTURE RATCHET PASSED`. Cause: the bot merge summed one improvement twice. This branch's `f351a6f3` (16814 -> 16811) and main's `d02d7b9c` (16807 -> 16804) each recorded the same -3 of main's tree, and the ledger driver applied both. `git diff origin/main HEAD -- tests/structure_budgets.json` prints nothing at the head, so the PR moves no budget.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`. `topic_grammar.py` is already in `loop-ledger`'s read set in `tools/ci/selftest_closures.json`, so no closure moves.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.
- Vacuous probe (`proto/vacuous-probe`, base `d6c5338c25`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- `python3 tools/audit/seat/merge_train.py classify <head> --pr 4261`: `WAIT a942a61ef68b81f1efb9ac9533cf6bd33bc61778 pending: gate red: none` (no INTRODUCED line; no CI has run at this head, which reaches the pull request only through the relay).

Earlier repair, at `5ec095c3fd`, origin/main `0670a3b6a6`, 2026-12-13T05:43Z:
- `python3 tools/audit/seat/merge_train.py --self-test`: `merge_train self-test: 951 checks, 0 failed`. That is the 945 from before, plus six new `BLAST` checks (states, near carry, base, base batch, key, onto) and one in-tree mutant line (`blast-base`).
- Mutant driver: 11 of 11 killed, NULL survived (table under Mutation proof).
- `python3 -I tools/ci/selftest_scope.py select --base 8ba549d547`: `MODE: SCOPED -- 46 step(s) run`. I ran each selected step's `run:` script from `governance.yml` with `bash -eo pipefail`, and 41 passed. The other five (beatd, open-pr, pr-args, update-pr, prepr) are waiters on the job's `launch` step, so I ran their self-test commands directly: all five passed (`beatd`, `open_pr.sh`, `pr_args.sh`, `update_pr.sh` and `prepr.sh --self-test`, each exit 0). Against the merge base, the PR's own diff selects `MODE: FULL` (governance.yml changed), which is CI's.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.
- `python3 tests/closure.py no-copies` at the head: `COPY-CLAIMED: tests/debug_collect.py defines 'kept'`. This is inherited from the PR's base `884ac91c80`: main fixed it in `4bcd628c71`, and at origin/main the check prints `closure: no test file defines a symbol production also defines`. The PR does not touch either file, and CI's merge ref carries main's fix.
- `python3 tests/closure.py select --diff 884ac91c80`: `MODE: SCOPED -- 3 script(s) run, 38 scoped out` (unchanged). `GATE_SCOPE=auto ./tests/run.sh` at `5ec095c3fd`: `MODE: SCOPED -- 3 script(s) run, 38 scoped out`, `6 TEST SCRIPT(S) PASSED; 37 SCOPED OUT AND NOT RUN`, rc 0.
- At `8c2bbc25fa` the gate scope is `MODE: FULL -- every test script runs, nothing is scoped out`, because `tests/closure.py` is a gate file. That suite is CI's (fixer.md step 5), so it was not reproduced here. `python3 tests/structure.py` at `8c2bbc25fa`: STRUCTURE RATCHET PASSED.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.
- Vacuous probe (`proto/vacuous-probe`, `--head HEAD`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.

Before this repair:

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

- `tests / closures` (CI run 49064453578, at `8ba549d5`): `UNDER-SCOPED: tests/entities.py really reads 2 file(s) the committed closure does not list: tools/audit/seat/churn_guard.py, tools/audit/seat/churn_guard_selftest.py`. `closures-autofix` reported `skip-merge-failed`, so the repair did not happen. Repaired in this head by `./tests/derive_closures.sh --single tests/entities.py` (`./tests/derive_closures.sh --single tests/entities.py --out-dir D`, then `python3 tests/closure.py merge --in-dir D --partial --allow-failures`, which printed `updated 1 closure(s)`, `tests/entities.py 650 files`). The recording's one failed check was `every tracked file is either measured or deliberately classified [... churn_guard.py, churn_guard_selftest.py]`, which only this merge can satisfy, so the committed `rc` is the measured 1, as in `32e30f6f4d`. At `8c2bbc25fa`, `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 3074 ENTITY CHECKS PASSED`, exit 0, and the classification check that failed during recording now passes. Cheaper detector: prepr's closures step, which predicts this red. It was skipped under `PREPR_SKIP_CLOSURES=1` (owner ruling), and a single re-derive of `tests/entities.py` took 38 minutes here (06:15 to 06:53Z). No new detector was built; that skip is the standing cost the ruling accepts.
- `governance / env-matrix` (CI run 49064453578, at `8ba549d5`): the `pr` arm reported `MUTANTS: the entry point exited 1 on the corpus as it stands`, and the log truncates the first refusal. It does not reproduce from the tree. `node tools/policy/policy_lint_envmatrix.mjs <tree> <dir> <head>` exits 0 at `8ba549d5` and at `5ec095c3fd` alike, and the check is green on origin/main (`cf026a6036`). The finding: no cheaper detector exists for this red, because the local run of the same driver is that detector and it is green at both heads. CI at the new head is the authority.
- `code-scanning alert 74 (py/redos)`: main's own, open on main (9352f485) and on every open pull request's merge ref. It flags `_SP_ONLY_SLOTS` at tests/features_surface.py:3213, introduced by #4222 (d1ba9b9e, 2026-12-10); this pull request does not touch that file. Its fix is group R11-HOTFIX-CODEQL-REDOS-74 (owner order 2026-12-12). Cheaper detector: CodeQL on the pull request that introduced the pattern (#4222); that cause is the hotfix group's to record, and nothing in this diff can detect or clear it.

## Verdict finding

Block `blocked 63d4de32 introduced-red: governance / instrument-self-tests` (nonce c0c095f6): fixed in code. `loop_ledger.py`'s `gate_reds` cause read the deleted `round_metrics.SUBJECT`; it now reads `topic_grammar.MERGE_SUBJECT`, the same pattern from its one owner, imported at module level beside `round_metrics`. Of the verdict's two options I chose the self-test check: `reds: the merge-subject grammar is topic_grammar's, shared with round_metrics and merge_train` swaps `topic_grammar.MERGE_SUBJECT` for a variant and requires the cause to read unread, with the owner's own pattern reading `#41` as the null control, the same check `merge_train` (`replay-owner`) and `round_metrics_selftest.py` already carry. The in-tree mutant `own subject copy` (a reader with its own copy of the pattern) is killed by it, so deleting the check turns the self-test red. The enumeration of the deleted symbol's readers is in Figures.

Earlier finding (8ba549d5): Fixed in code, not by changing the page's sentence. A priority, front or hotfix entry that already conflicts with main used to land in the second batch, behind every lower tier. `Train.drain_batches` now walks only entries with `onto(main, head)` not None. An entry that conflicts with main keeps its place in the first batch, as it did before the blast rank, and the train repairs it there. The page now says so: "one conflicting with main itself is not walked and keeps its tier place in the first batch". Pinned by `BLAST base batch` and the in-tree and spec mutant `blast-base`.

## Forward-carry

none

## Friction

- seat-identity: unclear: the repair seat's fire text pins `git config user.name hpo-fixer`, its PROMPT.md standing terms name `tvofi`; the commit is authored `hpo-fixer` per the fire text, pending owner confirmation. Carry: dismissed: dispatch text disagreement, no tree defect; the author is the PR's App at push.
- brief-closure-check: unclear: the brief (and the 4261 repair brief, again) asks for `python3 tests/closure.py check`, but that subcommand requires `--in-dir` (a recording directory) and exits 2 with a usage line without one. No tracked file was added and `tests/closures.json` is unchanged; `closure.py select` gave the scope above. Carry: dismissed: the brief text, not a tree defect; the scope check ran.

- seam-number-only-merge-subject: unclear: `tools/release/stamp.py`'s `MERGE_SUBJECT_RE` and `tests/delivery_status.py`'s `MERGE_SUBJECT` are two copies of a number-only merge-subject pattern, distinct from `topic_grammar.MERGE_SUBJECT` (they accept an owner-less or any tail). Folding them into the owner would change what the stamp accepts, which this block does not reach. Carry: dismissed: a different grammar from the deleted symbol's, each pinned by its own script's checks; no reader of the owner/head grammar keeps a copy (grep in Figures).
- prepr-closures: cost: prepr ran with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` (owner ruling); no file joins a closure (Figures). Carry: dismissed: the ruling's standing skip, closures-autofix covers the pull request.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none



