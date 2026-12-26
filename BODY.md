Reviewed changes of round 12, on batch D's first part: the heat pump's power switch is handed back when Home Assistant stops, the meter's mean over a cycle is what is learned and settled, a hot-water run the pump cannot start no longer takes the step from heating, the solve pipeline leaves the coordinator, the card's split continues and the structure counters see more.

Closes #4404
Closes #4405
Closes #4728

## What a user sees change

- When Home Assistant stops, a heat pump power switch that the optimizer had turned off is turned back on. Before, a stop wrote nothing, so the pump stayed off for as long as Home Assistant was down. A person's own off is left alone. A hard kill or a power cut runs no stop.
- That has a price in some setups, when the stop falls in a dear hour. tvofi, 2026-12-25: "Yes, the power switch cost is still OK", for at most 0.07 for a 15-minute stop, 1.67 for eight hours, and 21 of 73 setups dearer at a two-hour outage. The figures are under Figures.
- The slab estimate, the fabric learners and the settled cost read the power meter's mean over the cycle, not the one reading at its end.
- A planned hot-water run the pump cannot start no longer takes the step from heating, and the frequency target meets the booked power between two learned points instead of overshooting it.
- The what-if for the monthly fuse and the price tile are computed after the plan is published and the pump written.

## What it holds

| item | reviewed sha | its body | verdict |
|---|---|---|---|
| R12-OWNER-POWER-SWITCH-ON-STOP | `45a2f8b85663cc80a5a7d1a8ba4c2da4e7e5eed3` | `handoff-body/r12-owner-power-switch-on-stop` at `ffb9e77c04a0` | `probe/pre-power-switch-on-stop-45a2f8b8-local` at `6be8334682c2` |
| R12-SEAM-actuation-feedback part 1b, the cycle's mean draw | `ea7c31a7c2b128e4dbf9ca697ad85f329abd8597` | `handoff-body/r12-fix-cycle-mean-draw` at `1cbf1dec3a4f` | `probe/pre-cycle-mean-draw-ea7c31a7-local` at `bbcb9d6fb2bf` |
| R12-SEAM-actuation-feedback part 1 | `d3cb080479f2160a16a0ce7a7cdfcaa0eff27a13` | `handoff-body/r12-fix-actuation-feedback-p1` at `62a4bdbe8a94` | `probe/pre-actuation-feedback-p1-d3cb0804-local` at `ff243de90f8c` |
| R12-MOVE-M2-SOLVE-PIPELINE part P3 | `7c0516c9522b6be76637908cbfed33ffc8168779` | `handoff-body/r12-fix-m2-p3` at `9ef96d3f37c3` | `probe/pre-m2-p3-2ff318e6-local` at `fa5cb66131cd` (names 7c0516c9) |
| R12-SEAM-structure-counters-F | `cdd6d942302d389b0759e5b5b1d80f1ebfe02f78` | `handoff-body/seam-structure-counters-f` at `6d0d384a938d` | `probe/pre-structure-counters-f-cdd6d942-local` at `ac53160a6044` |
| R12-MOVE-M5-CARD-SPLIT part 2 | `c9ce21c9a8745225539c72ad1bcdb2ba7b359a2c` | `handoff-wip/r12-fix-m5-card-split-p2-body` at `6a26c088e1fa` | `probe/pre-m5-card-split-p2-c9ce21c9-local` at `79cab46b4906` |
| R12-MOVE-M5-CARD-SPLIT part 3 | `cbadac2fc5996efdd3164457599e8bbb5400b5a4` | `handoff-wip/r12-fix-m5-card-split-p3-body` at `9af79a15e053` | `probe/pre-m5-card-split-p3-cbadac2f-local` at `5171d90bf871` |
| R12-MOVE-M5-CARD-SPLIT part 4 | `d552bf0de78c71cef3f7d12fdf9dc0cf03baa7ac` | `handoff-wip/r12-fix-m5-card-split-p4-body` at `7ea2462fd05c` | `probe/pre-m5-card-split-p4-d552bf0d-local` at `a8a05a55f6f5` |
| the architecture score's repair | `40ec1fc4a6d50341341125caa5ee2e7f5b15749f` | `handoff/r12-archscore-c15-memo`, described under Head | `probe/pre-archscore-c15-memo-40ec1fc4-local` |

This head is built on the merge of #4924.

The score tool's repair takes 326 s on batch D2 (`f040aad2`) against 20 s on `662463de4a12`; curing that is the next commit's work, before D2 lands.

Each verdict reads "merge". The findings built, the alternatives, the proofs and the figures are in each item's own body.

### The members, one by one

**R12-OWNER-POWER-SWITCH-ON-STOP.** A Home Assistant stop turns the heat pump's power switch back on where the optimizer had turned it off; a person's own off is left alone. tvofi, 2026-12-25: "Yes, the power switch cost is still OK", and tvofi then accepted it again with the higher figures of the dearest setup, this batch's plant against the reviewer's: 2 h 1.37 against 2.56 kr, 8 h 1.72 against 9.35 kr, 24 h 5.14 against 14.88 kr. Verdict: `probe/pre-power-switch-on-stop-45a2f8b8-local`.

**R12-MOVE-M2-SOLVE-PIPELINE, parts P3 and P4.** P3 moves the solve pipeline, its write buffer, the solve record and the fuse watch out of the coordinator; verdict `probe/pre-m2-p3-2ff318e6-local`, which names 7c0516c9. P4, which cuts a step-derived write again in the step it is sent, is P3's base at `ba17cc459505` and is on main already; verdict `probe/pre-m2-p4-ba17cc45-local`.

**R12-SEAM-actuation-feedback part 1.** A planned hot-water run the pump cannot start no longer takes the step from heating, and the frequency target meets the booked power between two learned points. Verdict: `probe/pre-actuation-feedback-p1-d3cb0804-local`.

**R12-SEAM-actuation-feedback part 1b, the cycle's mean draw, round 2.** The slab estimate, the fabric learners and the settled cost read the meter's mean over the cycle. Verdict: `probe/pre-cycle-mean-draw-ea7c31a7-local`.

**R12-SEAM-structure-counters-F.** The structure counters follow the coordinator out of helpers and collections and count more spellings of a private read and of packed parameters. Verdict: `probe/pre-structure-counters-f-cdd6d942-local`.

**R12-MOVE-M5-CARD-SPLIT, parts 2 to 4.** In the card, a gesture and its listener, a schedule draft and its service call, and the reads of the card's own elements each get one owner. Verdicts: `probe/pre-m5-card-split-p2-c9ce21c9-local`, `probe/pre-m5-card-split-p3-cbadac2f-local`, `probe/pre-m5-card-split-p4-d552bf0d-local`.

**Follow-ups to batch D's first part.** The commits on this branch after its merge with that part and v11.1.1: the v11.1.1 solve order carried into the moved pipeline, the outage harness's read by the tree's name, checks and ledger rows for the joined lines, the typed entry parameters, the s10 to s1 move, the planted cases, claim C35, the structure rows, the operation ledger, the score tool's repair, the joins with the tools batch and main, and one revert: the counting of a nested literal copy (finding D7-s1-06) is held out of this batch. They are listed below; reviewer verdict on the join at this head: `probe/pre-batch-f-fdd98843-local`. Carry: dismissed: a list of the commits this branch carries, no finding for a later stage

### Resolved by hand

- The solve's own lines of v11.1.1 meet the code M2 part P3 moved: `solve_pipeline.run_solve` ends the solve with the mode and never solves again inside the running refresh; the fuse advisor and the price tile are handed to the gate as the cycle's extras and run after the plan is published and the pump written. `tests/features_cycle.py`: a request made in the solve is one solve and a trailing refresh, no longer two solves.
- The power switch's slot service sits in `pump_slots.py`, and the arbiter's two releases stay on its record, where batch D's first part has them.
- Three signatures keep batch D's `still` and `spawn` parameters with the entry's named type.
- A clock set back since the last solve moves the plan's stamp through the write buffer's `hand_over`, since the name is read-only now.
- The outage harness reads the single-zone comfort pull by the name this tree has.

### Added beside the merges

- Checks: an over-long run index fails by name, `run_open`'s lower limit, the floor bill reads the pipeline's optimizer, and an ordinary cycle read makes no hand-over of the plan's age. Ledger rows for the joined lines.
- Two sentences of `tests/structure.py`'s docstrings are split, for the comment ratchet.
- Four entry parameters that were typed `Any` carry the entry's type (`currency.py`, `entry_tasks.py`, `heat_curve.py`), with one ledger row.
- `tools/release/**` moves from seat s10 to seat s1 of audit dimension D5 (`dev/audit/config/scopes.json`): the joined tree puts s10 at 4507 units against its cap of 4500, and with the move it reads 4334.
- The planted cases B4a, B4b and B4c of the architecture score are back at main's bytes: they are applied to the pinned tree, and M2 part P3 had moved their text to lines that tree does not hold.
- Documentation claim C35's list of module-level Home Assistant importers is re-recorded with `pump_slots.py` in it; its verdict stays true.
- Four structure rows are set to what the joined tree measures (see Raise justification).

## Head

`abdbc16458d5510bbc7f9ced2303a442cac5e439`: `fdd988437eeb` below with one commit, two lines: `/tests/solve_state.py` gets its CODEOWNERS owner, and the name pattern in `tests/card.mjs` escapes a backslash. Reviewed: merge on the delta, `probe/pre-4935-abdbc164-local`.

`fdd988437eeb0462e2dd830e177cd9eb86f04535`: `266b007092f0` below with one commit, `dev/audit/config/scopes.json` only. The scope check refused `266b007092f0` (D5 `s2` held 4552 text units, `max_units` 4500). Whole files moved into D5 `s1`; `tools/audit/check_scopes.py --ref` rc 0. Every slice that can move now keeps at least 150 units under the cap; `s7` (4477) is `tests/features.py` alone. The box readings of `266b007092f0` stand, the commit changes one table.

`266b007092f0f92ba9a32388a397227a610d4a72`: `b747001e` with `main` at `4fe49cec1b17` (the merge of #4924) merged in. Its tree is that of `b747001e` (`bf742a9df544`), so what was read there is read here.

`b747001e5b770c427128ad3aca2a1ecdce9a1e5d`: `2dffeb3f1e50` below with one revert. The counting of a nested literal copy (the `literal_clones.py` part of `c3b76bfd536` and its test) is held out: three red-team cases of #4862 pay under it (`tests/arch_score.py`, 4 of 640 on `662463de4a12`). It returns alone, repaired. The private-read and packed-parameter parts of that commit stay.

`2dffeb3f1e5022e6c2fa3585d9fccf45140bed30`: `662463de4a12` below with the round's tools batch (#4924 at `9cd84063b9e1`) merged in. Three conflicts, all in tests: `tests/entities.py` takes both sides of the cycle-path names, `tests/features_cycle.py` keeps both appended blocks, and the frozen line count is the measured one. `tests/arch_score.py` is read on `662463de4a12`: the join does not change the score tool; the head's revert does, so it is read again on the head.

`662463de4a12d8615b708abd89e7bb6266c1a5e0`, main `fa4cebecc866` merged in. It also carries the architecture score's repair at `40ec1fc4` (`handoff/r12-archscore-c15-memo`): on this batch's solve-pipeline modules the earlier tool did not end (`hub_solve_writes`, memory growing), which stopped `tests/arch_score_head.py`, `tests/entities.py` and the `arch-score` check.

## Mutation proof

Each item's proof is in its own body, taken at the reviewed sha. For the lines the join adds, the mutation table on the head joined with main reads 471 unpinned places against 471.

## Null control

Each item's null control is in its own body. For the outage table: the handed-back arm against itself reads 0 in every row.

## Figures

The cost of handing the pump back at a stop, rerun on the joined tree (`dev/audit/harnesses/r12_power_switch_outage.py`, an independent plant, 73 setups, in SEK for the 24 hours after the stop; a minus is better):

| outage | median | rows dearer | of them, where the pump left off missed no hot water and no minimum | dearest of those |
|---|---|---|---|---|
| 15 min | -0.125 | 16 | 16 | +0.07 |
| 2 h | -0.916 | 21 | 21 | +1.37 |
| 8 h | -9.270 | 26 | 7 | +1.67 |
| 24 h | -35.517 | 32 | 4 | +1.51 |

No row gains a cold-tap hour or an hour under the minimum. Over every row, the rows where the pump left off missed hot water or the minimum among them, the dearest reads +1.72 at eight hours and +5.14 at 24. A second plant, the reviewer's, reads higher dearest rows (+2.56 at two hours, +9.35 at eight, +14.88 at 24).

Runs outside CI on `0bb87ad2`, the head less the three planted cases, exit 0: `tests/structure.py`, `tests/comment_ratchet.py`, `tools/audit/check_scopes.py`, `tests/class_ratchet.py` (failed=0), `tests/typing_ruler.py`, mypy over 144 files, `tests/features_dhw.py` (81 checks), `tests/doc_claims.py` (487 checks).

### Structure rows

No budget is raised against main: every row of `tests/structure_budgets.json`, `tests/ci_budgets.json` and `tests/features_frozen_budgets.json` that differs is lower or equal, and `coordinator_module_reach` is a new row. The merge driver adds the members' changes to each row, and four rows came out under what the joined tree measures. They are set to the measured values: `class_excess_loc` 15429 (main 15597), `inherited_excess_loc` 768 (main 768), `max_class_loc` 6637 (main 6818), `module_excess_loc` 19791 (main 20070).

## Red checks

CI's first results at `fdd988437eeb` (the run was still going when this was written):

- `governance / policy-docs` failed: `codeowners_gap.py` read `tests/solve_state.py`, which this branch adds, as carrying no CODEOWNERS owner. Repaired in `abdbc16458d5`; cheaper detector: `codeowners_gap.py --check`, seconds in a checkout, which the scoped pre-push run leaves out.
- `CodeQL` failed: one alert, code-scanning alert 91 (js/incomplete-sanitization), at `tests/card.mjs` line 19651, a line new in this branch. No cheaper detector exists in a branch: the query runs only in CI. Repaired in `abdbc16458d5`; CI has not read that commit when this was written.
- `tests / nightly-status` failed: it reads main's scheduled Nightly run 51873101764 (job `slow`, head `fa4cebe`), not this branch; no cheaper detector exists in a branch. The Linux closure check (`tests/closure.py check`) passed for this tree on `ciproxy/batchf3-b747001e` (rc 0).

At this tree, run outside CI on that box, `tests/structure.py`, `tests/arch_score.py`, `tests/arch_score_head.py` and `tests/entities.py` exit 0. On `662463de4a12`, `tests/arch_score.py` failed on three red-team cases that no longer raised `literal_clone_copies`; the revert in `b747001e` repairs it. On the join, green: `tests/structure.py`, `tests/class_ratchet.py`, `tests/typing_ruler.py`, `tests/comment_ratchet.py`, and the operation ledger (186 records, none refused). The whole gate runs for it (`tests/closure.py` changes, so nothing is scoped out). On `0bb87ad2`, `tests/arch_score.py` failed: planted case B4a found no anchor in the pinned tree. `ac02a021` repairs it; its readers are `tests/arch_score.py`, `tests/class_ratchet.py` and `tests/entities.py`, which run again.

On `ac02a021`, `tests/stress.py` failed one check of its sweep, inherited (all 54 scenarios judged against main on one machine): `winter/tariff+cycle` read 263.9x its reference against a recorded-cost budget of 207.3x, and `winter/tariff+pv+cycle` 248.0x against 212.0x. Runs of heads before this one read 233.1x to 278.2x and 248.3x to 265.9x. Against main `659aa761` solved on the same box, none of the 54 scenarios did more solver or simulate work, whole-solve CPU was 1.017x at the median and the sweep 1.054x (factor 1.414x). No budget is changed.

On `0bb87ad2`, `tests/harness_headers.py` failed on the claim files of documentation claim C35; the head re-records them.

On `0bb87ad2`, `tools/audit/product_reads.py --self-test` refused the operation ledger: six records named `async_run_optimization`, whose solve-failure latch now lives in `_solve_landed`. The head re-points them (186 records, none refused).

`tests/replay.py`, the `cycle_cost` scenarios, 2 of 233 failing, inherited: main `659aa761a9d8` fails the same two checks on the same machine (box `ciproxy/batchf-65b93716-replay-pair`: batch head `65b937161fa9` loop share 0.3906 and 0.2916, main 0.3966 and 0.2977).

The same pair on the head `2dffeb3f1e50` and main `fa4cebecc866`, one box (`ciproxy/batchf2-2dffeb3f-replay`): the same 2 of 233 checks fail on both. Main-loop share, batch against main: `install-away` 0.3804 against 0.37, `synthetic-dhw-only` 0.2864 against 0.2826; whole-cycle ratio 1201 against 1118 and 2.757 against 2.784.

`tests / nightly-status`, on commits this head carries, read main's Nightly of the time (run 51696732058, failure in `mutation-ledger-push`); not this batch's. main's Nightly run 51891546048 on `5b44b10d` concluded success.

`hb:positive_control`, on the oldest supported Home Assistant, is the test box's ptrace limit: the box may not attach the sampler. `log:no_worker_exit` was red once in three runs, a race when Home Assistant stops in code that is main's: #4931.

`tests / coverage` and `tests / coverage-ratchet` have not been read at this head.

In the commits carried from #4924, answered in that pull request's body: `governance / wave-script` at 5c977e21 was main's, repaired by #4904, and no cheaper detector exists in a branch; `tests / closures` at e29a41435b and 7c9b851d86 was that batch's closures not recorded before the push, repaired there, cheaper detector `tests/closure.py check`.

`arch-score / arch-score` was cancelled at its 15-minute limit (job 160474236010). The job runs the base commit's scorer, and main's scorer does not end on this batch's solve-pipeline modules; the repair is in this batch, so no head of it can turn that job green. At `abdbc16458d5`, on `ciproxy/4935-abdbc164-score` (not a CI runner): the head's own gate passes, `Architecture score: dS +1.4222 IMPROVES`, no gate metric rose, in 144 s; main's gate on the same pair was stopped unfinished at 300 s.

## Forward-carry

The items' own forward-carries stand in their bodies. Carry: dismissed: each is stated and routed in the member's own body

- D7-s1-06 is open again through the revert of the nested-copy count in `tools/audit/archscore/metrics/literal_clones.py` (see Head). The score tool's next head, `7d02d97e931f` on `handoff/r12-archscore-c15-speed`, holds the repaired count. Carry: dismissed: the checker cannot name a round-12 group until main holds that roster; meant for R12-CLASS-CLOSE-GOV and handed to the orchestrator

## Friction

none

## Approval

No policy file changes. Pending the approving review of `@tvofi` for the code-owned files in the diff. No approval is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`




