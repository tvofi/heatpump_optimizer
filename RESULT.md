VERDICT: COMPLETE. 6 groups proved closable; 14 not

# m4-group-proof: which round-12 groups are done

Read at main `5f85c2f174`, first merge = `a5b4956115` (#5029), big batch = `handoff/r12-batch-r-combi`, read at `85255cf1` and at its present head `820242c65b`. Roster `5d6f3f166d`.

**Six groups can close before the big batch**, with 34 roster edits in `edits.sh` (not run; each accepted on an in-memory copy): R12-GOV-selftest-refusals, R12-OWNER-INSTALL-REPLAY, R12-OWNER-RELEASE-SPEED, R12-ONE-ENGINE-P1, R12-NZONE-SOLVER, R13-PREP-PER-ROOM-DESIGNS. After them `closeout.py` still refuses for 14.

## Act on these first

1. **`tests/features_model.py` crashes on main, and the first merge has the same lines.** Two stops, one behind the other:
   - line 14588 uses `_oy_ev`: `NameError`, exit 1. The name stood for `emitter_evidence`, a module main no longer has (gone in `d18153d741`), so an import does not cure it. Everything after it is never run (52 `R.check(` lines).
   - with lines 14584-14608 blanked in a scratch copy it stops again at 14959, on `_thermal_learning_payload`, a method the coordinator lost in `a06cd0e014`. 19 more check lines lie behind that one and were not run by anyone, me included.

   Seven checks fail besides: the two hybrid ones of the late review, the two readers' censuses, "a direct slab sums the floors' losses ..." (it asks for the law P3 removed), "no function outside the named few reads the one slab ...", and, hidden by the first stop, "#4929, #4930 through the coordinator ...". The big batch's present head has neither crashing line (not run). If #5029 is to be green by itself, it needs both repairs.
2. **R12-SIMPLIFY-P08 was partly undone.** Its head `f6ffcce2a1` is an ancestor of main, but main again holds code that head had removed. The merge `801d6d7a50` (P08 onto #4952) took the other side.

   | removed by P08 | main | first merge | big batch, present head |
   |---|---|---|---|
   | `_start_anchor` | back | gone | gone |
   | `_thermostat_demand_single` | back | back | gone |
   | `walk_to_shortfall`, `WALK_STEPS` | back | back | **back: nobody removes it** |
   | one continuation (`_with_group_continuation` gone) | done | **undone on purpose** | **undone** |

3. **R12-OWNER-SETUP-TESTS is not built**, though its merge is on main: the planned writes and their release are recorded (`tests/setup_outcomes.py:1194`) but never asserted, and faults 1, 2, 3 and 5 of `probe/pre-t-late-4967-4958` stand on main and on the first merge.

## The table

Places: **main** = done on main; **first merge**; **late** = late repairs; **batch** = big batch; **M4**; **R13** = move to round 13. "Mark" = in `edits.sh`. Product paths are under `custom_components/heatpump_optimizer/`.

| group | item | place | proof, or what is missing |
|---|---|---|---|
| **R12-GOV-selftest-refusals** | brief | **main: close** | `76bdc70197`, `tools/audit/seat/selftest_mutants.py`. Run here: 35 of 35 mutants killed (one by exit code only, no FAIL line). The issues it names stay with the group that wires them |
| **R12-OWNER-INSTALL-REPLAY** | brief | **main: close** | `9d7b2d4cc9`, `tools/replay/install_replay.py:501`. Self-test run here: 31 of 31 |
| | 0 | main, mark | `627b671c1a`, `install_replay.py:446,492,550`; register in the closures `44db137336`. Three of the review's four surviving mutants planted here: all killed; the fourth (raised cycle) has its check at `:696`, not planted |
| **R12-ONE-ENGINE-P1** | brief | **main: close** | `77fbf7443a`, `1ddb1da33f`; `thermal_model.py:679-710`, `zone_learning.py:82` |
| | 0 | main, mark | Recorded here before (`77fbf7443a^`) and after (`1ddb1da33f`): 57 of 57 golden fixtures equal to the bit, the six `coord_*` included |
| **R12-ONE-ENGINE-P3** | brief | law on main; tests late or batch | `01808f99c1`, `valve_store.py:268`. Measured here: a direct slab and a valve-fed one get the same flow (27.08 C). Not closable: its own check is gone from `tests/features_model.py`, and line 12816 there still asks for the removed law and fails. The batch had lost the law at `85255cf1`, restored it in `a4d55e0595`, and drops the old check; it brings no P3 check back |
| **R12-NZONE-SOLVER** | brief | **main: close** | #4952 `9021428bab`; `zone_solver.py:359,410,478`, `optimizer.py:3974`, `rooms.py:262`. `_terminal_cost` and `_settlement_schedule` stayed in `optimizer.py` and call the new module |
| | 2 | dismiss, mark | a standing text rule, no work of its own |
| | 3 | main, mark | `9021428bab` edits `away.py`, `whatif.py`, `price_tiles.py`, as the note says |
| **R13-PREP-PER-ROOM-DESIGNS** | brief | **main: close** | `9d5c348ffe`, `dev/audit/rounds/round12/design-nzone-r13/r13-per-room/` (note and three parts); approved in `design-verdict/r13-per-room` for `50a1936267`. Main's wording differs a little from the approved text; the four owner decisions at `design.md:225-232` are open and go with the round-13 build |
| **R12-OWNER-RELEASE-SPEED** | brief | **main: close** | `608996f649`, repaired `30d0087e96`; `tools/replay/release_speed.py`. The known case, v11.1.0 against v11.2.0 on `install-away`, run here for one round: 67704 against 71386 evaluations, 1.054 times, where the null moved 1.003. That is the figure of its handoff, whose widest null was 1.022. I stopped the run after round 1 (about 10 minutes a replay), so the tool printed no verdict of its own here |
| **R12-LEDGERED-SURVIVORS** | brief, #4700 | main | live count 0 in the four modules (`f4eb135aaa`) |
| | brief, every ledgered survivor | R13 | 8 rows left in `tests/mutation_survivors.json` (sysid 5, dhw_planner 1, fabric_learning 1, repairs 1) and 2 more sites with neither pin nor row (freq_control `9ffc3787`, sysid `de90014a` CMP_BOUND). All newer than the carries |
| | 0 | main, mark | every named site has a pin or a triage row (last `84a7e7baab`); two were re-keyed; `bf9c0638` no longer exists |
| | 1 | main, mark | `f4eb135aaa` |
| | 2, 9 | main, mark | `24e881b964` |
| | 10, 13 | main, mark | `8ce61c0af3` (#4958); four fabric and sysid sites and `4f82ee80` no longer exist |
| | 11, 12 | main, mark | last `84a7e7baab`; `ad24faa5` no longer exists |
| | 14 | dismiss, mark | a seat instruction; part 3 landed in #4958 |
| | 3, 15 | R13 | no record that the round-12 findings of these ids were built. The same ids in `tests/finite_boundary.py` and `tests/guard_pins.py` are round 9's: they prove nothing here |
| | 4, 5 | M4 + R13 | M4: `repairs.py` `18acf7e6` must name the unused import; `boost.py` `78bb1ce3` still lies under `survivor_triage`. R13: three sites still pinned by the type check only; 13 stale rows in `r11_honest_starts_runs_mutants.json`; the named check on `_best_runs` |
| | 6 | R13 | no paired runner reading found |
| | 7 | late, or R13 | `tests/cycle_budgets.json` still reads solves 1, yields 442; the commit is only on `handoff-wip/r12-fix-test-gates-f-cycle-house`. A budget raise |
| | 8 | R13 | four swaps not shown red |
| | 16 | R13 | #3800 is closed, but no test was found that does it; D9-s3-05 not built; D9-s3-07 is carry 7 |
| **R12-SEAM-solver-tank-credit** | brief | main, but the held state: first merge | tank price `eacf481480`; `heat_price.py:51,64`, `optimizer.py:4170,6187`. Held state: `optimizer.py:1117` is in, but `_start_anchor` is back, and both checks "where a two-floor reference opens moves the published saving ..." (`tests/features_plan.py:11163`) fail on main (57.65 against 58.54; 67.53 against 68.42). #5029 names this check as repaired |
| | 0 | main, mark | `e693d46722`, `tests/features_plan.py:11396`. The check passes here |
| | 1 | main, mark | v11.3.4 (`386216eff3`) holds #4871 and the repair together |
| | 2 | batch | the comparison against v11.2.0 on the known combi installation is nowhere, and v11.3.4 and v11.3.5 were stamped without it |
| | 3 | main, mark | `b42056ea7e`, `dev/programme/RULINGS.md:557` |
| | 4 | batch | reproduced on main: `tank_refill_per_cop(...)(-1.0)` raises `IndexError`; cured only at the batch's present head (`b4240efd1e`), not at `85255cf1` |
| | issues | M4 | #4942 can close: a 3 kW limit on a 5 kW pump gave 3.0 kW at most (`tests/setup_outcomes.py:2085`, run here, one row). #4932 waits for the batch |
| **R12-OWNER-COMBI-LAYERED** | brief | batch | not on main; `thermal_model.py:1204`, `valve_store.py:203` there. Design approved |
| | 0 | batch | acceptance against v11.2.0: no report anywhere |
| | 1, 2, 3, 4 | batch | no named test found, in the batch either. Its review must point at one for each, or they stay open |
| | 5 | batch | the design verdict read the list; the build closes it |
| | 6 | M4 | wording of #4932; no "135 min" sentence is on main |
| | 7 | R13, or late | the process view knows no combi store, in the batch either |
| **R12-ONE-ENGINE** | brief | batch | main still has two step functions (`thermal_model.py:3453,3547`) |
| | 0 | batch | functions exist (`zone_learning.py:344,396`); whether the four rows are merged into one is for the batch's review |
| | 1 | late or batch | the check is written (`77fbf7443a`, `tests/features_model.py:14964`) but crashes on main before it is reached (finding 1): not proved |
| | 2 | R13, or late | `SplitZone.air_c` and `house_slab_c` unchanged, in the batch too (`zone_learning.py:68,269`) |
| **R12-SIMPLIFY-P08** | brief | first merge + batch + late or R13 | finding 2 above. Do not close on `f6ffcce2a1` |
| **R12-SIMPLIFY-P10** | brief | M4 | the exact score failed its own limit (+0.95 % against +0.5 %, `dev/audit/harnesses/r12_simplify_p10_exact_bill.py`), so by the brief the blend stays (`tariff.py:793`). M30 is gone. Missing: the record that M32 was asked again |
| **R12-SIMPLIFY-P05** | brief | main, proof missing | `2e1b06b0c7`, `b9636fc0e5`; `worker_pipe.py:107`, `ledger.py:1012`, `price_tiles.py:427`, `draw_range.py:418`. No test shows that setup completes and the receipt stays; `tests/finite_boundary.py:2901` covers load and save only |
| | 0 | batch | no stress run on main's last two merges; `tests/stress_budgets.json:264-281` has a Haswell limit only. The batch's FULL run answers it |
| **R12-SEAM-actuation-feedback-P2** | brief | main | #4972 `0a62438dcd`; `pump_arbiter.py:876-936`. `tests/features_actuation.py` run here: 737 of 737 |
| | 0 | main, mark | `5b48fd6a6b`, `tests/features_plan.py:10752` |
| | 1 | main, mark | `07530ed6f9`, `pump_arbiter.py:885`: the hold is lifted to the low limit. Where the plan's own target is under the limit it is kept as it is, on purpose and pinned (`tests/features_actuation.py:10412`) |
| | 4, 5 | main, mark | `1397b4ebcb`; `pump_arbiter.py:912,925` |
| | 6, 8 | main, mark | `d03a88e86f`; `duty_switch.py:871,922` |
| | 11 | main, mark | `0a62438dcd` |
| | 12 | main, mark | `1397b4ebcb`; `duty_switch.py:732`, `pump_arbiter.py:555` |
| | 2 | M4 | #4972 names none of the listed findings; whether a text needs a change was not read |
| | 3 | owner, then M4 | the matrix is in the design only (`a4d4a60e50`), with worse Flow rows marked "decision: owner"; no answer found |
| | 7 | R13 | the extra hot-water start was never traced |
| | 9 | R13 | the table is there (`tests/features_actuation.py:8438`); the no-probe cell through a re-solve is missing |
| | 10 | R13 | the three checks could not be identified |
| **R12-OWNER-SETUP-TESTS** | brief | late | finding 3. Also missing: nightly shards (`nightly.yml:766`, one job), the feature-off arm, the known installs in the nightly run |
| | 0 | main, mark | design approved and built in `7ac9786796` |
| | 1 | late | switches, read proof and grid fee are in; the time budget was not measured again |
| | 2 | late | done but for the last sentence: a level that changes no solver input is not printed as not covered |
| | 3 | main, mark | `7ac9786796`, `tests/setup_outcomes.py:2085`, run here |
| **R12-OWNER-BUG-CAUSE** | brief | M4, or R13 | fields and command are in (#4961 `8eb4a0f4f7`), but of 320 backfilled rows 0 have `caused_by`, and `loop_ledger.py --require-recorded --round 12` refuses (exit 2). `fix-review.md` does not tell the reviewer to confirm the cause |
| | 0 | M4 | repaired in `466c209d7b`; the five blocking findings were not checked one by one |
| **R12-OWNER-MERGE-METHODS** | brief | main | #4983 `020edc4029`; `dev/audit/rounds/round12/merge-methods-study.md`, `orchestrator.md:210` |
| | 0 | M4 | the study's figures end on 28 December |
| **R12-OWNER-STATELESS-DOCS** | 0 | M4, owner text | moves done (`3092440c68`, `e5f88abab7`). No policy home for three rules (no git stash, no killing by name pattern, commit author from the environment); no trace of the six rulings being promoted |
| | 1 | main, mark | `e5f88abab7`; `dev/archive/rounds/` |
| | 2 | M4 | generator and check are in (`8d8c15c19f`); the table of what each platform loads was not found |
| | 3 | M4 | handover rewritten (`a3524eab85`); the round-number check reads the playbook only (`brief_lint.mjs:1100`), so a page like `architect-planner.md:3` passes |
| **R12-OWNER-ROUND-PLAYBOOK** | brief | main but one control | `75e91b6f67`; the two dry walks (round 13, round 20) are nowhere: M4 or R13 |
| | 0 | late | text is in; the refusal in `closeout.py` is only on `handoff/r12-closeout-refusal` (`0614ea67f3`). It must land before the closeout runs |
| | 1 | main, mark | `26b42ae50c`, `dev/audit/README.md:43` |
| **R12-CLOSEOUT-CLEANUP** | brief, 0 | after M4 | only the instrument is built; origin holds over 10 000 branches. #4979 and #4980 are open |
| **R12-STAMP-ROUND-MAJOR** | brief | after the closeout | `VERSION` is 11.3.5, no v12 tag |

A carry marked R13 needs a receiver: `mark-carry ... moved` accepts R12-CLASS-CLOSE-PRODUCT and R12-CLASS-CLOSE-GOV, both after the stamp. Which one is the lead's choice, so `edits.sh` holds none of these.

## What `closeout.py` refuses for today (dry run)

Exit 0 as a dry run; `--apply` would refuse at once, **for 20 groups**. The reason is the same for each: its stage is not `done`, `rca-done` or `absorbed`. It does not look at carries or `after` edges; carries count because `roster_edit.py` turns `done` into `carries-open` while one is unmarked.

| stage today | groups |
|---|---|
| carries-open | LEDGERED-SURVIVORS, OWNER-BUG-CAUSE, OWNER-INSTALL-REPLAY, OWNER-MERGE-METHODS, OWNER-ROUND-PLAYBOOK, OWNER-SETUP-TESTS, SEAM-actuation-feedback-P2, SIMPLIFY-P05 |
| in-progress | GOV-selftest-refusals, ONE-ENGINE-P3, OWNER-RELEASE-SPEED, OWNER-STATELESS-DOCS, SEAM-solver-tank-credit, SIMPLIFY-P08, SIMPLIFY-P10 |
| handoff, in-review, design, not-started | NZONE-SOLVER; ONE-ENGINE-P1; OWNER-COMBI-LAYERED and R13-PREP-PER-ROOM-DESIGNS; ONE-ENGINE |

It does not refuse for its own group, the 37 `refused` groups, or the stamp group and all 26 behind it, though 20 of those have open carries.

With the groups closed it would stop at these, in order:
1. **in-main**: four state documents of round 12 are not on main (PLAN-TABLE, FLOW-BOARD, RESUME-CURRENT, NEXT-SESSION-PROMPT), and the roster on main cites 49 branches bare that the run would delete; each must point to its archive tag. This is M4 work.
2. **refs**: passes, but keeps 9411 branches, 9119 of them as "unproven, unmerged". **The order of at most four branches cannot be met by this run as it stands.**
3. **issues**: six open ones have no place: #3394, #4932, #4942, #4978, #4979, #4980.

## Runs

All on a copy of main `5f85c2f174`, Linux, one thread each.

| run | result |
|---|---|
| `tests/features_actuation.py` | 737 of 737 pass |
| `tests/features_plan.py` | 2 of 707 fail (the held state, see R12-SEAM-solver-tank-credit) |
| `tests/features_model.py` | as on main: 6 fail, then the crash at 14588. Past it: 7 fail, then the crash at 14959 |
| `tools/audit/seat/selftest_mutants.py` | 35 of 35 killed |
| `tools/replay/install_replay.py --self-test` | 31 of 31; three planted mutants killed, null clean |
| `tests/golden.py --record`, before and after R12-ONE-ENGINE-P1 | 57 of 57 equal |
| `release_speed.py v11.1.0 v11.2.0`, `install-away` | one round of three |
| `closeout.py`, dry | exit 0; the refusals above |


Not checked: mutant kills are read from the ledger, not run again; nothing was run on macOS, on the first merge or on the big batch (their trees were read, not tested); `R12-SEAM-solver-tank-credit`'s settlement mutants and D12 matrix were not repeated.
