# Verification: D14 catch-up (D14.M3, D14.M4), round 12

Input: handoff/audit-r12-catchup-d14-m3m4 at a953fade. Baseline ebace039ed00738ec1940886c6be4d438ae2c6af; main at 0bd38e01a5251f362eaae2743c6cb3df727f6787. Between the two, no file any finding names has changed.

One verifier, all three lenses on each finding. Every finder number reproduced exactly at the baseline.

| finding | vote | severity | kind | finder | mine | at main | duplicate |
|---|---|---|---|---|---|---|---|
| D14-s1-81 | verify | medium | production | 5 | 4 of 4 coordinators alive, 4 of 4 pinned by ArbiterState.wiring | yes | #4462 (open) |
| D14-s1-82 | verify | low | process | 57 of 69 | 3 false lines of 4 on a synthetic origin (1 owed); 50 of 50 audit-*/prepr-* tips on the recording carry nothing to deliver | yes | none open |
| D14-s1-83 | verify | low | process | 3729.25 | production reports 10 of 10 min lost for a pushed slice whose routing step is red | yes | none found in the register or the issues searched |
| D14-s1-84 | weaken | low | process | 183 of 183 runs; 4 of 234 merges | leak=1 merge of 1; the run-name half is not a defect (0) | yes for (a) | none for this file |
| D14-s2-81 | verify | low | process | 1 | recorded=1 rc, header=0 rc, gate=0 rc | yes | none found |
| D14-s2-82 | verify | low | production | -0.2 | 9 of 20 cells wrong, each by -0.2 K; 6 of the 9 are mornings BELOW the comfort floor | yes | none found |

For the judge:

- D14-s1-81 is #4462. Merge it there.
- D14-s1-84: the 183 falls away and the 4 merges of 234 stand.
- D14-s1-83: the finding holds, its proposed fix does not. It would report a refused push as landed.
- D14-s2-82 reaches further than claimed: a morning below the floor is forgotten too when no bias is applied yet.

## D14-s1-81: verify, medium

- Metric: HeatPumpOptimizerCoordinator instances gc tracks after N setup/plan/unload rounds of one entry, and those a bound method held in their own ArbiterState.wiring reaches.
- Method: harnesses/v81_live_coordinators.py: a census by type, no weakref list or registry sweep.
- My number: 4 of 4 coordinators alive, 4 of 4 pinned by ArbiterState.wiring.
- Re-run: torn_alive=5 of 5, registry_seams=18 (exact); fresh-entry 5; all-features 3 of 3; 320 KiB a reload against 24 with the wiring dropped (finder 304 and 20; provisional).
- Perturbation: --drop-wiring: 0 and 0. My --fix (the unload path pump_arbiter.release drops the wiring): 0.
- Attack, contention: counts and recorded or synthetic inputs, immune; finder re-runs at load1 0.4-2.1, thread_factor 0.999-1.019.
- Attack, null control: note_supply never run: 0 alive on the unchanged unload.
- Attack, a second holder: fresh-entry arm grows 20 registries, not 18; with the wiring dropped 0 grow and 0 stay alive (3 rounds).
- Attack, stub artefact: the pinning path is production objects only: STATES value, SupplyWiring, bound method. Not run in a real Home Assistant (not installed here).
- Attack, reach: a config with only an indoor and an outdoor sensor leaks, so no actuator is needed.
- Attack, severity: one coordinator graph per reload until restart; medium stands.
- Fix note: Clear it in release(), the unload path. release_supply is also called from _supply_restored, which is not an unload.
- Not measured: The finder's 0 at 92d38ecb and 5 at 20d2f3a9 were not re-run.
- At main: yes: 4 of 4, finder harness 5 of 5. Owner: `custom_components/heatpump_optimizer/pump_arbiter.py`. Duplicates: #4462 (open): same mechanism, same missing clear in release/release_supply. Merge into it; its perturbation is the change that moves both harnesses.

## D14-s1-82: verify, low

- Metric: STRANDED lines bus.sh orphans prints per planted handoff family whose debt is known by construction; and recorded ORPHAN tips whose own commit touches only evidence, body or receipt files.
- Method: harnesses/v82_orphans_synthetic.py and harnesses/v82b_tip_files.py (decided on content; its regex passes 49, and the 50th, audit-r12-find-d14-s3, is a REPORT.json with its census script).
- My number: 3 false lines of 4 on a synthetic origin (1 owed); 50 of 50 audit-*/prepr-* tips on the recording carry nothing to deliver.
- Re-run: replay exact: 57 of 69 (50 + 7), 12 undecided. It needs a clone with the tips fetched: from a plain export it reads 50 and 19. Live on 2026-12-24: 57 of 71.
- Perturbation: live --perturb: 0 false lines, 16 undecided. That arm excludes the very topics it flagged, so it is close to true by construction; my --fix arm changes the rule in a copy of bus.sh and reads 0 false, 1 owed.
- Attack, contention: counts and recorded or synthetic inputs, immune; finder re-runs at load1 0.4-2.1, thread_factor 0.999-1.019.
- Attack, null control: no body ref on the two families: they leave the listing, the attempt line stays (1 false).
- Attack, is a line for these families intended: no: the header says a handoff whose body ref exists owed a pull request, and no pull request of 800 is headed by either family.
- Attack, the 7 attempts: weaker than the 50: each base topic merged later (#4798, #4808, #4811) but the tips' files mostly differ from main, so discharge rests on the topic, not on content.
- Attack, what the tick shows: not measured which 20 lines it prints: it reorders by roster class. In the script's own order the first 20 are all audit-*.
- Attack, severity: a noisy worklist, no wrong action shown; low stands.
- At main: yes: same numbers. Owner: `tools/audit/seat/bus.sh`. Duplicates: none open. #2721 (closed) and #2095 (closed) are earlier defects of the same command, with another mechanism.

## D14-s1-83: verify, low

- Metric: lost_ledger_min for one synthetic 10-minute dispatch, per outcome of nightly.yml's push job.
- Method: harnesses/v83_step_effect.py, plus the jobs API read again for the seven runs: record and report steps green, only the routing grade red in all seven.
- My number: production reports 10 of 10 min lost for a pushed slice whose routing step is red.
- Re-run: 3729.25 exact, landed_on_main 9 of 9, null_green_lost 0. It needs main's history: it stops in a shallow or plain tree.
- Perturbation: --perturb: 0.
- Attack, contention: counts and recorded or synthetic inputs, immune; finder re-runs at load1 0.4-2.1, thread_factor 0.999-1.019.
- Attack, null control: green job: 0.
- Attack, another run's commit in the window: each of the seven runs' own record and report steps are green, so the push is the run's own.
- Attack, the proposed fix: WRONG as written: a refused push leaves the record step green (it only prints a status), so keying on that step reads 0 lost where 10 were. The step 'Report whether the slice reached main' answers all three arms: 0, 10, 0.
- Attack, severity: an audit harness's figure only; low stands.
- Fix note: Key on 'Report whether the slice reached main', not on 'Record the killed sites on main'.
- At main: yes: same numbers. Owner: `dev/audit/harnesses/r12_d14_gh_inputs.py`. Duplicates: none found in the register or the issues searched.

## D14-s1-84: weaken, low

- Metric: (a) non-main reds counted for a merge whose only new red is the published nightly-status check; (b) whether the p2b row still separates a rewritten run name from a kept one.
- Method: harnesses/v84_names.py.
- My number: leak=1 merge of 1; the run-name half is not a defect (0).
- Re-run: exact: 183/183/183, false_non_main 4 (1 red, 3 unproven).
- Perturbation: --perturb: 0 and 0; it renames the runs in the input for the 183, which no fix can do.
- Attack, contention: counts and recorded or synthetic inputs, immune; finder re-runs at load1 0.4-2.1, thread_factor 0.999-1.019.
- Attack, null control: bare check name: leak 0. The finder's own --null leaves the 183 at 183.
- Attack, is the 183 a misread: no. The row exists to record how often the run name is not the workflow name, i.e. what a name-keyed reader would miss. Its self-test asserts 'flags ci.yml run-name mismatch', it records path beside it, and it counts no run as wrong. On two runs it flags the rewritten one and passes the other, as it should.
- Attack, severity: 4 of 234 merges in an audit row; low.
- Surviving claim: MAIN_GRADED_CHECKS holds the bare `nightly-status`, so 4 of 234 recarry merges (1 red, 3 unproven) count as non-main for that check alone. Headline number 4, not 183.
- At main: yes for (a): leak=1, 4 of 234. Owner: `dev/audit/harnesses/r12_d14_gh_inputs.py`. Duplicates: none for this file. Neighbour: the round-12 intake D13 entry on `tests / nightly-status` in head-keyed CFR counts, another reader.

## D14-s2-81: verify, low

- Metric: exit status of the ledger's N-staleness detector string given whole to a shell from the root, against the script's documented path and ratchet.py's run().
- Method: harnesses/v_s281_shell.sh.
- My number: recorded=1 rc, header=0 rc, gate=0 rc.
- Re-run: broken_commands=1 of 15, exact.
- Perturbation: --perturb: 0; --null: 0.
- Attack, contention: counts and recorded or synthetic inputs, immune; finder re-runs at load1 0.4-2.1, thread_factor 0.999-1.019.
- Attack, wrong mode: the gate is not blind: ratchet.py's own run exits 0.
- Attack, which file is wrong: the ledger text: the script's docstring already names tests/hastub:custom_components.
- Attack, severity: hygiene, low.
- At main: yes: same numbers. Owner: `dev/audit/config/bugclasses.json`. Duplicates: none found.

## D14-s2-82: verify, low

- Metric: grid cells (morning margin, restart hour) whose learner state after the day differs from CurveLearner.record_day over that day's true minimum.
- Method: harnesses/v_s282_grid.py: scored against the learner itself, not a second coordinator arm.
- My number: 9 of 20 cells wrong, each by -0.2 K; 6 of the 9 are mornings BELOW the comfort floor.
- Re-run: bias_divergence_k=-0.200, exact.
- Perturbation: --perturb: 0; --null: 0. My --fix (the open day travels with the payload): 0 of 20.
- Attack, contention: counts and recorded or synthetic inputs, immune; finder re-runs at load1 0.4-2.1, thread_factor 0.999-1.019.
- Attack, null control: no restart: 0 of 20.
- Attack, grid artefact: every restart after the 06:00 reading is wrong at margins -0.5, -0.1 and 0.1; restarts before it and the 0.5 margin are right. Dropping any one cell leaves 8 or 9.
- Attack, the finder's bound: narrower than stated: the immediate reset needs a bias already below 0. At bias 0 a real floor breach is forgotten too, and the day counts as comfortable.
- Attack, reach: needs curve learning on, a commanded curve, a poor reading and a restart the same day, on the third comfortable day of a run.
- Attack, severity: one 0.2 K step, undone by the next touch; low stands.
- At main: yes: same numbers. Owner: `custom_components/heatpump_optimizer/coordinator.py`. Duplicates: none found. Open pull requests #4843 (learner reload persistence) and #4845 were read at their heads: both still hold _curve_day in memory only.

## Running the harnesses

Copy `harnesses/` to `dev/audit/rounds/round12/D14/verify-catchup/` beside the finder's `catchup/` in a tree of the baseline, then use each header's command. `v82b_tip_files.py` needs the tips in `catchup/evidence/orphans.out` fetched. Outputs are in `harnesses/runs/` (`vmain-*` and `main-*` at main, the rest at the baseline).

## Not done

- No run in a real Home Assistant.
- The finder's non-findings and leads were not re-measured; they are outside this brief.
- The duplicate search covered the tree's audit files, the round-12 intake copy at main and GitHub issue search, not the other round-12 handoff refs.
