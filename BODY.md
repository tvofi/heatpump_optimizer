Part B of the approved design of R11-CARRY-TOOLCHAIN (design/r11-carry-toolchain at 19ccdd8060, section 3 B, approved by design-verdict/r11-carry-toolchain at c33c356248; the shape is its parent design a37706d599 section 2 "Status"), carry da3c93c4 of R11-TOOLCHAIN-FRESHNESS: the product and machinery pair of `tools/ci/gate.py` `status` (built, #4083's base) gets its two readers.

- **Stamp rule 2 reads PRODUCT.** `tools/release/stamp.py` `product_runs` reduces each of HEAD's newest five ci.yml push runs to `status(jobs, "push")` over the listing `jobs_path` already fetches (`filter=latest`), in place of `gate_runs`' read of the `gate` job alone. A main red only in a machinery job (MACHINERY_JOBS: `tests / closures`, `tests / briefs`, ...; `gate` then red too) stamps; a red, skipped, cancelled or absent product job refuses, as an unread product of a completed run does (`product unread`). Green and red are final while the run still runs; an unread product in a running run is pending, so `wait_gate` keeps waiting on it. `gate.py` is loaded by path (`ci_gate`), so the stamp keeps no copy of either job set. `GATE_JOB` is deleted with its one reader.
- **The check flag.** `stamp.py --gate-check [SHA]` prints `stamp: gate-check <sha> run=<id> PRODUCT <v> MACHINERY <v>` per run (or `no ci.yml push run`, or `unread (<why>)`), writes nothing and exits 0 on every read; it runs before the `--bump/--title` requirement and takes no stamp hold. `main(argv, check)` takes the argument list and the check's entry (`gate_check_ref`, which resolves the ref through an injectable `run`), so the self-test drives the dispatch with no git and no network.
- **Scorecard A_prod and A_mach.** `scorecard.py` prints both beside A_gate over A's window (`concluded`, computed once in `report` and handed to `line_a` and `line_prod`): `run_pairs` applies the loaded `status` to each cached `jobs_<id>.json`, every job at its latest attempt (`latest_jobs`; the cache keeps no status, so a job with no conclusion is unfinished). A run concluded success is green in both without a listing, the shortcut the design's [dr11] requires to equal the function on the run's own listing (a skipped `governance / instrument-self-tests` included), which a self-test case asserts. A gate.py that does not load prints both lines `unread`.
- **Closure.** `tools/ci/selftest_closures.json`'s `scorecard` step is re-recorded (`python3 -I tools/ci/selftest_scope.py record --step scorecard`): it now reads `tools/ci/gate.py`, `ghapi.py`, `prelude.py`, `shards.py`. The stamp's self-test runs in `self-tests-outside-seat`, whose entry already holds `tools/ci/**`.

Roster carries (0-based, roster `handoff/audit-r11-roster`), re-measured at 7a0615c593: Carry 0 (PC-1113-10's addendum, the relay and train freshness refusal) is on main by #4117 (`git grep -c relay_fresh 7a0615c593 -- tools/audit/seat/cloud_relay.sh` 3), nothing here. Carry 5 (item da3c93c4, part B) is this pull request. Carry 3: part C, part D's pre-flight fetch, `add`'s usage line and merge_pr.sh's proceed-then-exit-1 are on main by #4117; merge_pr.sh's exit at UNSTABLE is answered on main (`tools/audit/seat/merge_pr.sh` `case "$st" in CLEAN|HAS_HOOKS|UNSTABLE) ;;`, marker `mut:unstable`); its no-copies arm is under Forward-carry. Carries 1, 2 and 4 are under Forward-carry.

Alternatives. (1) Keep rule 2 on the `gate` job and add a PRODUCT line beside it: lost, the design's rule 2 reads PRODUCT, and a red machinery job would still hold every release. (2) Copy MACHINERY_JOBS into stamp.py and scorecard.py: lost, two copies of the split drift from gate.py's one; both load it by path. (3) Add a `status` field to round_metrics' job cache: lost, the cache lists completed runs only, so a missing conclusion already means unfinished, and the producer and its self-test stay unchanged. (4) A scorecard path to gate.py by `parents[3]`: lost, the self-test's mutant copies run from a temp directory where it raises; `parent.parent.parent` never raises and the copy is handed the real path as an argument.

## Head

`ea486cce31a9426f321ecf366a2d5947021b1633`, one commit on `596978096bce2b0eea9cbbe47c2b6c6f658dd6a7`: `tools/ci/shards.py` READERS drops `tools/release/stamp.py`. Its one naming of the fast job (`tests / fast (3.14)`) was a rule-2 self-test fixture, removed here when rule 2 moved onto `gate.py`'s PRODUCT verdict, so the census listed a file that no longer names it and `governance / instrument-self-tests` went red (`FAIL #3902: every file naming the fast job is routed in READERS, and every READERS file names it: got ([], ['tools/release/stamp.py']), want ([], []))`. `python3 tools/ci/shards.py --self-test` prints `28 checks, 0 failed` at the head; null control: at 59697809, with the entry still listed, it prints `28 checks, 1 failed` on that check. On `git merge-tree --write-tree origin/main HEAD` (no conflict), `stamp.py` names the fast job nowhere and `shards.py` no longer lists it. Also at the head: `python3 -I tools/release/stamp.py --self-test` `RESULT stamp_self_test=pass`, `python3 -I tools/audit/seat/scorecard.py --self-test` `scorecard self-test: ok (with mutants)`, `python3 tools/ci/selftest_scope.py static` `133 gated step(s), 0 problem(s)`.

Before that, `69c9439a0946c9364efb3c996383017319f21ca7` merged origin/main `2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe` (2026-12-09) into the code head `4ad87d11e41a538c6d35f1644e0ad3e1cbf7f0bd` with no conflict. The figures below were measured at 4ad87d11 on merge base 7a0615c593. A stray ref, `refs/heads/handoff-wip/r11-toolchain-freshness-p2-new` at 69c9439a, was pushed by mistake by an earlier seat; the environment's git proxy refuses ref deletion (HTTP 403), so it stays for the relay to delete.

## Mutation proof

`python3 -I tools/audit/seat/mutant_run.py --probe --diff 7a0615c593...HEAD --spec <spec> --cmd 'python3 -I tools/release/stamp.py --self-test'`, the spec's four hand mutants of the added lines:

- `PROOF stamp product = machinery: killed by tools/release/stamp.py, which the diff changed; green on the head and on an inert edit` (`prod, mach = ci.status(` to `mach, prod = ci.status(`): red `part B: a push run red only in machinery (tests / closures, so gate red) stamps: PRODUCT green` and six more.
- `PROOF stamp rule 2 reads the gate job: ...` (the fix's revert in kind: PRODUCT and MACHINERY replaced by the `gate` job's conclusion): red on the same machinery-only case, the reason the fix states.
- `PROOF stamp unread read green: ...` (`prod == ci.GREEN` to `prod != ci.RED`): red `part B: a completed run whose product is unread is concluded, not green` and `part B null: an empty listing (no product job read) is not green`.
- `PROOF stamp unread run still running settles: ...` (`done = True`): red `part B: a product job still running in a running run is pending, not green, not settled`.

The drawn diff mutants, `python3 -I tools/audit/seat/mutant_run.py --diff 7a0615c593...HEAD --path <file> --cmd <its self-test> --max-mutants 80`: `tools/audit/seat/scorecard.py` (cmd `python3 -I tools/audit/seat/scorecard.py --self-test --no-mutants`) rc 0, no SURVIVED line. `tools/release/stamp.py` rc 1, 12 SURVIVED lines (`grep -c SURVIVED`), every one in the self-test's own code, none in a production function: 11 `STMT_DEL` of a part B `check(...)` call (an assertion deleted cannot fail its own run) and `LINE_REVERT` of the fixture `world`'s `jobs[rid]` to `jobs.get(rid, [])`, equivalent on the run ids the fixtures hold; the strict lookup is what kills the drawer's `CONST_SWAP` of those ids (41 to 42), which survived it at dd5b275c60.

Scorecard: its in-file mutant table (`scorecard_selftest.py` MUTANTS) gains five rows, each a temp copy that must fail its named case: `A_prod reads MACHINERY` (the pair index swapped), `A_prod shortcut off`, `A_prod unread guessed`, `latest attempt` (the sort reversed), `no conclusion unfinished`; `python3 -I tools/audit/seat/scorecard.py --self-test` prints `ok   mutant killed:` for all five and `scorecard self-test: ok (with mutants)`.

## Null control

- Stamp: a green product with a red job no class requires (`tests / nightly-ha`) stays green; a pre-umbrella HEAD is still read off its Tests run, green and red (`fallback` and `fallback null`); `--gate-check` on a pre-umbrella HEAD prints no pair. At live main 7a0615c593 the base's `tests_gate` and the head's agree: `(True, "ci.yml push run's gate for HEAD concluded ['success']")` at the base, `(True, "ci.yml push run's PRODUCT for HEAD concluded ['success']")` at the head (run 47773026664, whose one red job, `governance / instrument-self-tests`, no push class requires).
- Scorecard: a success window prints 100% in both new lines with no listing; a run red only in machinery is green in A_prod and red in A_mach; a run red in a product job the reverse; a skipped required product job is red, never not-applicable.

## Figures

- `python3 -I tools/release/stamp.py --self-test`: `RESULT stamp_self_test=pass`, 268 `ok` lines; at the base the new cases do not exist (the base has no `ci_gate`, `product_runs` or `gate_check`).
- `python3 -I tools/audit/seat/scorecard.py --self-test`: `scorecard self-test: ok (with mutants)`, 83 `ok` lines.
- `python3 -I tools/release/stamp.py --gate-check 7a0615c593c0398ae16c68a32314ece1196a5b63` at the head: `stamp: gate-check 7a0615c593c0398ae16c68a32314ece1196a5b63 run=47773026664 PRODUCT green MACHINERY red`; at the base the flag does not exist (argparse error).
- `scorecard.py report` over a cache of main's last 100 completed CI push runs (fetched 2026-12-07 by `gh api repos/tvofi/heatpump_optimizer/actions/workflows/ci.yml/runs?branch=main&event=push&status=completed&per_page=100` and each concluded run's `actions/runs/<id>/jobs?filter=all`, round_metrics' cache shape), window 2026-12-05T04:31:22Z .. 2026-12-07T01:00:18Z: head prints `A_gate  19/20 read = 95%`, `A_prod  19/20 read = 95%  (unread 0 of 20)`, `A_mach  20/20 read = 100%  (unread 0 of 20)`; the base, same cache, prints A_gate and A_run alone. The one red run, 47669261896, is gate failure, PRODUCT red, MACHINERY green.
- Scope: `python3 tests/closure.py select --diff 7a0615c593` prints `MODE: SCOPED -- 2 script(s) run`; `tests/doc_claims.py` `ALL 449 checks PASSED`, `tests/entities.py` `ALL 2899 ENTITY CHECKS PASSED` (at the head), `tests/layout.py`, `tests/closure.py selftest` and `tests/structure.py` (`STRUCTURE RATCHET PASSED`) green.

## Red checks

none

## Forward-carry

- Carry 2, item 927492ae (R10-TRAIN-RESIDUE-P2 carry 9, the PR 3329 shape): re-measured at 7a0615c593 by reading, open: `merges_as_is` (`tools/audit/seat/merge_train.py`) returns False whenever `grade_held` is set and never compares a red required context at the merge base against current origin/main. Not built here: this pull request is part B, `merge_train.py` is in no hunk, and open #4127 and #4178 both edit `merge_train.py`, #4127 on the hold-and-recarry seam this item changes. Carry: R11-TRAIN-THROUGHPUT (items 927492ae)
- Carry 4, item 51f57968: re-measured at 7a0615c593 by `grep -n "classify_at(" tools/audit/seat/merge_train.py`: `classify_cmd` (`:824`), `pre_approval_refusal` (`:3352`) and `rejoin` (`:5142`) still call `classify_at` in process, and `Train.admit`/`policy_refusal` read no stage-train answer. Not built here, for the same reason. Carry: R11-TRAIN-THROUGHPUT (items 51f57968)
- Carry 1, item 3a999745's remainder, carried by #4117: re-measured at 7a0615c593, open: `grep -c -i mirror tools/audit/seat/merge_train.py` 0 (no main mirror), `OUTSIDE_MAIN_COPIES` still read (6 lines), and `tools/pr/cancel_superseded.py main` has no beat row (`beat_jobs.py` runs `sweep` only). Not built here: same file. Carry: R11-TRAIN-THROUGHPUT (items 3a999745)
- Carry 3's open half: the no-copies check at merge (the design's evidence row D, a composed pair in the train's self-test repo) is not measured: `grep -c -E 'no-copies|no_copies' tools/audit/seat/merge_train.py` 0 at 7a0615c593. Not built here: same file. Carry: R11-TRAIN-THROUGHPUT
- The design's policy sentences for part B (decision 0018's `product_green`, A_gate or A_prod, and `.claude/workflows/web-stamp.js`'s pre-stamp wait, which still waits on main's `gate`) are the owner's: unchanged here: web-stamp still waits for main's `gate` green, so it holds a stamp a machinery-only red leaves rule 2 free to take. Carry: dismissed: decision: owner per design a37706d599 section 6

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

