# D14.M3 and D14.M4, round-12 catch-up

Group R12-CATCHUP-D14-M3M4. Baseline `ebace039ed00738ec1940886c6be4d438ae2c6af` (the merge of #4883). Finding ids start at 81 so that they do not meet the round's other D14 ids; `scope` is the seat whose cells hold the class (`check_scopes.py --seat`).

## Method

- GitHub rows: `r12_d14_gh_inputs.py` over 2026-12-16T00:00Z to 2026-12-23T22:51Z, one process per row and one per day for the live-head row, whose attempts are merged before they are classified. No row left an item unread. The recordings are in `evidence/`.
- Class detectors: every enumerator in `tools/audit/classes/`, the gate scripts named under `M3` below, and round 11's `s1` detectors for the open production classes.
- The cut: a finding is reported only where its owning file changed in `20d2f3a9..ebace039` (`finder-cut/README.md`, rule b). What fell outside is a lead.

## Findings

| id | class | severity | number | control |
|---|---|---|---|---|
| D14-s1-81 | N-registry-leak | medium | Every reload keeps the torn-down coordinator alive: ArbiterState.wiring reaches its own weak key: 5 torn-down coordinators alive of 5 | 0 under the perturbation |
| D14-s1-82 | N-orphaned-handoff | low | bus.sh orphans reports 57 of 69 handoff refs that owe no pull request: 57 ORPHAN lines of 69 that owe no pull request | 0 under the perturbation |
| D14-s1-83 | new | low | r12_d14_gh_inputs.py reports 3729 ledger runner-minutes lost that all reached main: 3729.25 runner-min | 0 under the perturbation |
| D14-s1-84 | N-p2b-assembly-reader | low | r12_d14_gh_inputs.py reads check and run names the CI umbrella rewrites: 183 push runs of 183 counted mismatched on the right path | 0 under the perturbation |
| D14-s2-81 | new | low | The ledger's recorded N-staleness detector command exits on an import error: 1 recorded detector commands of 15 that fail to import | 0 under the perturbation |
| D14-s2-82 | N-restart | low | A restart drops the curve learner's open day, so a near-miss morning counts as comfortable: -0.2 K of learned bias against the unrestarted arm | 0 under the perturbation |

### D14-s1-81: Every reload keeps the torn-down coordinator alive: ArbiterState.wiring reaches its own weak key

After N setup, solve and unload rounds of one entry, all N torn-down coordinators stay reachable (5 of 5), and each further reload keeps about 284 KiB more than the arm that clears ArbiterState.wiring.

pump_arbiter._STATES is keyed weakly by the coordinator, but the value's `wiring` is a SupplyWiring whose callables are methods of that coordinator, so the value holds its key and the entry never dies. early_cutoff.py states the rule beside its own registry and clears its wiring in its unload; arbiter_record.py's field comment says the wiring is dropped at unload, and no line does it. The other 17 weak-keyed registries only keep entries because this one holds the coordinator.

- Property: No value stored in a registry weakly keyed by an object may hold a strong path back to that object after its unload.
- Seams: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/catchup/registry_sweep.py --all-features --rounds 3`
- Run: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/catchup/registry_sweep.py`
- Control: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/catchup/registry_sweep.py --drop-wiring`: 0. registry_seams also 0. --bytes at 4 rounds: 304 KiB a reload against 20 KiB here (tracemalloc). Fully featured config: 3 of 3 alive, 0 with the wiring cleared, so there is no second path. The same harness reads 0 at 92d38ecb and 5 at 20d2f3a9, the round-12 cut start.
- Fix scope: Drop held.wiring in the arbiter's unload path, as early_cutoff does. Barrier: the sweep's reload arm with torn_alive == 0 as a tests/ script; one run of 5 rounds took 11 s here, beside other suites.

### D14-s1-82: bus.sh orphans reports 57 of 69 handoff refs that owe no pull request

Of the 69 ORPHAN lines bus.sh orphans printed on 2026-12-23, 50 name seat-return or probe topics (audit-r12-find/reverify-*, prepr-*), families that head none of the 800 newest pull requests, and 7 name an earlier attempt (-r<N>, or a fix/ prefix) whose base topic merged after the tip.

The OWED juncture is only `a handoff-body ref exists`, and those topics carry a body ref too; the DISCHARGED juncture matches the exact topic name, so a merge under fix/<topic> does not discharge <topic>-r3. orchestrator_tick.py prints at most CAP_ORPHANS=20 of the lines; which 20 was not measured.

- Property: An orphan report names only refs that owe a pull request no pull request has delivered.
- Seams: `bash tools/audit/seat/bus.sh orphans`
- Run: `python3 -I dev/audit/rounds/round12/D14/catchup/orphan_precision.py --prs dev/audit/rounds/round12/D14/catchup/evidence/prs.json --lines dev/audit/rounds/round12/D14/catchup/evidence/orphans.out`
- Control: `python3 -I dev/audit/rounds/round12/D14/catchup/orphan_precision.py --prs dev/audit/rounds/round12/D14/catchup/evidence/prs.json --perturb`: 12. The 12 undecided lines (r12-eval-regret-installs, r12-fix-<PR>) stay reported in both arms. Live refs move; the replay over evidence/ is exact.
- Fix scope: One owner of `this topic owes a pull request` in topic_grammar.py (return and probe families, attempt suffixes), read by bus.sh orphans; r12_d14_gh_inputs.py collect_orphaned_handoff carries the same rule and count (69). Barrier: rows for the families in bus.sh --self-test, no new gate step.

### D14-s1-83: r12_d14_gh_inputs.py reports 3729 ledger runner-minutes lost that all reached main

collect_dispatch_overreach reports lost_ledger_min=3729.25 for the seven full Nightly dispatches of 2026-12-18 and 19 whose mutation-ledger-push job was red, and in all seven that job had pushed `ci: record nightly kills` to main.

`landed` reads the job's conclusion. The job's last step, `Grade the survivor routing on main`, runs after the push so that a routing red never holds the kills back, and that step is the only red one in each of the seven.

- Property: A reader that asks whether an effect happened reads the effect or the step that makes it, never the conclusion of a job holding later steps.
- Seams: `grep -n 'mutation-ledger-push' -r dev/audit/harnesses tools tests`
- Run: `python3 -I dev/audit/rounds/round12/D14/catchup/lost_ledger.py`
- Control: `python3 -I dev/audit/rounds/round12/D14/catchup/lost_ledger.py`: 0. null_green_lost: the two dispatches whose push job is green read 0 lost, and also have their commit on main
- Fix scope: Key `landed` on the push step's conclusion in the jobs payload already read. dev/audit/harnesses/r10_rca_flush_dispatch.py line 61, the class's recorded detector, has the same reading (read, not run).

### D14-s1-84: r12_d14_gh_inputs.py reads check and run names the CI umbrella rewrites

Over 2026-12-16 to 23 the harness counts 183 of 183 main push runs as name mismatches though every one is ci.yml by its path, and 4 of 234 recarry merges as non-main (1 red, 3 unproven) only for `tests / nightly-status`, the main-graded check it means to leave out.

PUSH_WORKFLOWS expects run.name == `CI`, which ci.yml's run-name always replaces, and MAIN_GRADED_CHECKS holds the bare `nightly-status` while the umbrella publishes `tests / nightly-status`. This is the shape N-p2b-assembly-reader records for tests/ci_ratchet.py, which now reads .path.

- Property: A reader of a workflow run or check keys on the workflow path or the published `<caller> / <job>` name, never on a name the umbrella rewrites.
- Seams: `grep -nE 'MAIN_GRADED_CHECKS|PUSH_WORKFLOWS|expected_name' dev/audit/harnesses/r12_d14_gh_inputs.py`
- Run: `python3 -I dev/audit/rounds/round12/D14/catchup/umbrella_names.py`
- Control: `python3 -I dev/audit/rounds/round12/D14/catchup/umbrella_names.py --null`: 0. false_non_main with the caller prefix removed: 0 of 234 merges (4 as published)
- Fix scope: Compare path, and match main-graded checks on the last ` / ` segment; add a self-test row with the published names.

### D14-s2-81: The ledger's recorded N-staleness detector command exits on an import error

Run as bugclasses.json records it (PYTHONPATH=tests/hastub), n_staleness.py exits 1 with ModuleNotFoundError: heatpump_optimizer; none of the 14 other self-contained recorded commands fails to import.

The script needs custom_components on PYTHONPATH. ratchet.py's run() adds it, so the gate reads the class; a seat that follows the ledger does not.

- Property: Each class's recorded detector command runs from the repository root exactly as written.
- Seams: `python3 -I dev/audit/rounds/round12/D14/catchup/ledger_commands.py`
- Run: `python3 -I dev/audit/rounds/round12/D14/catchup/ledger_commands.py`
- Control: `python3 -I dev/audit/rounds/round12/D14/catchup/ledger_commands.py --null`: 0. a class whose script needs no package import
- Fix scope: Insert custom_components in sys.path in the script, or record the path in the ledger. No barrier: one instance.

### D14-s2-82: A restart drops the curve learner's open day, so a near-miss morning counts as comfortable

With two comfortable days booked and a morning 0.1 K above the floor, a restart before evening lets the day count as the third comfortable one and the learned bias steps down 0.2 K; without the restart the streak resets and the bias stays 0.

_curve_day and _curve_day_worst live only in memory while the streak they feed is persisted, so after a restart the day's worst margin starts again from the next reading.

- Property: A per-day verdict folded into persisted evidence is persisted with that evidence, or a day cut by a restart gives none.
- Seams: `grep -n '_curve_day' custom_components/heatpump_optimizer/coordinator.py`
- Run: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/catchup/curve_restart.py`
- Control: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/catchup/curve_restart.py --null`: 0. a morning as comfortable as the afternoon: both arms step -0.2 K
- Fix scope: Store the open day beside the learner. Bounded: a floor touch with a bias applied still resets it at once, and the descent is capped per week.

## Non-findings

| claim | number | command |
|---|---|---|
| N-postreview-merge-red: no measured recarry merge turned a reviewed head with no red into one with a red | 0 of 24 measured merges; 7 gained a red check on heads that already had another. 210 of 234 merges have no check run at one end and are unmeasured. --perturb 1 | `python3 -I dev/audit/rounds/round12/D14/catchup/gh_census.py` |
| N-approval-rebuy: no merge verdict was bought again on a moved head with an unchanged diff | 0 over 153 merged pull requests; --perturb 1. The harness's own total of 1 (#4800) follows a blocked verdict, not an approval | `python3 -I dev/audit/rounds/round12/D14/catchup/gh_census.py` |
| N-gate-yield: record-omission blocks are fewer than the largest engineering family | 8 of 59 blocked verdicts, against 10 class-open blocks that name a code or test seam | `python3 -I dev/audit/rounds/round12/D14/catchup/gh_census.py` |
| N-dispatch-overreach: stamp.py's flush runs only the job it wants | 12 record-beat runs, 15.9 runner-min in all, 1.8 at most; --perturb raises both | `python3 -I dev/audit/rounds/round12/D14/catchup/gh_census.py` |
| N-stamp-claim-conflict: the claimnotes driver merges a branch that adds a claim across a claim-deleting stamp | 0 of 2 refused; 2 of 2 with _stamp_emptied_side answering None | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/catchup/stamp_claim.py` |
| N-period-rollover: the peak tracker keeps the closed month's last window, and a wrapping draw window is cut at midnight by its own parser | january_statement=9.0 kW, peak_lost=0; --perturb 3.0 kW, 1 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/catchup/period_rollover.py` |
| P8: every money surface names the price feed's currency | 0 of 23 surfaces (SEK, HUF and --null); --perturb 8. Round 11 read 5 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/catchup/currency_precedence.py` |
| N-future-clamp: no store rewrites its own healthy future instant on load | 0 seams over 17 stores, 15 future leaves; --perturb 2 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D14/catchup/future_clamp.py` |
| N-name-sort: no entity family splits in any language | 0 over 17 families, 6 languages | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D14/s1/name_sort.py` |
| N-reap-lock: stop never waits for the running solve | 0 seams, 4 route callers | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D14/s1/reap_lock.py` |
| Every class held by class_ratchet.json that was run is at or under its record | 17 enumerators run; P1 38 under a record of 39, the rest equal (n_step_grid read without --no-card: 4, record 1 is for --no-card) | `python3 tools/audit/classes/<class>.py` |

## Leads

- `dev/audit/harnesses/livehead_cancels.py` N-livehead-operator-cancel (D14-s2): livehead_merge.py reads 268 ci.yml attempts cancelled at a pull request's live head under the operator credential in 2026-12-16..23 (8613 min of run time, 223 of them created on 12-23, 142 heads); 47 of the 268 had no other run at that head that ran beside it or finished with a grade in the window. The sender is not shown: tools/audit/seat/ci_pause.py pauses live heads by design and its login was not established, and neither it nor cancel_superseded.py is in W. The detector cannot tell an in-tree pause from an outside cancel; ci_pause's paused.json would.
- `dev/audit/rca/relay_handoff_lag.py` lags (D14-s2): Reads 22 handoffs since 2026-12-16 as later than 15 min (20 to 1533 min). Not shown to be relay delay: the lag is to the first later commit on the branch, which is any later merge where the tip itself was the head.
- `.github/workflows/nightly.yml` on.workflow_dispatch.inputs.lanes (unknown): The header tells a seat to verify a red with `gh workflow run nightly.yml --ref main`, and lanes offers only all or beat, so re-checking the 5 runner-min nightly-ha lane runs everything: 9 full dispatches in 2026-12-16..23 took 8137 runner-min (evidence/dispatches.json). The file is outside W.
- `dev/audit/config/bugclasses.json` N-stamp-claim-conflict.status (D14-s2): Reads open; the refusal it records no longer happens (stamp_claim.py) and no barrier is named.
- `dev/audit/rounds/round11/D14/s1` future_clamp.py, registry_sweep.py, currency_precedence.py (D14-s1): All three stop on a renamed symbol at this SHA, so the class each one covers had no working detector; repaired copies are in this directory.

## Not finished

- D14.M3: classes with no detector run this pass are listed by name in the M3 coverage row; the nightly-replay axis (open production classes over replayed days) was not run
- D14.M4: seams of the ratcheted barriered classes were counted, not dispositioned one by one; the per-class list is the M4 coverage row
- D14.M3: barrier scripts without a green end in this container: features, entities, fieldcov, absorb, optimality. features and entities stopped at this seat's 1800 s limit with no failure outside entities' own planted controls, and their classes are listed as not reached; CI's four `tests / fast` shards were green at #4883's head. absorb (selftest_scope.py check) was called without its arguments.

M3 examined 41 of 108, M4 12 of 108; `REPORT.json` names every item not reached.

Examined in M3: N-approval-rebuy, N-dispatch-overreach, N-future-clamp, N-gate-yield, N-name-sort, N-orphaned-handoff, N-p2b-assembly-reader, N-postreview-merge-red, N-reap-lock, N-registry-leak, N-stamp-claim-conflict, P8, I4, I5, N-dropped-refresh, N-finally-return, N-future-instant, N-leaf-imports-solver, N-livehead-operator-cancel, N-mode-coupled-write, N-order-coupling, N-record-before-send, N-relay-handoff-starvation, N-restore-race, N-shared-config, N-silent-zero, N-solve-recompute, N-stale-step-actuation, N-staleness, N-step-grid, N-structure-blind, N-swallowed-failure, N-unbudgeted-background, N-uncleared-issue, N-unmetered-reference, P1, P11, P2, P7, R10-TOPIC-FAMILY, R11-SELFTEST-LIVE-CAP-RACE.

## Exposure

dev/audit/config/bugclasses.json and rotation.json (ledger instances), round 11's D14 reports for N-registry-leak, the round-12 finder-cut README, and GitHub's own records through r12_d14_gh_inputs.py plus the jobs, runs and pulls APIs. A lookup agent saw the finder-cut's REVERIFY.tsv and INTAKE.json and quoted three of their D14 lines (one title, on the replay unit invariant); no finding here rests on them. No other round-12 finder report was opened.
