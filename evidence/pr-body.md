R11-CARRY-MERGE-TRAIN part 1 of 3: carries 0-4, built in the shape of the approved design (design/R11-CARRY-MERGE-TRAIN at f94315c18c, `Design review: approve` at 2f0ae238c7). Carry 3 lets the train batch a head whose only budget change is `tests/structure_budgets.json` with no cap up (design part A, budget arm). Carry 1 (i) makes the tick's `RED:` name only the reds `classify` keeps (part B). Carry 0 adds the benchmark's forced-serial null arm and its planted positive control (part D, bench half; the GREEN-instant recorder is carry 9, part 2). Carry 2 is built: `tools/ci/gate.py` `refresh` no longer re-runs a green gate that started at or after its own run's event (part C). The design's build condition is met because the count is above zero. Carry 4 is an owner ruling, recorded as pending below.

## Head

`fd36affc745570082fae6fc7cb1caf0099d406c5` merges main `7c9ffb6` into the previous head: an automatic merge by the orchestrator, no resolution. The reviewed code is unchanged.

`37b30d5df7df2193e38c751f5170b9e8649337d5` is this PR's head, unchanged: its code was already in it and main merged cleanly, so the orchestrator's script set this body without a push.

53973dc6c5a6cd293496a273a15f61580fac163d, merge base 95e30c6d40, measured with origin/main at 5b5d86ff38, 2026-12-02T19:23Z (date -u). `git merge-tree --write-tree origin/main HEAD` reports no conflict, so main is not merged in (fixer.md step 6).

## Mutation proof

Each mutant was applied to the head by `$HOME/mut/mut.sh` (python string replace, run the self-test, restore). The failing check names follow.
- A, raise (the null-control arm): delete `if self.raise_hold(pr, h, files)[0]: return frozenset()` in `Train.structure_measured`. `merge_train.py --self-test`: `FAIL structure-budget batching null: the same file with a cap up stays serial: budget (raise_hold reads the raise)`. 1 of 859 failed.
- A, measured passed: `mf.file_class(f, graders, measured)` reverted to `mf.file_class(f, graders)` in `Train.admit`, which is the base's line and so also the failing-first run. Two checks fail: `FAIL structure-budget batching: a head whose only budget change lowers a structure cap joins the batch ...` and `FAIL structure-budget batching planted pair: ...`. 2 of 858 failed.
- A, selection: drop `or not self.structure_reaches(m[0], files)`. `FAIL structure-budget batching null: where the gate's selection would not run structure.py over the merge, a lowered structure cap stays serial: budget`. 1 of 859 failed.
- B, filter: `kept = self._red.get(n, red) if runs is not None else red` becomes `kept = red`, which is the base's reading. `orchestrator_tick.py --self-test`: `FAIL carry 9 one_pr: WAIT clears the red: the state line reads RUN:gate (carry 1 (i): RED names only the reds classify keeps)`. 1 of 398 failed.
- D, serial filter: delete `if r["pr"] not in serial: continue` in `forced_serial_null`. `merge_throughput.py --self-test`: `FAIL carry 0 bench forced-serial null: the train's serial entries split by parity read retired, the fast batched entries left out: got (20, 'proposal into P750 and P754')`.
- D, planted gain: the gain line becomes `pass`. `FAIL carry 0 bench forced-serial positive control: a planted 30% chain gain over the same entries reads a proposal: got 'retire the chains'`.
- D, parity split: every row labelled `train`. Two checks fail: the positive control, and `carry 0 bench forced-serial: entries the train batched stay out of the null arm`.
- C, time test: `if event_at and (g[0].get("started_at") or "") >= event_at:` becomes `if False:`. `gate.py --self-test`: `FAIL refresh, carry 2: a gate started after this run's event is not re-run` and `FAIL refresh, carry 2: null: a gate started at the event's own second is not re-run`. 2 of 142 failed. With `>=` changed to `>`, only the second of those two fails.

## Null control

- A: the null arms run in the same self-test. (1) The same file with a cap up stays `#1 serial: budget`. (2) A second budget file beside a lowered structure cap stays `serial: budget`. (3) A main whose closure table no longer selects structure.py for the budget file stays `serial: budget`. The planted pair is a lowered cap (`{"units": 1}`) beside another entry's growth (`units/b`). Each is green alone (one unit at cap 1; two units at cap 2). Together they redden the combined proof: `#2 dropped to serial: the proof is red at policy-docs`, and only #1 merges. The stub's cap is the min of `cap.txt` and the `units` leaf of `tests/structure_budgets.json`, which models structure.py reading its own budget. That is a fixture choice, and the fixture says so.
- B: `RED keeps it (null control)` and `an unread classify keeps it` both still read `RED:gate`.
- D: the forced-serial null reads `retire the chains`, and the planted 30 % gain over the same entries reads `proposal into P750 and P754`. That is the brief's stated null control: the benchmark shows no gain when the train is forced serial.

## Figures

- Merged PRs and how the train's admission routes them, by file class, v10.0.0..merge base: `python3 dev/audit/harnesses/budget_share.py . v10.0.0 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc`. It prints 302 merges; 180 serial by file class; 18 serial for the budget class alone; of those, 10 change only `tests/structure_budgets.json` with no cap up (#4009 #3970 #3883 #3863 #3838 #3877 #3737 #3662 #3685 #3593).
- Control at the design's base: `python3 dev/audit/harnesses/budget_share.py . v10.0.0 6aee1e5b9277ca4291223fa50a1e3fd9221d8072` prints 301 / 179 / 17 / 9, design M1 exactly. The one PR between the two bases, #4009, is itself structure-only. The harness's `--self-test` classifies 5 planted rows, among them a raised cap and a second budget file, and none of those reads structure-only.
- Carry 3 cost test: at design M3's 58 min median per first-attempt pull_request CI pass, 10 serial entries cost at most 9.7 h of serial landing over the window. The standing cost is nil: no new CI job, because the batch proof already selects structure.py through `structure_reaches`.
- Carry 2's build condition, counting re-runs by attribution: `python3 dev/audit/harnesses/refresh_covering_reruns.py --repo tvofi/heatpump_optimizer --since 2026-11-28T16:43:18Z --until 2026-12-02T14:17:31Z`. The window is the one design M2's newest 1000 runs span. The harness read 869 pull_request and pull_request_review runs and 1247 `cancel-superseded` logs (41 unreadable). It prints `refresh re-runs: covering=4 stale=299 gate-unread=0`, attributing each re-run by the `RERUN run <id> gate job <job>` line `refresh` writes. That separates `refresh`'s re-runs from the sweep's and the bot dispatches', which design note n2 asks for. The harness's `--self-test` covers a gate started before the event (stale) and one started after it (covering). The 4 covering re-runs, each as refreshing run -> re-run gate job (that gate's start): 46220318846->46218883481(141227546008) 46220318846->46218884299(141227549206) 46192549674->46192548339(141142078668) 46192549674->46192548339(141162874146).
- `python3 tools/audit/archscore/score.py --diff 95e30c6d40` prints `Architecture score: dS +0.0000 NULL`.
- Self-tests at the head: `python3 tools/audit/seat/merge_train.py --self-test` prints 859 checks, 0 failed. `python3 tools/audit/seat/orchestrator_tick.py --self-test` prints 398 checks, 0 failed. `python3 tools/audit/merge_throughput.py --self-test` passes.
- Gate scope: `tests/closure.py select --diff 95e30c6d40` reads `MODE: FULL` (reason: `tools/ci/gate.py changes the gate itself`), so CI runs every script. Before the gate.py commit the same command read `MODE: SCOPED -- 2 script(s) run`, and both pass at the head: `tests/doc_claims.py` (ALL 449 checks PASSED) and `tests/entities.py` (ALL 2851 ENTITY CHECKS PASSED). `python3 tools/ci/gate.py --self-test` prints 142 checks, 0 failed. `python3 tests/structure.py` prints STRUCTURE RATCHET PASSED. `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD` fails its target row, `FAIL target nonproduction_merges 453 <= 430 + band 5 (296 merge(s) past anchor b3831ff64eca, 48 down per 290)` with origin/main at 5b5d86ff38; see `## Red checks`.
- Each design-dismissed carry was checked against this base with `git merge-base --is-ancestor <sha> HEAD`: a9ff592964, 6c4c5addcf and d198277611 are all ancestors.

## Red checks

- `governance / policy-docs`, at its machinery ratchet step (predicted by `prepr.sh`'s `machinery ratchet` step): `FAIL target nonproduction_merges 453 <= 430 + band 5` against origin/main 5b5d86ff38. Inherited from main, not caused by this diff: `machinery_ratchet.py --check --base 95e30c6d40 --head HEAD` run in a checkout of 95e30c6d40 itself (no branch commit present) prints `FAIL target nonproduction_merges 454 <= 430 + band 5` and exits 1, and this diff changes only tools/, dev/audit/harnesses/ and tests/closures.json, none of which is a merge. It is cleared by PR #4012's re-anchor of `machinery_target_budgets.json` at 95e30c6d40 (cap 454), not by anything in this branch. Cheaper detector: none is owed, since the red is main's target state; `prepr.sh` already runs this step locally and predicted it before the handoff.

## Forward-carry

- Carry 1 (ii) (`gate_busy` builds an empty `Busy` from made-up runs) and (iii) (refusal only at run time): fixed at base a9ff592964 (`gate_busy` returns None on an unread listing; `blind_sites` refuses the direct spellings at self-test time), an ancestor of this head. Carry: dismissed: fixed at base a9ff592964
- Carry 4, the carry 6 (ii) hold at the workflow-side re-runs and dispatches (`tools/ci/gate.py`'s gate-job re-run; `tests.yml` and `merge-main.yml` running `gh workflow run ci.yml` after a bot commit). The ruling is owed by the owner and is pending owner confirmation. The design's recommended answer, which this PR does not act on: the hold does not reach the Actions sites. They re-run a PR's own head after its own event and read no roster, and `ci_pause.py` `hold` needs the roster's tiers. Nothing is built. Carry: R11-CARRY-MERGE-TRAIN
- Carry 9, the recorder of GREEN instants that carry 0's benchmark reads, is part 2 of this group: this part adds only the null arm the benchmark's decision rule is run through. The benchmark itself runs on the host holding the train log, never in a cloud seat. Carry: R11-CARRY-MERGE-TRAIN

## Friction

none

